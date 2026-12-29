"""The ABL eMS Home integration."""
from __future__ import annotations

import hashlib

import json
import logging
from pathlib import Path

import voluptuous as vol

from homeassistant.components.http import StaticPathConfig
from homeassistant.helpers.storage import Store
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.core import HomeAssistant, ServiceCall, callback
from homeassistant.exceptions import ConfigEntryNotReady

from .const import (
    CONF_AUTO_CHARGE_ENABLED,
    CONF_AUTO_GUARD_ENTITY,
    CONF_AUTO_SOC_ENTITY,
    CONF_AUTO_SURPLUS_ENTITY,
    AUTO_SETTING_KEYS,
    DATA_AUTO_CHARGE,
    CONF_BATTERY_POWER_ENTITY,
    CONF_HISTORY_ENABLED,
    CONF_HISTORY_RETENTION_MONTHS,
    DEFAULT_HISTORY_ENABLED,
    DEFAULT_HISTORY_RETENTION_MONTHS,
    CONF_MIN_CYCLE_POWER,
    CONF_MIN_CYCLE_SECONDS,
    CONF_DEBUG_LOGGING,
    CONF_LIVE_UPDATE_INTERVAL,
    CONF_WALLBOX,
    CONF_NOISE_FLOOR,
    CONF_IDLE_END_SECONDS,
    CONF_NOTIFY_ENABLED,
    CONF_LOCK_AFTER_CHARGE,
    CONF_UNLOCK_AFTER_UNPLUG,
    CONF_NOTIFY_ON_FINISH,
    CONF_NOTIFY_ON_START,
    CONF_NOTIFY_CHANNEL,
    CONF_NOTIFY_ICON,
    CONF_NOTIFY_IMPORTANCE,
    CONF_NOTIFY_SERVICE,
    CONF_NOTIFY_TAG,
    CONF_NOTIFY_VEHICLE,
    CONF_VEHICLE_ENTITY,
    DEFAULT_NOTIFY_IMPORTANCE,
    DEFAULT_LOCK_AFTER_CHARGE,
    DEFAULT_NOTIFY_ON_FINISH,
    DEFAULT_IDLE_END_SECONDS,
    DEFAULT_NOTIFY_ON_START,
    DEFAULT_DEBUG_LOGGING,
    DEFAULT_LIVE_UPDATE_INTERVAL,
    DEFAULT_MIN_CYCLE_POWER,
    DEFAULT_MIN_CYCLE_SECONDS,
    DEFAULT_NOISE_FLOOR,
    CONF_PV_ONLY_SAVINGS,
    CONF_PV_POWER_ENTITY,
    CARD_FILENAME,
    DEFAULT_GRID_PRICE,
    DEFAULT_PV_ONLY_SAVINGS,
    DEFAULT_PV_PRICE,
    CARD_URL,
    CONF_ENABLE_EVSE,
    CONF_ENABLE_SMART_METER,
    CONF_GRID_PRICE,
    CONF_HOST,
    CONF_PASSWORD,
    CONF_PORT,
    CONF_PV_PRICE,
    CONF_SCAN_INTERVAL,
    CONF_TIMEOUT,
    DATA_COORDINATOR,
    DEFAULT_PORT,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_TIMEOUT,
    DOMAIN,
    PLATFORMS,
    STATIC_URL_PATH,
)
from .auto_charge_entities import async_remove_legacy_entities
from .controller import AutoChargeController, settings_from_options
from .coordinator import EMSHomeCoordinator
from .history import (
    HISTORY_MINOR_VERSION,
    HISTORY_VERSION,
    ChargingHistory,
    HistoryStore,
    history_key,
)
from .export import async_cleanup, async_register_export_view, registry
from .history_services import HISTORY_SERVICES, async_register_history_services
from .ems_home_api import EMSHomeHTTP
from . import recorder_cleanup

_LOGGER = logging.getLogger(__name__)

_MANIFEST = json.loads((Path(__file__).parent / "manifest.json").read_text("utf-8"))
VERSION = _MANIFEST.get("version", "0")


def _asset_version() -> str:
    """Version plus content hash.

    A version string alone is not enough: re-tagging a release keeps the URL while the
    bytes change, and a CDN that cached a 404 or an older file during an update would
    keep serving it. The hash changes whenever any shipped file changes.
    """
    digest = hashlib.sha256()
    for name in ("ems-home-card.js", "ems-home-history.js", "ems-home-history-cards.js"):
        try:
            digest.update((Path(__file__).parent / "frontend" / name).read_bytes())
        except OSError:  # a missing file is reported by the card registration
            continue
    return f"{VERSION}-{digest.hexdigest()[:8]}"

#: Registered once per Home Assistant run – the HTTP router keeps the route
#: across config entry reloads, so a second registration would raise.
_CARD_REGISTERED = False

#: Cleanup timer of the history exports, registered once per run.
DATA_EXPORT_JOBS = "history_export_jobs"
DATA_MIDNIGHT = "history_midnight_unsub"
DATA_HISTORY_STORES = "history_stores"


def _option_float(options: dict, key: str, default: float) -> float:
    """A numeric option, falling back to the default when it was never saved."""
    value = options.get(key)
    if value is None:
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _debug_option(options: dict) -> bool:
    """Verbose logging is opt-in – it costs CPU and fills the log."""
    value = options.get(CONF_DEBUG_LOGGING, DEFAULT_DEBUG_LOGGING)
    return bool(value)


def _price_option(options: dict, key: str, default: float) -> float:
    """Read a tariff from the options.

    An option that was never saved must fall back to the default (0,35 €/kWh),
    otherwise the cost sensors report ``None`` and show up as "unknown". A value
    the user saved – including 0 – is taken as it is.
    """
    value = options.get(key)
    if value is None:
        return default
    try:
        return max(float(value), 0.0)
    except (TypeError, ValueError):
        return default


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up eMS Home from a config entry."""
    host = entry.data[CONF_HOST]
    password = entry.data[CONF_PASSWORD]
    port = entry.data.get(CONF_PORT, DEFAULT_PORT)
    options = entry.options
    interval = options.get(
        CONF_SCAN_INTERVAL, entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
    )
    timeout = options.get(CONF_TIMEOUT, entry.data.get(CONF_TIMEOUT, DEFAULT_TIMEOUT))

    _LOGGER.debug("Setting up eMS Home %s:%s (poll %ss)", host, port, interval)

    client = EMSHomeHTTP(
        host,
        password,
        port=port,
        use_https=(port == 443),
        verify_ssl=False,
        timeout=timeout,
    )

    try:
        await hass.async_add_executor_job(client.login)
    except Exception as exc:  # noqa: BLE001
        raise ConfigEntryNotReady(
            f"Cannot connect to eMS Home at {host}:{port} – {exc}"
        ) from exc

    store = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.session")
    # Loaded before the session: restoring the cycle reconciles against it.
    history = ChargingHistory(
        HistoryStore(
            hass,
            HISTORY_VERSION,
            history_key(entry.entry_id),
            minor_version=HISTORY_MINOR_VERSION,
        ),
        hass,
        enabled=bool(options.get(CONF_HISTORY_ENABLED, DEFAULT_HISTORY_ENABLED)),
        retention_months=int(_option_float(
            options, CONF_HISTORY_RETENTION_MONTHS, DEFAULT_HISTORY_RETENTION_MONTHS
        )),
    )
    await history.async_load()
    # Remember the exact store instance: removing the entry must cancel the writes of
    # this object, not of a look-alike.
    hass.data.setdefault(DATA_HISTORY_STORES, {})[entry.entry_id] = history._store
    coordinator = EMSHomeCoordinator(
        hass,
        client,
        int(interval),
        store=store,
        history=history,
        min_cycle_power=_option_float(options, CONF_MIN_CYCLE_POWER, DEFAULT_MIN_CYCLE_POWER),
        min_cycle_seconds=_option_float(options, CONF_MIN_CYCLE_SECONDS, DEFAULT_MIN_CYCLE_SECONDS),
        noise_floor=_option_float(options, CONF_NOISE_FLOOR, DEFAULT_NOISE_FLOOR),
        idle_end_seconds=_option_float(
            options, CONF_IDLE_END_SECONDS, DEFAULT_IDLE_END_SECONDS
        ),
        debug_logging=_debug_option(options),
        notify_enabled=bool(options.get(CONF_NOTIFY_ENABLED, False)),
        notify_service=options.get(CONF_NOTIFY_SERVICE) or None,
        notify_on_start=bool(options.get(CONF_NOTIFY_ON_START, DEFAULT_NOTIFY_ON_START)),
        notify_on_finish=bool(
            options.get(CONF_NOTIFY_ON_FINISH, DEFAULT_NOTIFY_ON_FINISH)
        ),
        notify_channel=options.get(CONF_NOTIFY_CHANNEL) or None,
        notify_importance=options.get(CONF_NOTIFY_IMPORTANCE)
        or DEFAULT_NOTIFY_IMPORTANCE,
        notify_tag=options.get(CONF_NOTIFY_TAG) or None,
        notify_icon=options.get(CONF_NOTIFY_ICON) or None,
        lock_after_charge=bool(
            options.get(CONF_LOCK_AFTER_CHARGE, DEFAULT_LOCK_AFTER_CHARGE)
        ),
        unlock_mode=options.get(CONF_UNLOCK_AFTER_UNPLUG),
        notify_vehicle_entity=options.get(CONF_VEHICLE_ENTITY)
        or options.get(CONF_NOTIFY_VEHICLE)
        or None,
        pv_power_entity=options.get(CONF_PV_POWER_ENTITY) or None,
        battery_power_entity=options.get(CONF_BATTERY_POWER_ENTITY) or None,
        pv_only_savings=bool(
            options.get(CONF_PV_ONLY_SAVINGS, DEFAULT_PV_ONLY_SAVINGS)
        ),
        grid_price=_price_option(options, CONF_GRID_PRICE, DEFAULT_GRID_PRICE),
        pv_price=_price_option(options, CONF_PV_PRICE, DEFAULT_PV_PRICE),
        live_update_interval=_option_float(
            options, CONF_LIVE_UPDATE_INTERVAL, DEFAULT_LIVE_UPDATE_INTERVAL
        ),
        wallbox=options.get(CONF_WALLBOX) or None,
    )
    await coordinator.async_load_session()
    await coordinator.async_config_entry_first_refresh()

    entry_data: dict = {DATA_COORDINATOR: coordinator}
    controller: AutoChargeController | None = None
    if options.get(CONF_AUTO_CHARGE_ENABLED, False):
        controller = AutoChargeController(
            hass,
            coordinator,
            entry.entry_id,
            surplus_entity=options.get(CONF_AUTO_SURPLUS_ENTITY) or None,
            soc_entity=options.get(CONF_AUTO_SOC_ENTITY) or None,
            guard_entity=options.get(CONF_AUTO_GUARD_ENTITY) or None,
            settings=settings_from_options(options),
        )
        entry_data[DATA_AUTO_CHARGE] = controller
    # Old beta threshold entities would linger as "restored" otherwise.
    async_remove_legacy_entities(hass, entry)
    # Snapshot so the listener can tell a threshold change from everything else.
    entry_data["options_snapshot"] = dict(options)
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = entry_data
    _async_register_services(hass)

    if _debug_option(options):
        logging.getLogger(__package__).setLevel(logging.DEBUG)
        _LOGGER.info("Verbose logging is enabled for eMS Home")
    else:
        logging.getLogger(__package__).setLevel(logging.NOTSET)

    await coordinator.async_start_websockets(
        smart_meter=options.get(CONF_ENABLE_SMART_METER, True),
        evse=options.get(CONF_ENABLE_EVSE, True),
    )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    if controller is not None:
        await controller.async_start()
    await _async_register_card(hass)
    _async_register_export_jobs(hass)
    _async_register_midnight_refresh(hass, entry, coordinator)
    if getattr(hass, "loop", None) is not None:
        # Older versions filled the database with diagnostic rows; offer to delete them.
        entry.async_on_unload(
            recorder_cleanup.async_schedule_check(hass, entry, coordinator)
        )

    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    @callback
    def _async_stop_streams(_event) -> None:
        """Close the streams at shutdown – this runs in the event loop."""
        hass.async_create_task(coordinator.async_stop_websockets())

    entry.async_on_unload(
        hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, _async_stop_streams)
    )

    return True


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Removing the integration deletes its charging history, as documented."""
    if getattr(hass, "loop", None) is not None:
        recorder_cleanup.async_remove_issue(hass, entry.entry_id)
    store = hass.data.get(DATA_HISTORY_STORES, {}).pop(entry.entry_id, None)
    if store is None:
        store = HistoryStore(
            hass,
            HISTORY_VERSION,
            history_key(entry.entry_id),
            minor_version=HISTORY_MINOR_VERSION,
        )
    await store.async_remove()


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    entry_data = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if entry_data is not None:
        coordinator: EMSHomeCoordinator = entry_data[DATA_COORDINATOR]
        await coordinator.async_stop_websockets()
        await coordinator.async_flush_history()
    else:
        _LOGGER.debug("Unloading %s without coordinator state", entry.entry_id)

    controller = (hass.data.get(DOMAIN, {}).get(entry.entry_id) or {}).get(DATA_AUTO_CHARGE)
    if controller is not None:
        controller.async_stop()
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        # A link that outlives its entry would still hand out the old file.
        registry(hass).drop_entry(entry.entry_id)
        unsub = entry_data.get(DATA_MIDNIGHT) if entry_data else None
        if unsub is not None:
            unsub()
        hass.data.get(DOMAIN, {}).pop(entry.entry_id, None)
        # Services are shared by all entries; retain them until the last one
        # has successfully unloaded, including during a failed unload/reload.
        if not hass.data.get(DOMAIN):
            for service in (SERVICE_SET_LAST_SESSION, SERVICE_TEST_NOTIFICATION, *HISTORY_SERVICES):
                if hass.services.has_service(DOMAIN, service):
                    hass.services.async_remove(DOMAIN, service)
    return unload_ok


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload for structural changes, apply thresholds live.

    A reload tears down the streams and every entity for a second. The six
    thresholds do not need that: the controller reads them and re-evaluates.
    """
    data = hass.data.get(DOMAIN, {}).get(entry.entry_id) or {}
    controller = data.get(DATA_AUTO_CHARGE)
    previous = data.get("options_snapshot") or {}
    current = dict(entry.options)
    changed = {key for key in set(previous) | set(current) if previous.get(key) != current.get(key)}
    data["options_snapshot"] = current

    if controller is not None and changed and changed <= set(AUTO_SETTING_KEYS):
        await controller.async_apply_options(current)
        return
    if not changed:
        return
    await hass.config_entries.async_reload(entry.entry_id)


@callback
def _async_register_midnight_refresh(
    hass: HomeAssistant, entry: ConfigEntry, coordinator: EMSHomeCoordinator
) -> None:
    """Republish the history sensors at midnight.

    A week, month or year sensor changes its value and its period bounds when the
    calendar moves on, and that must not depend on the charger answering.
    """
    if getattr(hass, "loop", None) is None:
        return  # unit tests build a bare HomeAssistant stand-in
    from homeassistant.helpers.event import async_track_time_change

    @callback
    def _async_new_period(_now) -> None:
        if hass.data.get(DOMAIN, {}).get(entry.entry_id) is None:
            return
        coordinator.async_update_listeners()

    unsub = async_track_time_change(
        hass, _async_new_period, hour=0, minute=0, second=30
    )
    hass.data.setdefault(DOMAIN, {}).setdefault(entry.entry_id, {})[DATA_MIDNIGHT] = unsub
    entry.async_on_unload(unsub)


@callback
def _async_register_export_jobs(hass: HomeAssistant) -> None:
    """The download route and its hourly cleanup run once per Home Assistant run."""
    if getattr(hass, "loop", None) is None or getattr(hass, "http", None) is None:
        return  # unit tests build a bare HomeAssistant stand-in
    async_register_export_view(hass)
    if hass.data.get(DATA_EXPORT_JOBS):
        return
    from datetime import timedelta
    from pathlib import Path

    from homeassistant.helpers.event import async_track_time_interval

    base = hass.config.path(DOMAIN)
    if not isinstance(base, str):
        return  # a mocked config in a unit test has no path to sweep

    async def _async_sweep(_now=None) -> None:
        try:
            await async_cleanup(hass, Path(base))
        except OSError as exc:  # a stale file must not break the integration
            _LOGGER.debug("History export cleanup failed: %s", exc)

    hass.data[DATA_EXPORT_JOBS] = async_track_time_interval(
        hass, _async_sweep, timedelta(hours=1)
    )
    hass.async_create_task(_async_sweep())


async def _async_register_card(hass: HomeAssistant) -> None:
    """Serve and auto-load the bundled Lovelace card.

    Three things happen here, because a card that silently fails to load is the
    most annoying failure mode there is:

    1. the JS file is served from the integration directory,
    2. it is added to the frontend as an extra module (works on every page,
       including a hard refresh of an already-open dashboard),
    3. it is registered as a Lovelace resource, so dashboards in storage mode
       load it reliably and the entry survives restarts.

    The success is logged at INFO: if that line is missing from the log, the new
    code never ran (Home Assistant needs a full restart, not an entry reload).
    """
    global _CARD_REGISTERED
    if _CARD_REGISTERED:
        return

    card_file = Path(__file__).parent / "frontend" / CARD_FILENAME
    if not card_file.is_file():
        _LOGGER.warning(
            "Bundled card %s is missing – custom:ems-home-card will not be available",
            card_file,
        )
        return

    # Reading the shipped files is blocking I/O: hash once, off the event loop.
    asset_version = await hass.async_add_executor_job(_asset_version)
    url = f"{CARD_URL}?v={asset_version}"
    history_url = f"{STATIC_URL_PATH}/ems-home-history-cards.js?v={asset_version}"
    registered = []

    try:
        await hass.http.async_register_static_paths(
            [StaticPathConfig(STATIC_URL_PATH, str(card_file.parent), False)]
        )
        registered.append("static path")
    except Exception as exc:  # noqa: BLE001 - already registered on reload
        _LOGGER.debug("Static path already present (%s)", exc)

    try:
        from homeassistant.components.frontend import add_extra_js_url

        add_extra_js_url(hass, url)
        add_extra_js_url(hass, history_url)
        registered.append("extra_js_url")
    except Exception as exc:  # noqa: BLE001
        _LOGGER.warning("Could not add the eMS Home card to the frontend: %s", exc)

    try:
        if await _async_add_lovelace_resource(hass, url):
            registered.append("lovelace resource")
        await _async_add_lovelace_resource(hass, history_url)
    except Exception as exc:  # noqa: BLE001 - YAML mode / older versions
        _LOGGER.debug("Lovelace resource not created: %s", exc)

    # A missing lovelace resource is fine as long as one path worked; only a
    # complete failure is worth a warning.
    if not registered:
        _LOGGER.warning(
            "custom:ems-home-card could not be registered – add %s manually as a "
            "dashboard resource (type: module)",
            url,
        )
        return

    _CARD_REGISTERED = True
    _LOGGER.info("Registered eMS Home card at %s (%s)", url, ", ".join(registered))




SERVICE_SET_LAST_SESSION = "set_last_session"
SERVICE_TEST_NOTIFICATION = "test_notification"

SERVICE_SET_LAST_SESSION_SCHEMA = vol.Schema(
    {
        vol.Optional("entry_id"): str,
        vol.Optional("energy_kwh"): vol.All(vol.Coerce(float), vol.Range(min=0, max=1000)),
        vol.Optional("energy_grid_kwh"): vol.All(vol.Coerce(float), vol.Range(min=0, max=1000)),
        vol.Optional("energy_pv_kwh"): vol.All(vol.Coerce(float), vol.Range(min=0, max=1000)),
        vol.Optional("duration_min"): vol.All(vol.Coerce(float), vol.Range(min=0, max=100000)),
        vol.Optional("cost"): vol.All(vol.Coerce(float), vol.Range(min=0, max=10000)),
    }
)


SERVICE_TEST_NOTIFICATION_SCHEMA = vol.Schema(
    {
        vol.Optional("entry_id"): str,
        vol.Optional("kind", default="finish"): vol.In(["start", "finish"]),
        vol.Optional("send", default=True): bool,
    }
)


@callback
def _async_register_services(hass: HomeAssistant) -> None:
    """Register the helper service used to test automations."""
    async_register_history_services(hass)
    if hass.services.has_service(DOMAIN, SERVICE_SET_LAST_SESSION):
        return

    def _targets(call: ServiceCall):
        wanted = call.data.get("entry_id")
        entries = hass.data.get(DOMAIN, {})
        if wanted:
            chosen = entries.get(wanted)
            if chosen is None or DATA_COORDINATOR not in chosen:
                _LOGGER.warning("Unknown entry_id %s", wanted)
                return []
            return [chosen[DATA_COORDINATOR]]
        return [
            entry[DATA_COORDINATOR]
            for entry in entries.values()
            if DATA_COORDINATOR in entry
        ]

    async def _handle(call: ServiceCall) -> None:
        coordinators = _targets(call)
        if not coordinators:
            _LOGGER.warning("No eMS Home entry is loaded")
            return
        data = dict(call.data)
        data.pop("entry_id", None)
        for coordinator in coordinators:
            coordinator.async_set_last_session(**data)

    hass.services.async_register(
        DOMAIN,
        SERVICE_SET_LAST_SESSION,
        _handle,
        schema=SERVICE_SET_LAST_SESSION_SCHEMA,
    )

    async def _handle_test(call: ServiceCall) -> None:
        coordinators = _targets(call)
        if not coordinators:
            _LOGGER.warning("No eMS Home entry is loaded")
            return
        for coordinator in coordinators:
            await coordinator.async_send_test(
                kind=call.data.get("kind", "finish"),
                send=bool(call.data.get("send", True)),
            )

    hass.services.async_register(
        DOMAIN,
        SERVICE_TEST_NOTIFICATION,
        _handle_test,
        schema=SERVICE_TEST_NOTIFICATION_SCHEMA,
    )

async def _async_add_lovelace_resource(hass: HomeAssistant, url: str) -> bool:
    """Add the card to the Lovelace resources (storage mode only).

    ``hass.data["lovelace"]`` is a dict in Home Assistant 2024.x and a dataclass
    with a ``resources`` attribute in newer versions, so both shapes are read.
    """
    try:
        from homeassistant.components.lovelace.const import DOMAIN as LOVELACE_DOMAIN
    except ImportError:  # pragma: no cover - very old versions
        LOVELACE_DOMAIN = "lovelace"

    lovelace = hass.data.get(LOVELACE_DOMAIN)
    if isinstance(lovelace, dict):
        resources = lovelace.get("resources")
    else:
        resources = getattr(lovelace, "resources", None)

    if resources is None or not hasattr(resources, "async_create_item"):
        return False  # YAML mode: resources live in configuration.yaml

    if hasattr(resources, "async_get_info"):
        await resources.async_get_info()

    base = url.split("?")[0]
    for item in resources.async_items():
        if not str(item.get("url", "")).startswith(base):
            continue
        # The resource is stored once and would otherwise keep its old ?v=…,
        # so browsers go on serving the cached module after an update.
        if item.get("url") != url and hasattr(resources, "async_update_item"):
            await resources.async_update_item(item["id"], {"url": url})
            _LOGGER.debug("Updated the card resource to %s", url)
        return True

    await resources.async_create_item({"res_type": "module", "url": url})
    return True
