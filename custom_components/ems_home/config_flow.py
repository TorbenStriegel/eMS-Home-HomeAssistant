"""Config flow for eMS Home."""
from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import callback
from homeassistant.data_entry_flow import section
from homeassistant.helpers import selector

from .const import (
    CONF_AUTO_CHARGE_ENABLED,
    CONF_AUTO_GUARD_ENTITY,
    CONF_AUTO_SOC_ENTITY,
    CONF_AUTO_SURPLUS_ENTITY,
    CONF_AUTO_NO_VEHICLE,
    CONF_AUTO_SOC_FULL,
    CONF_AUTO_SOC_MIN,
    CONF_AUTO_SURPLUS_HOLD,
    CONF_AUTO_SURPLUS_START,
    CONF_AUTO_TARGET,
    DEFAULT_AUTO_CHARGE_ENABLED,
    DEFAULT_AUTO_NO_VEHICLE,
    DEFAULT_AUTO_SOC_FULL_PCT,
    DEFAULT_AUTO_SOC_MIN_PCT,
    DEFAULT_AUTO_SURPLUS_HOLD_S,
    DEFAULT_AUTO_SURPLUS_START_W,
    DEFAULT_AUTO_TARGET_MODE,
    CONF_BATTERY_POWER_ENTITY,
    CONF_ENABLE_EVSE,
    CONF_MIN_CYCLE_POWER,
    CONF_MIN_CYCLE_SECONDS,
    CONF_DEBUG_LOGGING,
    CONF_LIVE_UPDATE_INTERVAL,
    CONF_WALLBOX,
    CONF_IDLE_END_SECONDS,
    CONF_NOISE_FLOOR,
    CONF_NOTIFY_ENABLED,
    CONF_NOTIFY_ON_FINISH,
    CONF_NOTIFY_ON_START,
    CONF_NOTIFY_CHANNEL,
    CONF_NOTIFY_ICON,
    CONF_NOTIFY_IMPORTANCE,
    CONF_NOTIFY_SERVICE,
    CONF_NOTIFY_TAG,
    CONF_LOCK_AFTER_CHARGE,
    CONF_UNLOCK_AFTER_UNPLUG,
    CONF_NOTIFY_TEST,
    CONF_NOTIFY_VEHICLE,
    CONF_VEHICLE_ENTITY,
    DEFAULT_LOCK_AFTER_CHARGE,
    DEFAULT_NOTIFY_ON_FINISH,
    DEFAULT_NOTIFY_CHANNEL,
    DEFAULT_NOTIFY_ICON,
    DEFAULT_NOTIFY_IMPORTANCE,
    DEFAULT_NOTIFY_ON_START,
    DEFAULT_NOTIFY_TAG,
    NOTIFY_CHANNEL_OPTIONS,
    NOTIFY_IMPORTANCE_OPTIONS,
    CONF_ENABLE_SMART_METER,
    CONF_GRID_PRICE,
    CONF_HISTORY_ENABLED,
    CONF_HISTORY_RETENTION_MONTHS,
    DEFAULT_HISTORY_ENABLED,
    DEFAULT_HISTORY_RETENTION_MONTHS,
    CONF_PV_ONLY_SAVINGS,
    CONF_PV_POWER_ENTITY,
    CONF_PV_PRICE,
    DEFAULT_GRID_PRICE,
    DEFAULT_DEBUG_LOGGING,
    DEFAULT_LIVE_UPDATE_INTERVAL,
    DEFAULT_MIN_CYCLE_POWER,
    DEFAULT_MIN_CYCLE_SECONDS,
    DEFAULT_IDLE_END_SECONDS,
    DEFAULT_NOISE_FLOOR,
    DEFAULT_PV_ONLY_SAVINGS,
    DEFAULT_PV_PRICE,
    CONF_HOST,
    CONF_PASSWORD,
    CONF_PORT,
    CONF_SCAN_INTERVAL,
    CONF_TIMEOUT,
    DEFAULT_PORT,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_TIMEOUT,
    DATA_COORDINATOR,
    DOMAIN,
    MAX_LIVE_UPDATE_INTERVAL,
    MAX_SCAN_INTERVAL,
    MIN_LIVE_UPDATE_INTERVAL,
    MIN_SCAN_INTERVAL,
    UNLOCK_MODES,
    UNLOCK_STAY_LOCKED,
    WALLBOX_AUTO,
)
from .ems_home_api import EMSHomeHTTP

_LOGGER = logging.getLogger(__name__)


def _try_login(host: str, password: str, port: int, timeout: float) -> str | None:
    """Attempt to authenticate. Returns ``None`` on success, else an error key."""
    client = EMSHomeHTTP(
        host,
        password,
        port=port,
        use_https=(port == 443),
        verify_ssl=False,
        timeout=timeout,
    )
    try:
        client.login()
    except Exception as exc:  # noqa: BLE001
        message = str(exc).lower()
        if "401" in message or "403" in message or "unauthorized" in message:
            return "invalid_auth"
        if "timed out" in message or "timeout" in message:
            return "timeout"
        return "cannot_connect"
    else:
        return None
    finally:
        client.logout()


def _connection_schema(defaults: dict[str, Any]) -> vol.Schema:
    return vol.Schema(
        {
            vol.Required(CONF_HOST, default=defaults.get(CONF_HOST, "")): str,
            vol.Required(CONF_PASSWORD, default=defaults.get(CONF_PASSWORD, "")): str,
            vol.Optional(CONF_PORT, default=defaults.get(CONF_PORT, DEFAULT_PORT)): vol.All(
                int, vol.Range(min=1, max=65535)
            ),
            vol.Optional(
                CONF_SCAN_INTERVAL,
                default=defaults.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
            ): vol.All(int, vol.Range(min=MIN_SCAN_INTERVAL, max=MAX_SCAN_INTERVAL)),
            vol.Optional(
                CONF_TIMEOUT, default=defaults.get(CONF_TIMEOUT, DEFAULT_TIMEOUT)
            ): vol.All(int, vol.Range(min=3, max=60)),
        }
    )


class EMSHomeConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle the configuration, reconfiguration and re-authentication."""

    VERSION = 1

    def __init__(self) -> None:
        self._reauth_entry: ConfigEntry | None = None
        self._reconfigure_entry: ConfigEntry | None = None

    # -- initial setup -----------------------------------------------------

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            port = user_input.get(CONF_PORT, DEFAULT_PORT)
            timeout = user_input.get(CONF_TIMEOUT, DEFAULT_TIMEOUT)

            await self.async_set_unique_id(f"{host}:{port}")
            self._abort_if_unique_id_configured()

            error = await self.hass.async_add_executor_job(
                _try_login, host, user_input[CONF_PASSWORD], port, timeout
            )
            if error is None:
                return self.async_create_entry(
                    title=f"eMS Home ({host})",
                    data={
                        CONF_HOST: host,
                        CONF_PASSWORD: user_input[CONF_PASSWORD],
                        CONF_PORT: port,
                        CONF_SCAN_INTERVAL: user_input.get(
                            CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL
                        ),
                        CONF_TIMEOUT: timeout,
                    },
                )
            errors["base"] = error

        return self.async_show_form(
            step_id="user",
            data_schema=_connection_schema(user_input or {}),
            errors=errors,
        )

    # -- re-authentication (password changed on the device) ----------------

    async def async_step_reauth(self, entry_data: dict[str, Any]) -> ConfigFlowResult:
        self._reauth_entry = self.hass.config_entries.async_get_entry(
            self.context["entry_id"]
        )
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        entry = self._reauth_entry
        if entry is None:
            return self.async_abort(reason="reauth_failed")

        errors: dict[str, str] = {}
        if user_input is not None:
            error = await self.hass.async_add_executor_job(
                _try_login,
                entry.data[CONF_HOST],
                user_input[CONF_PASSWORD],
                entry.data.get(CONF_PORT, DEFAULT_PORT),
                entry.options.get(CONF_TIMEOUT, entry.data.get(CONF_TIMEOUT, DEFAULT_TIMEOUT)),
            )
            if error is None:
                return self.async_update_reload_and_abort(
                    entry,
                    data={**entry.data, CONF_PASSWORD: user_input[CONF_PASSWORD]},
                )
            errors["base"] = error

        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({vol.Required(CONF_PASSWORD): str}),
            description_placeholders={"host": entry.data[CONF_HOST]},
            errors=errors,
        )

    # -- reconfigure (host / port changed) --------------------------------

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        entry = self.hass.config_entries.async_get_entry(self.context["entry_id"])
        if entry is None:
            return self.async_abort(reason="reconfigure_failed")
        self._reconfigure_entry = entry

        errors: dict[str, str] = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            port = user_input.get(CONF_PORT, DEFAULT_PORT)
            timeout = user_input.get(CONF_TIMEOUT, DEFAULT_TIMEOUT)

            error = await self.hass.async_add_executor_job(
                _try_login, host, user_input[CONF_PASSWORD], port, timeout
            )
            if error is None:
                return self.async_update_reload_and_abort(
                    entry,
                    unique_id=f"{host}:{port}",
                    data={
                        **entry.data,
                        CONF_HOST: host,
                        CONF_PASSWORD: user_input[CONF_PASSWORD],
                        CONF_PORT: port,
                        CONF_TIMEOUT: timeout,
                    },
                )
            errors["base"] = error

        defaults = {
            CONF_HOST: entry.data[CONF_HOST],
            CONF_PASSWORD: entry.data[CONF_PASSWORD],
            CONF_PORT: entry.data.get(CONF_PORT, DEFAULT_PORT),
            CONF_SCAN_INTERVAL: entry.options.get(
                CONF_SCAN_INTERVAL,
                entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
            ),
            CONF_TIMEOUT: entry.options.get(
                CONF_TIMEOUT, entry.data.get(CONF_TIMEOUT, DEFAULT_TIMEOUT)
            ),
        }
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=_connection_schema(defaults),
            description_placeholders={"host": entry.data[CONF_HOST]},
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return EMSHomeOptionsFlow()


class EMSHomeOptionsFlow(OptionsFlow):
    """Poll interval, timeouts and the live stream switches."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        entry = self.config_entry
        errors: dict[str, str] = {}

        if user_input is not None:
            tuning = user_input.get("tuning") or {}
            history = user_input.get("history") or {}
            notify = _notify_input(user_input, entry)
            after_charge = _after_charge_input(user_input, entry)
            auto = _auto_input(user_input, entry)
            if auto[CONF_AUTO_CHARGE_ENABLED] and not auto[CONF_AUTO_SURPLUS_ENTITY]:
                errors["base"] = "auto_needs_source"
            elif int(auto[CONF_AUTO_SOC_MIN]) >= int(auto[CONF_AUTO_SOC_FULL]):
                errors["base"] = "auto_bad_thresholds"
            pv_only = bool(
                user_input.get(
                    CONF_PV_ONLY_SAVINGS,
                    entry.options.get(CONF_PV_ONLY_SAVINGS, DEFAULT_PV_ONLY_SAVINGS),
                )
            )
            if pv_only and not user_input.get(CONF_PV_POWER_ENTITY):
                # Without the sensor every charge would silently count as grid energy.
                errors[CONF_PV_POWER_ENTITY] = "pv_only_needs_pv"
            if (
                after_charge[CONF_LOCK_AFTER_CHARGE]
                and after_charge[CONF_UNLOCK_AFTER_UNPLUG] != UNLOCK_STAY_LOCKED
                and not user_input.get(CONF_ENABLE_EVSE, True)
            ):
                # Only the stream says that the car left: the lock would stay forever.
                errors[CONF_ENABLE_EVSE] = "unlock_needs_evse"
            send_test = bool(notify.pop(CONF_NOTIFY_TEST, False))
            data = {
                CONF_MIN_CYCLE_POWER: tuning.get(
                    CONF_MIN_CYCLE_POWER, DEFAULT_MIN_CYCLE_POWER
                ),
                CONF_MIN_CYCLE_SECONDS: tuning.get(
                    CONF_MIN_CYCLE_SECONDS, DEFAULT_MIN_CYCLE_SECONDS
                ),
                CONF_IDLE_END_SECONDS: tuning.get(
                    CONF_IDLE_END_SECONDS, DEFAULT_IDLE_END_SECONDS
                ),
                CONF_NOISE_FLOOR: tuning.get(CONF_NOISE_FLOOR, DEFAULT_NOISE_FLOOR),
                CONF_SCAN_INTERVAL: user_input[CONF_SCAN_INTERVAL],
                CONF_TIMEOUT: user_input[CONF_TIMEOUT],
                CONF_LIVE_UPDATE_INTERVAL: user_input.get(
                    CONF_LIVE_UPDATE_INTERVAL,
                    entry.options.get(
                        CONF_LIVE_UPDATE_INTERVAL, DEFAULT_LIVE_UPDATE_INTERVAL
                    ),
                ),
                # Hidden with a single wallbox: keep what was stored.
                CONF_WALLBOX: user_input.get(CONF_WALLBOX)
                or entry.options.get(CONF_WALLBOX)
                or WALLBOX_AUTO,
                CONF_ENABLE_SMART_METER: user_input.get(CONF_ENABLE_SMART_METER, True),
                CONF_ENABLE_EVSE: user_input.get(CONF_ENABLE_EVSE, True),
                CONF_DEBUG_LOGGING: user_input.get(
                    CONF_DEBUG_LOGGING, DEFAULT_DEBUG_LOGGING
                ),
                **notify,
                **after_charge,
                **auto,
                # Missing sections must not reset previously stored options.
                CONF_HISTORY_ENABLED: history.get(
                    CONF_HISTORY_ENABLED,
                    entry.options.get(CONF_HISTORY_ENABLED, DEFAULT_HISTORY_ENABLED),
                ),
                CONF_HISTORY_RETENTION_MONTHS: history.get(
                    CONF_HISTORY_RETENTION_MONTHS,
                    entry.options.get(
                        CONF_HISTORY_RETENTION_MONTHS, DEFAULT_HISTORY_RETENTION_MONTHS
                    ),
                ),
                CONF_PV_POWER_ENTITY: user_input.get(CONF_PV_POWER_ENTITY) or None,
                CONF_BATTERY_POWER_ENTITY: user_input.get(CONF_BATTERY_POWER_ENTITY)
                or None,
                CONF_PV_ONLY_SAVINGS: pv_only,
                CONF_VEHICLE_ENTITY: _vehicle_input(user_input, entry),
                # The form always shows a value, so a missing key means the
                # field was cleared: costs are switched off.
                CONF_GRID_PRICE: _as_price(user_input.get(CONF_GRID_PRICE), 0.0),
                CONF_PV_PRICE: _as_price(
                    user_input.get(CONF_PV_PRICE), DEFAULT_PV_PRICE
                ),
            }

            if send_test:
                # Send the sample with the values from the form: the options are
                # stored after this handler returns, so reading them would send the
                # old service. A task is eager, hence the explicit arguments.
                self.hass.async_create_task(
                    _async_send_sample(
                        self.hass,
                        entry.entry_id,
                        notify.get(CONF_NOTIFY_SERVICE),
                        user_input.get(CONF_VEHICLE_ENTITY),
                    )
                )

            if errors:
                return self.async_show_form(
                    step_id="init", data_schema=options_schema(entry, getattr(self, "hass", None)), errors=errors
                )
            return self.async_create_entry(data=data)

        schema = options_schema(entry, getattr(self, "hass", None))
        return self.async_show_form(step_id="init", data_schema=schema, errors=errors)


def _async_send_sample(
    hass: Any, entry_id: str, service: str | None, vehicle: str | None
) -> Any:
    """Send one test notification with the values that are being saved."""
    from . import DOMAIN, DATA_COORDINATOR  # noqa: PLC0415 - avoid a cycle at import

    async def _run() -> None:
        coordinator = (
            hass.data.get(DOMAIN, {}).get(entry_id, {}).get(DATA_COORDINATOR)
        )
        if coordinator is None:
            return
        previous = (coordinator.notify_service, coordinator.notify_vehicle_entity)
        coordinator.notify_service = service or coordinator.notify_service
        coordinator.notify_vehicle_entity = vehicle
        try:
            await coordinator.async_send_test("finish", send=True)
        finally:
            coordinator.notify_service, coordinator.notify_vehicle_entity = previous

    return _run()


def _vehicle_input(user_input: dict, entry: ConfigEntry) -> str | None:
    """The car sensor – the old key is a migration aid, not a fallback forever."""
    if CONF_VEHICLE_ENTITY in user_input:
        return user_input.get(CONF_VEHICLE_ENTITY) or None
    if CONF_VEHICLE_ENTITY not in entry.options:
        return entry.options.get(CONF_NOTIFY_VEHICLE) or None
    return entry.options.get(CONF_VEHICLE_ENTITY) or None


def _notify_input(user_input: dict, entry: ConfigEntry | None = None) -> dict:
    """Read the notification section; the whole block is optional."""
    if "notify" not in user_input and entry is not None:
        # The section was not submitted (older flow, automation) – keep what is
        # stored instead of silently switching the notifications off.
        opts = entry.options
        return {
            key: opts.get(key)
            for key in (
                CONF_NOTIFY_ENABLED,
                CONF_NOTIFY_SERVICE,
                CONF_NOTIFY_ON_START,
                CONF_NOTIFY_ON_FINISH,
                CONF_NOTIFY_VEHICLE,
            )
            if key in opts
        }
    section = user_input.get("notify") or {}
    return {
        CONF_NOTIFY_ENABLED: bool(section.get(CONF_NOTIFY_ENABLED, False)),
        CONF_NOTIFY_TEST: bool(section.get(CONF_NOTIFY_TEST, False)),
        CONF_NOTIFY_CHANNEL: section.get(CONF_NOTIFY_CHANNEL) or None,
        CONF_NOTIFY_IMPORTANCE: section.get(CONF_NOTIFY_IMPORTANCE)
        or DEFAULT_NOTIFY_IMPORTANCE,
        CONF_NOTIFY_ICON: section.get(CONF_NOTIFY_ICON) or None,
        CONF_NOTIFY_TAG: section.get(CONF_NOTIFY_TAG) or None,
        CONF_NOTIFY_SERVICE: section.get(CONF_NOTIFY_SERVICE) or None,
        CONF_NOTIFY_ON_START: bool(
            section.get(CONF_NOTIFY_ON_START, DEFAULT_NOTIFY_ON_START)
        ),
        CONF_NOTIFY_ON_FINISH: bool(
            section.get(CONF_NOTIFY_ON_FINISH, DEFAULT_NOTIFY_ON_FINISH)
        ),
        CONF_NOTIFY_VEHICLE: section.get(CONF_NOTIFY_VEHICLE) or None,
    }


def _stored_unlock(options: Any) -> str:
    """The stored choice, or "stay locked" for anything the form cannot show."""
    value = options.get(CONF_UNLOCK_AFTER_UNPLUG)
    return value if value in UNLOCK_MODES else UNLOCK_STAY_LOCKED


def _after_charge_input(user_input: dict, entry: ConfigEntry) -> dict:
    """What happens to the wallbox after a charge; a missing section changes nothing."""
    section = user_input.get("after_charge") or {}
    return {
        CONF_LOCK_AFTER_CHARGE: bool(
            section.get(
                CONF_LOCK_AFTER_CHARGE,
                entry.options.get(CONF_LOCK_AFTER_CHARGE, DEFAULT_LOCK_AFTER_CHARGE),
            )
        ),
        CONF_UNLOCK_AFTER_UNPLUG: section.get(
            CONF_UNLOCK_AFTER_UNPLUG, _stored_unlock(entry.options)
        ),
    }


AUTO_FORM_KEYS = (
    CONF_AUTO_CHARGE_ENABLED,
    CONF_AUTO_SURPLUS_ENTITY,
    CONF_AUTO_SOC_ENTITY,
    CONF_AUTO_GUARD_ENTITY,
)
#: The form is grouped by release path: path 1 is the full house battery, path 2
#: the export, and the minimum battery level belongs to path 2 (the full level is
#: always above it, so it never limits path 1). The option keys are unchanged.
AUTO_SECTION_KEYS = {
    "auto": AUTO_FORM_KEYS,
    "auto_full": (CONF_AUTO_SOC_FULL,),
    "auto_export": (
        CONF_AUTO_SURPLUS_START,
        CONF_AUTO_SURPLUS_HOLD,
        CONF_AUTO_SOC_MIN,
    ),
    "auto_behavior": (),
}
#: Booleans the form shows instead of the internal enum values.
AUTO_SOLAR_ONLY = "auto_solar_only"
AUTO_WITHOUT_VEHICLE = "auto_release_without_vehicle"

AUTO_DEFAULTS = {
    CONF_AUTO_CHARGE_ENABLED: DEFAULT_AUTO_CHARGE_ENABLED,
    CONF_AUTO_SURPLUS_ENTITY: None,
    CONF_AUTO_SOC_ENTITY: None,
    CONF_AUTO_GUARD_ENTITY: None,
    CONF_AUTO_SURPLUS_START: DEFAULT_AUTO_SURPLUS_START_W,
    CONF_AUTO_SURPLUS_HOLD: DEFAULT_AUTO_SURPLUS_HOLD_S,
    CONF_AUTO_SOC_FULL: DEFAULT_AUTO_SOC_FULL_PCT,
    CONF_AUTO_SOC_MIN: DEFAULT_AUTO_SOC_MIN_PCT,
    CONF_AUTO_TARGET: DEFAULT_AUTO_TARGET_MODE,
    CONF_AUTO_NO_VEHICLE: DEFAULT_AUTO_NO_VEHICLE,
}


def _auto_input(user_input: dict, entry: ConfigEntry | None = None) -> dict:
    """Read the three optional sections; a missing section keeps what is stored.

    The form shows booleans for the two policies, the options store the enum
    values the controller understands.
    """
    stored = entry.options if entry is not None else {}
    values = {key: stored.get(key, AUTO_DEFAULTS[key]) for key in AUTO_DEFAULTS}
    for section_key, keys in AUTO_SECTION_KEYS.items():
        if section_key not in user_input:
            continue
        section = user_input.get(section_key) or {}
        for key in keys:
            if key in section:
                values[key] = section[key]
    if "auto" in user_input:
        # A submitted section is authoritative: a cleared field stays cleared.
        base = user_input.get("auto") or {}
        values[CONF_AUTO_CHARGE_ENABLED] = bool(
            base.get(CONF_AUTO_CHARGE_ENABLED, values[CONF_AUTO_CHARGE_ENABLED])
        )
        values[CONF_AUTO_SURPLUS_ENTITY] = base.get(CONF_AUTO_SURPLUS_ENTITY) or None
        values[CONF_AUTO_SOC_ENTITY] = base.get(CONF_AUTO_SOC_ENTITY) or None
        values[CONF_AUTO_GUARD_ENTITY] = base.get(CONF_AUTO_GUARD_ENTITY) or None

    behavior = user_input.get("auto_behavior") or {}
    if AUTO_SOLAR_ONLY in behavior:
        values[CONF_AUTO_TARGET] = "pv" if behavior[AUTO_SOLAR_ONLY] else "hybrid"
    if AUTO_WITHOUT_VEHICLE in behavior:
        values[CONF_AUTO_NO_VEHICLE] = (
            "allow_release" if behavior[AUTO_WITHOUT_VEHICLE] else "wait"
        )
    return values


def _as_price(value, fallback: float) -> float:
    """Empty field -> fallback (0 switches the cost calculation off)."""
    if value is None or value == "":
        return fallback
    try:
        return float(value)
    except (TypeError, ValueError):
        return fallback


def notify_services(hass: Any) -> list[str]:
    """All notify services the instance knows – the dropdown has to offer them."""
    try:
        services = hass.services.async_services().get("notify", {})
    except Exception:  # noqa: BLE001 - the dialog must still open
        return ["notify.notify"]
    names = sorted(f"notify.{name}" for name in services)
    return names or ["notify.notify"]


def notify_schema(entry: ConfigEntry, hass: Any = None) -> vol.Schema:
    """Notifications – collapsed by default, so the dialog stays short."""
    opts = entry.options
    available = notify_services(hass) if hass is not None else ["notify.notify"]
    current = opts.get(CONF_NOTIFY_SERVICE)
    if current and current not in available:
        available = [current, *available]

    return vol.Schema(
        {
            vol.Optional(
                CONF_NOTIFY_ENABLED,
                default=bool(opts.get(CONF_NOTIFY_ENABLED, False)),
            ): bool,
            vol.Optional(
                CONF_NOTIFY_SERVICE,
                description={"suggested_value": current or available[0]},
            ): vol.Any(
                None,
                selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=available,
                        mode=selector.SelectSelectorMode.DROPDOWN,
                        custom_value=False,
                    )
                ),
            ),
            vol.Optional(
                CONF_NOTIFY_CHANNEL,
                description={
                    "suggested_value": opts.get(
                        CONF_NOTIFY_CHANNEL, DEFAULT_NOTIFY_CHANNEL
                    )
                },
            ): vol.Any(
                None,
                selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=NOTIFY_CHANNEL_OPTIONS
                        + (
                            [opts[CONF_NOTIFY_CHANNEL]]
                            if opts.get(CONF_NOTIFY_CHANNEL)
                            and opts[CONF_NOTIFY_CHANNEL] not in NOTIFY_CHANNEL_OPTIONS
                            else []
                        ),
                        mode=selector.SelectSelectorMode.DROPDOWN,
                        custom_value=True,
                    )
                ),
            ),
            vol.Optional(
                CONF_NOTIFY_IMPORTANCE,
                description={
                    "suggested_value": opts.get(
                        CONF_NOTIFY_IMPORTANCE, DEFAULT_NOTIFY_IMPORTANCE
                    )
                },
            ): vol.Any(
                None,
                selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=NOTIFY_IMPORTANCE_OPTIONS,
                        mode=selector.SelectSelectorMode.DROPDOWN,
                        custom_value=False,
                    )
                ),
            ),
            vol.Optional(
                CONF_NOTIFY_ICON,
                description={
                    "suggested_value": opts.get(CONF_NOTIFY_ICON, DEFAULT_NOTIFY_ICON)
                },
            ): vol.Any(None, selector.IconSelector()),
            vol.Optional(
                CONF_NOTIFY_TAG,
                description={
                    "suggested_value": opts.get(CONF_NOTIFY_TAG, DEFAULT_NOTIFY_TAG)
                },
            ): vol.Any(None, str),
            vol.Optional(
                CONF_NOTIFY_TEST,
                default=False,
            ): bool,
            vol.Optional(
                CONF_NOTIFY_ON_START,
                default=bool(opts.get(CONF_NOTIFY_ON_START, DEFAULT_NOTIFY_ON_START)),
            ): bool,
            vol.Optional(
                CONF_NOTIFY_ON_FINISH,
                default=bool(
                    opts.get(CONF_NOTIFY_ON_FINISH, DEFAULT_NOTIFY_ON_FINISH)
                ),
            ): bool,
        }
    )


def after_charge_schema(entry: ConfigEntry) -> vol.Schema:
    """Lock the wallbox after a charge, and unlock it when the car leaves."""
    return vol.Schema(
        {
            vol.Optional(
                CONF_LOCK_AFTER_CHARGE,
                default=bool(
                    entry.options.get(CONF_LOCK_AFTER_CHARGE, DEFAULT_LOCK_AFTER_CHARGE)
                ),
            ): bool,
            # Required: the form then offers no "clear" button. "Stay locked" is a
            # choice of its own, and an emptied field would keep the old mode.
            vol.Required(
                CONF_UNLOCK_AFTER_UNPLUG, default=_stored_unlock(entry.options)
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=[UNLOCK_STAY_LOCKED, *UNLOCK_MODES],
                    mode=selector.SelectSelectorMode.DROPDOWN,
                    translation_key=CONF_UNLOCK_AFTER_UNPLUG,
                )
            ),
        }
    )


def own_export_sensor(entry: ConfigEntry, hass: Any = None) -> str | None:
    """Entity id of this integration's own grid export sensor, if it is enabled.

    It reports kW and is positive while exporting, which is exactly what the
    automatic needs; a signed grid sensor (negative = export) never releases.
    The sensor ships disabled: suggesting it then would store an entity without a
    state, and the automatic would sit in "data missing".
    """
    if hass is None:
        return None
    try:
        from homeassistant.helpers import entity_registry as er  # noqa: PLC0415

        registry = er.async_get(hass)
        entity_id = registry.async_get_entity_id(
            "sensor", DOMAIN, f"{entry.entry_id}_grid_power_export"
        )
        if entity_id is None:
            return None
        found = registry.async_get(entity_id)
        if found is None or found.disabled_by is not None:
            return None
        return entity_id
    except Exception:  # noqa: BLE001 - a missing registry only loses the suggestion
        return None


def wallbox_choices(entry: ConfigEntry, hass: Any = None) -> list[dict] | None:
    """Choices for the wallbox dropdown, or None when there is nothing to choose.

    Only an eMS Home with several wallboxes needs the field. The boxes come from the
    running integration (they are only known from the live stream); a stored choice
    is always offered, so the form still validates while that box is offline.
    """
    stored = entry.options.get(CONF_WALLBOX) or WALLBOX_AUTO
    boxes: list[dict] = []
    try:
        coordinator = (hass.data.get(DOMAIN) or {}).get(entry.entry_id, {}).get(
            DATA_COORDINATOR
        )
        if coordinator is not None:
            boxes = list(coordinator.wallbox_diagnostics)
    except Exception:  # noqa: BLE001 - no running entry only hides the field
        boxes = []
    if len(boxes) < 2 and stored == WALLBOX_AUTO:
        return None
    # The label of "auto" comes from the translations (selector.wallbox).
    choices = [{"value": WALLBOX_AUTO, "label": "Automatic"}]
    for box in boxes:
        serial = box.get("serial")
        label = f"SN {serial} · {box['uuid']}" if serial else str(box["uuid"])
        choices.append({"value": str(box["uuid"]), "label": label})
    if stored != WALLBOX_AUTO and stored not in {c["value"] for c in choices}:
        choices.append({"value": stored, "label": stored})
    return choices


def _wallbox_field(entry: ConfigEntry, hass: Any = None) -> dict:
    """The wallbox dropdown as a schema fragment – empty with a single wallbox."""
    choices = wallbox_choices(entry, hass)
    if choices is None:
        return {}
    return {
        vol.Optional(
            CONF_WALLBOX,
            default=entry.options.get(CONF_WALLBOX) or WALLBOX_AUTO,
        ): selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=choices,
                mode=selector.SelectSelectorMode.DROPDOWN,
                translation_key="wallbox",
            )
        )
    }


def options_schema(entry: ConfigEntry, hass: Any = None) -> vol.Schema:
    """The options form – kept out of the flow so it can be unit-tested."""
    return vol.Schema(
        {
            vol.Optional(
                CONF_SCAN_INTERVAL,
                default=entry.options.get(
                    CONF_SCAN_INTERVAL,
                    entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
                ),
            ): vol.All(int, vol.Range(min=MIN_SCAN_INTERVAL, max=MAX_SCAN_INTERVAL)),
            vol.Optional(
                CONF_TIMEOUT,
                default=entry.options.get(
                    CONF_TIMEOUT, entry.data.get(CONF_TIMEOUT, DEFAULT_TIMEOUT)
                ),
            ): vol.All(int, vol.Range(min=3, max=60)),
            vol.Optional(
                CONF_LIVE_UPDATE_INTERVAL,
                default=entry.options.get(
                    CONF_LIVE_UPDATE_INTERVAL, DEFAULT_LIVE_UPDATE_INTERVAL
                ),
            ): vol.All(
                vol.Coerce(int),
                vol.Range(min=MIN_LIVE_UPDATE_INTERVAL, max=MAX_LIVE_UPDATE_INTERVAL),
            ),
            vol.Optional(
                CONF_ENABLE_SMART_METER,
                default=entry.options.get(CONF_ENABLE_SMART_METER, True),
            ): bool,
            vol.Optional(
                CONF_ENABLE_EVSE,
                default=entry.options.get(CONF_ENABLE_EVSE, True),
            ): bool,
            **_wallbox_field(entry, hass),
            vol.Optional(
                CONF_DEBUG_LOGGING,
                default=entry.options.get(
                    CONF_DEBUG_LOGGING,
                    entry.data.get(CONF_DEBUG_LOGGING, DEFAULT_DEBUG_LOGGING),
                ),
            ): bool,
            vol.Optional(
                CONF_PV_POWER_ENTITY,
                description={
                    "suggested_value": entry.options.get(CONF_PV_POWER_ENTITY) or None
                },
            ): vol.Any(
                None, selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor"))
            ),
            vol.Optional(
                CONF_BATTERY_POWER_ENTITY,
                description={
                    "suggested_value": entry.options.get(CONF_BATTERY_POWER_ENTITY) or None
                },
            ): vol.Any(
                None, selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor"))
            ),
            vol.Optional(
                CONF_PV_ONLY_SAVINGS,
                default=bool(
                    entry.options.get(CONF_PV_ONLY_SAVINGS, DEFAULT_PV_ONLY_SAVINGS)
                ),
            ): bool,
            vol.Optional("tuning"): section(
                vol.Schema(
                    {
                        vol.Optional(
                            CONF_MIN_CYCLE_POWER,
                            default=entry.options.get(
                                CONF_MIN_CYCLE_POWER, DEFAULT_MIN_CYCLE_POWER
                            ),
                        ): vol.All(vol.Coerce(float), vol.Range(min=0.1, max=22)),
                        vol.Optional(
                            CONF_MIN_CYCLE_SECONDS,
                            default=entry.options.get(
                                CONF_MIN_CYCLE_SECONDS, DEFAULT_MIN_CYCLE_SECONDS
                            ),
                        ): vol.All(vol.Coerce(int), vol.Range(min=10, max=3600)),
                        vol.Optional(
                            CONF_IDLE_END_SECONDS,
                            default=entry.options.get(
                                CONF_IDLE_END_SECONDS, DEFAULT_IDLE_END_SECONDS
                            ),
                        ): vol.All(vol.Coerce(int), vol.Range(min=30, max=7200)),
                        vol.Optional(
                            CONF_NOISE_FLOOR,
                            default=entry.options.get(
                                CONF_NOISE_FLOOR, DEFAULT_NOISE_FLOOR
                            ),
                        ): vol.All(vol.Coerce(float), vol.Range(min=0.0, max=5.0)),
                    }
                ),
                {"collapsed": True},
            ),
            vol.Optional(
                CONF_VEHICLE_ENTITY,
                description={
                    "suggested_value": entry.options.get(CONF_VEHICLE_ENTITY)
                    or entry.options.get(CONF_NOTIFY_VEHICLE)
                },
            ): vol.Any(
                None, selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor"))
            ),
            vol.Optional("notify"): section(
                notify_schema(entry, hass), {"collapsed": True}
            ),
            vol.Optional("after_charge"): section(
                after_charge_schema(entry), {"collapsed": True}
            ),
            vol.Optional("auto"): section(
                vol.Schema(
                    {
                        vol.Optional(
                            CONF_AUTO_CHARGE_ENABLED,
                            default=bool(
                                entry.options.get(
                                    CONF_AUTO_CHARGE_ENABLED, DEFAULT_AUTO_CHARGE_ENABLED
                                )
                            ),
                        ): bool,
                        vol.Optional(
                            CONF_AUTO_SURPLUS_ENTITY,
                            description={
                                "suggested_value": entry.options.get(CONF_AUTO_SURPLUS_ENTITY)
                                or own_export_sensor(entry, hass)
                            },
                        ): vol.Any(
                            None,
                            selector.EntitySelector(
                                selector.EntitySelectorConfig(domain="sensor")
                            ),
                        ),
                        vol.Optional(
                            CONF_AUTO_SOC_ENTITY,
                            description={
                                "suggested_value": entry.options.get(CONF_AUTO_SOC_ENTITY)
                            },
                        ): vol.Any(
                            None,
                            selector.EntitySelector(
                                selector.EntitySelectorConfig(domain="sensor")
                            ),
                        ),
                        vol.Optional(
                            CONF_AUTO_GUARD_ENTITY,
                            description={
                                "suggested_value": entry.options.get(CONF_AUTO_GUARD_ENTITY)
                            },
                        ): vol.Any(
                            None,
                            selector.EntitySelector(
                                selector.EntitySelectorConfig(
                                    domain=["automation", "input_boolean", "switch"]
                                )
                            ),
                        ),
                    }
                ),
                {"collapsed": True},
            ),
            vol.Optional("auto_full"): section(
                vol.Schema(
                    {
                        vol.Optional(
                            CONF_AUTO_SOC_FULL,
                            default=int(
                                entry.options.get(CONF_AUTO_SOC_FULL, DEFAULT_AUTO_SOC_FULL_PCT)
                            ),
                        ): vol.All(vol.Coerce(int), vol.Range(min=20, max=100)),
                    }
                ),
                {"collapsed": True},
            ),
            vol.Optional("auto_export"): section(
                vol.Schema(
                    {
                        vol.Optional(
                            CONF_AUTO_SURPLUS_START,
                            default=float(
                                entry.options.get(
                                    CONF_AUTO_SURPLUS_START, DEFAULT_AUTO_SURPLUS_START_W
                                )
                            ),
                        ): vol.All(vol.Coerce(float), vol.Range(min=200, max=30000)),
                        vol.Optional(
                            CONF_AUTO_SURPLUS_HOLD,
                            default=int(
                                entry.options.get(
                                    CONF_AUTO_SURPLUS_HOLD, DEFAULT_AUTO_SURPLUS_HOLD_S
                                )
                            ),
                        ): vol.All(vol.Coerce(int), vol.Range(min=0, max=3600)),
                        vol.Optional(
                            CONF_AUTO_SOC_MIN,
                            default=int(
                                entry.options.get(CONF_AUTO_SOC_MIN, DEFAULT_AUTO_SOC_MIN_PCT)
                            ),
                        ): vol.All(vol.Coerce(int), vol.Range(min=0, max=95)),
                    }
                ),
                {"collapsed": True},
            ),
            vol.Optional("auto_behavior"): section(
                vol.Schema(
                    {
                        vol.Optional(
                            AUTO_SOLAR_ONLY,
                            default=entry.options.get(CONF_AUTO_TARGET)
                            == "pv",
                        ): bool,
                        vol.Optional(
                            AUTO_WITHOUT_VEHICLE,
                            default=entry.options.get(CONF_AUTO_NO_VEHICLE)
                            == "allow_release",
                        ): bool,
                    }
                ),
                {"collapsed": True},
            ),
            vol.Optional("history"): section(
                vol.Schema(
                    {
                        vol.Optional(
                            CONF_HISTORY_ENABLED,
                            default=entry.options.get(
                                CONF_HISTORY_ENABLED, DEFAULT_HISTORY_ENABLED
                            ),
                        ): bool,
                        vol.Optional(
                            CONF_HISTORY_RETENTION_MONTHS,
                            default=entry.options.get(
                                CONF_HISTORY_RETENTION_MONTHS,
                                DEFAULT_HISTORY_RETENTION_MONTHS,
                            ),
                        ): vol.All(int, vol.Range(min=0, max=600)),
                    }
                ),
                {"collapsed": True},
            ),
            vol.Optional(
                CONF_GRID_PRICE,
                # A suggestion, not a default: an empty field must reach us as
                # "no price" and switch the cost calculation off.
                description={
                    "suggested_value": entry.options.get(
                        CONF_GRID_PRICE, DEFAULT_GRID_PRICE
                    )
                },
            ): vol.Any(None, vol.All(vol.Coerce(float), vol.Range(min=0, max=10))),
            vol.Optional(
                CONF_PV_PRICE,
                description={
                    "suggested_value": entry.options.get(
                        CONF_PV_PRICE, DEFAULT_PV_PRICE
                    )
                },
            ): vol.Any(None, vol.All(vol.Coerce(float), vol.Range(min=0, max=10))),
        }
    )
