"""DataUpdateCoordinator for eMS Home."""
from __future__ import annotations

import asyncio

import logging
import time
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Optional

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    DEFAULT_LIVE_UPDATE_INTERVAL,
    DEFAULT_MIN_CYCLE_SECONDS,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MAX_LIVE_UPDATE_INTERVAL,
    MIN_LIVE_UPDATE_INTERVAL,
    UNLOCK_MODES,
    WALLBOX_AUTO,
)
from .ems_home_api import ChargeMode, ChargeModeConfig, DeviceStatus, EMobilityState, PhaseValues
from .ems_home_api import EMSHomeHTTP
from . import notifications
from .evse_ws import EVSEWebSocket
from .history import END_IDLE, END_UNPLUGGED, build_record, parse_utc
from .smart_meter_ws import SmartMeterWebSocket
from .ws_proto import EVSEReading, SmartMeterReading

_LOGGER = logging.getLogger(__name__)


def _utcnow() -> datetime:
    """Wall clock in UTC; one place so tests can drive it with the monotonic clock."""
    return datetime.now(timezone.utc)

#: Entity keys of the two number entities – the pending values are stored under
#: the same names they are read with.
PV_QUOTA_KEY = "pv_quota_number"
MIN_CHARGING_QUOTA_KEY = "min_charging_quota_number"


@dataclass
class WallboxSeen:
    """One wallbox that published on the (wildcard) wallbox stream in this run."""

    #: Position in order of first appearance – the automatic choice depends on it.
    order: int
    #: Last serial the box reported; the firmware sometimes sends an empty one.
    serial: str = ""
    last_seen: float = 0.0
    status: int | None = None


@dataclass
class EMSHomeData:
    """Snapshot handed to every entity."""

    device_status: DeviceStatus
    emobility_state: EMobilityState
    charge_mode: ChargeModeConfig
    smart_meter: Optional[SmartMeterReading] = None
    evse: Optional[EVSEReading] = None
    #: Energy of the current charging cycle, integrated by the coordinator when
    #: the firmware does not report it (some versions always send 0).
    #: True once the last charge finished: its snapshot, not the live tariffs, counts.
    session_ended: bool = False
    tracked_session_energy_wh: float = 0.0
    #: Share of that energy that came from the grid (rest: from the roof).
    tracked_session_grid_wh: float = 0.0
    #: Seconds actually spent charging in this cycle.
    tracked_session_seconds: float = 0.0
    #: Power the house produced itself (PV + battery discharge), in kW.
    self_supply_kw: float | None = None
    #: Tariffs from the options, used for the cost sensor.
    grid_price: float = 0.0
    pv_price: float = 0.0
    #: Snapshot of the last completed cycle, so a notification still has the
    #: numbers after the next session started.
    last_session: dict = field(default_factory=dict)
    #: The car's name from the optional vehicle sensor (card, notifications).
    vehicle_name: str | None = None
    #: Raw device flag, kept so a diagnostic can show what the firmware sent.
    overload_raw: bool | None = None
    #: Debounced: the device has to report it twice in a row before counting.
    overload_sustained: bool = False

    @property
    def _live_cycle(self) -> bool:
        """Is there something in the running cycle? Otherwise the last one counts."""
        return self.tracked_session_energy_wh > 0 or self.tracked_session_seconds > 0

    def _last(self, key: str) -> float:
        try:
            return float((self.last_session or {}).get(key) or 0)
        except (TypeError, ValueError):
            return 0.0

    @property
    def session_energy_kwh(self) -> float:
        """Energy of the running cycle – or of the last one until a new charge starts."""
        if self.evse is not None and self.evse.session_energy > 0:
            return self.evse.session_energy_kwh
        if self._live_cycle:
            return round(self.tracked_session_energy_wh / 1000, 3)
        return round(self._last("energy_kwh"), 3)

    @property
    def session_grid_kwh(self) -> float:
        if self._live_cycle:
            return round(self.tracked_session_grid_wh / 1000, 3)
        return round(self._last("energy_grid_kwh"), 3)

    @property
    def session_pv_kwh(self) -> float:
        if self._live_cycle:
            return max(round(self.session_energy_kwh - self.session_grid_kwh, 3), 0.0)
        return round(self._last("energy_pv_kwh"), 3)

    @property
    def session_charge_minutes(self) -> float:
        """Time the car actually charged – not the time it stayed plugged in."""
        if self._live_cycle:
            return round(self.tracked_session_seconds / 60, 1)
        return round(self._last("duration_min"), 1)

    @property
    def session_cost(self) -> float | None:
        """Cost of the cycle – None while no tariff is configured."""
        # A finished charge keeps the amount it was charged at; a later tariff change
        # must not rewrite it (the history does not reprice recorded sessions either).
        if self.session_ended:
            # Known or unknown: a finished charge is never repriced from today's tariff.
            return None if self.last_session.get("cost") is None else round(self._last("cost"), 3)
        if self.grid_price <= 0 and self.pv_price <= 0:
            return None
        return round(
            self.session_grid_kwh * self.grid_price + self.session_pv_kwh * self.pv_price, 3
        )

    @property
    def session_saved(self) -> float | None:
        """What the roof saved compared to buying everything."""
        if self.session_ended:
            return None if self.last_session.get("saved") is None else round(self._last("saved"), 3)
        if self.grid_price <= 0:
            return None
        return round(self.session_pv_kwh * max(self.grid_price - self.pv_price, 0), 3)

    @property
    def charging_power_kw(self) -> float:
        return round(self.emobility_state.ev_charging_power.total / 1_000_000, 3)

    @property
    def effective_pv_quota(self) -> int:
        return int(
            self.charge_mode.min_pv_power_quota
            or self.charge_mode.last_min_pv_power_quota
            or 0
        )

    @property
    def grid_power_kw(self) -> float:
        """Grid power in kW (positive = import)."""
        if self.smart_meter is None:
            return 0.0
        return round(self.smart_meter.power_total / 1000, 3)

    @property
    def is_locked(self) -> bool:
        return self.charge_mode.mode == ChargeMode.LOCK

    @property
    def charge_state(self) -> str:
        """idle / charging / locked – what the sensors and the card show."""
        if self.is_locked:
            return "locked"
        if self.evse is not None and self.evse.is_charging:
            return "charging"
        if self.charging_power_kw > 0:
            return "charging"
        return "idle"


class EMSHomeCoordinator(DataUpdateCoordinator[EMSHomeData]):
    """Polls the HTTP API and merges the pushed WebSocket streams."""

    def __init__(
        self,
        hass: HomeAssistant,
        client: EMSHomeHTTP,
        update_interval: int = DEFAULT_SCAN_INTERVAL,
        grid_price: float = 0.0,
        pv_price: float = 0.0,
        store=None,
        pv_power_entity: str | None = None,
        battery_power_entity: str | None = None,
        min_cycle_power: float | None = None,
        min_cycle_seconds: float | None = None,
        noise_floor: float | None = None,
        idle_end_seconds: float | None = None,
        debug_logging: bool = False,
        notify_enabled: bool = False,
        notify_service: str | None = None,
        notify_on_start: bool = False,
        notify_on_finish: bool = True,
        lock_after_charge: bool = False,
        notify_vehicle_entity: str | None = None,
        notify_channel: str | None = None,
        notify_importance: str | None = None,
        notify_tag: str | None = None,
        notify_icon: str | None = None,
        history=None,
        live_update_interval: float | None = None,
        wallbox: str | None = None,
        pv_only_savings: bool = False,
        unlock_mode: str | None = None,
    ) -> None:
        self.debug_logging = debug_logging
        if live_update_interval is not None:
            self.LIVE_UPDATE_INTERVAL = min(
                max(float(live_update_interval), float(MIN_LIVE_UPDATE_INTERVAL)),
                float(MAX_LIVE_UPDATE_INTERVAL),
            )
        #: The wallbox the user picked in the options, None = automatic.
        self.wallbox_option = wallbox if wallbox and wallbox != WALLBOX_AUTO else None
        self.notify_enabled = notify_enabled
        self.notify_service = notify_service
        self.notify_on_start = notify_on_start
        self.notify_on_finish = notify_on_finish
        #: Optional: switch the wallbox to "lock" when a charge ends.
        self.lock_after_charge = lock_after_charge
        #: Optional: lift that lock in this mode once the car is unplugged.
        self.unlock_mode = unlock_mode if unlock_mode in UNLOCK_MODES else None
        self.notify_vehicle_entity = notify_vehicle_entity
        self.notify_channel = notify_channel
        self.notify_importance = notify_importance
        self.notify_tag = notify_tag
        self.notify_icon = notify_icon
        if idle_end_seconds is not None:
            self.IDLE_END_SECONDS = min(max(float(idle_end_seconds), 30.0), 7200.0)
        if min_cycle_power is not None:
            self.MIN_CYCLE_POWER_KW = max(float(min_cycle_power), 0.1)
        if min_cycle_seconds is not None:
            self.MIN_CYCLE_SECONDS = max(float(min_cycle_seconds), 10.0)
        if noise_floor is not None:
            self.NOISE_FLOOR_KW = max(float(noise_floor), 0.0)
        self.client = client
        self._store = store
        #: ChargingHistory of this entry, or None (history disabled / tests).
        self._history = history
        self.pv_power_entity = pv_power_entity
        self.battery_power_entity = battery_power_entity
        #: Optional: only direct PV counts as own energy, the battery as grid.
        self.pv_only_savings = pv_only_savings
        self.grid_price = grid_price
        self.pv_price = pv_price
        self._last_session: dict = {}
        self._overload_samples = 0
        self._latest_smart_meter: Optional[SmartMeterReading] = None
        self._latest_evse: Optional[EVSEReading] = None
        self._poll_count = 0
        self._failed_polls = 0

        self._pending_mode: str | None = None
        #: key -> (value, deadline) for the numbers the device has not confirmed
        self._pending_quota: dict[str, tuple[int, float]] = {}
        # per charging cycle
        self._session_energy_wh = 0.0
        self._gate_energy_wh = 0.0
        self._gate_grid_wh = 0.0
        self._gate_seconds = 0.0
        self._flow_stopped_since = None
        self._integrated_state_id = None
        self._session_grid_wh = 0.0
        self._session_seconds = 0.0
        #: Energy per vehicle name during the running cycle. The finished charge
        #: belongs to the car that drew most of it, not to whatever the vehicle
        #: sensor says in the second the car leaves.
        self._vehicle_wh: dict[str, float] = {}
        self._session_prev: Optional[dict[str, float | bool]] = None
        #: True while nothing is running – the next charge starts a fresh cycle.
        self._session_ended = True
        #: When the power first rose above the gate, to time the confirmation.
        self._charge_since: Optional[float] = None
        self._energy_last_ts: Optional[float] = None
        #: Metadata of the running (or last finished) cycle for its history entry.
        self._cycle: Optional[dict] = None
        #: The finished entry, kept in the session store until the history has it.
        self._pending_record: Optional[dict] = None

        self.smart_meter_ws: Optional[SmartMeterWebSocket] = None
        self.evse_ws: Optional[EVSEWebSocket] = None
        #: Wallboxes seen on the stream in this run, by uuid.
        self._wallboxes: dict[str, WallboxSeen] = {}
        #: The automatic choice among several wallboxes, kept in the session store.
        self._wallbox_pick: str | None = None
        self._live_timer = None

        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=max(update_interval, 3)),
        )

    # ------------------------------------------------------------------
    # Persistence of the running cycle
    # ------------------------------------------------------------------

    async def async_load_session(self) -> None:
        """Restore the cycle after a restart – the figures must not reset."""
        if self._store is None:
            return
        try:
            stored = await self._store.async_load()
        except Exception as exc:  # noqa: BLE001 - a broken store must not block setup
            _LOGGER.debug("Could not restore the charging cycle: %s", exc)
            return
        if not isinstance(stored, dict):
            _LOGGER.debug("Ignoring stored cycle: not a mapping")
            return
        try:
            # Validate everything first: a half-valid file must not leave the cycle
            # in a state that the next poll trips over (dict() on a list, etc.).
            energy = float(stored.get("energy_wh") or 0)
            grid = float(stored.get("grid_wh") or 0)
            seconds = float(stored.get("seconds") or 0)
            prev = stored.get("prev")
            last_session = stored.get("last_session") or {}
            if prev is not None and not isinstance(prev, dict):
                raise TypeError("prev")
            if not isinstance(last_session, dict):
                raise TypeError("last_session")
        except (TypeError, ValueError):
            # A hand-edited or half-written file must not abort the setup.
            _LOGGER.warning("Stored charging cycle is damaged, starting fresh")
            return
        self._session_energy_wh = energy
        self._session_grid_wh = grid
        self._session_seconds = seconds
        self._session_prev = prev
        self._last_session = last_session
        # Older files have no votes, a damaged entry only loses its vote.
        votes = stored.get("vehicle_wh")
        self._vehicle_wh = {}
        if isinstance(votes, dict):
            for name, value in votes.items():
                try:
                    if isinstance(name, str) and name and float(value) > 0:
                        self._vehicle_wh[name] = float(value)
                except (TypeError, ValueError):
                    continue

        # A restart in the middle of a charge must continue the cycle, not start a
        # new one: the restored counters would be wiped by the confirmation gate.
        ended = stored.get("ended")
        if ended is None:
            ended = self._session_energy_wh <= 0
        self._session_ended = bool(ended)
        self._charge_since = None
        self._energy_last_ts = None

        # Older files have neither key; a damaged one only loses the history link.
        cycle = stored.get("cycle")
        record = stored.get("pending_record")
        self._cycle = dict(cycle) if isinstance(cycle, dict) and cycle.get("id") else None
        self._pending_record = (
            dict(record) if isinstance(record, dict) and record.get("id") else None
        )
        history = getattr(self, "_history", None)
        if history is not None and not history.configured_enabled:
            self._pending_record = None
        # Older files have no wallbox choice; anything but a uuid string is ignored.
        pick = stored.get("wallbox_uuid")
        self._wallbox_pick = pick if isinstance(pick, str) and pick else None
        # The first poll checks whether the wallbox is still locked at all.
        self._own_lock = stored.get("own_lock") is True
        if not self._session_ended:
            self._resume_cycle()
        self._reconcile_history()
        _LOGGER.debug(
            "Restored charging cycle: %.2f kWh (%.2f kWh from the grid)",
            self._session_energy_wh / 1000,
            self._session_grid_wh / 1000,
        )

    #: Writing the session state on every frame restarts the store's own delay, so
    #: the file was never written while a charge was running. Persist at most once
    #: per interval, plus immediately when a cycle ends.
    PERSIST_INTERVAL = 20.0
    #: Delay handed to the store; must stay below PERSIST_INTERVAL.
    PERSIST_DELAY = 5.0

    @callback
    def _persist_session(self, *, force: bool = False) -> None:
        store = getattr(self, "_store", None)
        if store is None:
            return
        now = time.monotonic()
        if not force and now - getattr(self, "_last_persist", 0.0) < self.PERSIST_INTERVAL:
            return
        self._last_persist = now
        store.async_delay_save(
            lambda: {
                "energy_wh": self._session_energy_wh,
                "grid_wh": self._session_grid_wh,
                "seconds": self._session_seconds,
                "vehicle_wh": dict(getattr(self, "_vehicle_wh", None) or {}),
                "prev": self._session_prev,
                "ended": self._session_ended,
                "last_session": self._last_session,
                # Kept outside last_session: every key there becomes a sensor attribute.
                "cycle": getattr(self, "_cycle", None),
                "pending_record": getattr(self, "_pending_record", None),
                # Several wallboxes: which one the entities follow after a restart.
                "wallbox_uuid": getattr(self, "_wallbox_pick", None),
                # The wallbox is locked because a charge ended, not by the user.
                "own_lock": self._own_lock,
            },
            # Shorter than PERSIST_INTERVAL, otherwise the timer is restarted before
            # it fires and nothing is ever written during a charge.
            self.PERSIST_DELAY,
        )

    # ------------------------------------------------------------------
    # Charging history (one entry per finished cycle)
    # ------------------------------------------------------------------

    #: Intervals this long are not integrated (restart / gap protection); during a
    #: running cycle they are summed up as ``gap_s``.
    GAP_MIN_SECONDS = 300.0

    def _new_cycle(self, started_at: datetime) -> dict:
        evse = getattr(self, "_latest_evse", None)
        return {
            "id": uuid.uuid4().hex,
            "started_at": started_at.isoformat(),
            "wallbox_uuid": getattr(evse, "uuid", None) or None,
            "mode_start": self._mode(),
            "last_flow_at": None,
            "last_sample_at": None,
            "gap_s": 0.0,
            "restarts": 0,
        }

    def _start_cycle_record(self, gate_seconds: float) -> None:
        """A charge was confirmed: give it an id and its wall-clock start.

        The gate timed the charge on the monotonic clock, so the start is
        reconstructed as now minus the time spent above the gate.
        """
        now = _utcnow()
        self._cycle = self._new_cycle(now - timedelta(seconds=max(float(gate_seconds), 0.0)))

    def _resume_cycle(self) -> None:
        """A restart restored a running cycle: keep its id and count the restart."""
        if not self._cycle:
            # Saved by a release without history: the charge gets an id now and a
            # start estimated from its charging time.
            started = _utcnow() - timedelta(seconds=self._session_seconds)
            self._cycle = self._new_cycle(started)
        self._cycle["restarts"] = int(self._cycle.get("restarts") or 0) + 1
        # Written right away, so a second restart before the next save still counts.
        self._persist_session(force=True)

    def _reconcile_history(self) -> None:
        """Add the last finished entry if the history store missed it (crash)."""
        history = getattr(self, "_history", None)
        record = getattr(self, "_pending_record", None)
        if history is None or not record:
            return
        history.reconcile(record)

    def _track_cycle_clock(self, previous: float | None, now: float, flowing: bool) -> None:
        """Wall-clock bookkeeping of a running cycle: last flow and gaps."""
        cycle = getattr(self, "_cycle", None)
        if cycle is None:
            return
        wall = _utcnow()
        last_sample = parse_utc(cycle.get("last_sample_at"))
        cycle["last_sample_at"] = wall.isoformat()
        if flowing:
            cycle["last_flow_at"] = wall.isoformat()
        if previous is not None:
            gap = now - previous
        elif last_sample is not None:
            # The time base was dropped (restart, failed or stale poll): the wall
            # clock is the only measure of how long nothing was recorded.
            gap = (wall - last_sample).total_seconds()
        else:
            gap = 0.0
        if gap >= self.GAP_MIN_SECONDS:
            cycle["gap_s"] = float(cycle.get("gap_s") or 0) + gap

    def _record_history(self, end_reason: str, still_plugged: bool) -> None:
        """Write the finished cycle into the history (upsert by id)."""
        try:
            self._record_history_inner(end_reason, still_plugged)
        except Exception:  # noqa: BLE001 - must not break the cycle bookkeeping
            _LOGGER.exception("Could not record the charge in the history")

    def _record_history_inner(self, end_reason: str, still_plugged: bool) -> None:
        history = getattr(self, "_history", None)
        if history is not None and not history.configured_enabled:
            self._pending_record = None
            return
        cycle = getattr(self, "_cycle", None)
        session = self._last_session or {}
        if not cycle or not cycle.get("id") or not session:
            return
        priced = self.grid_price > 0 or self.pv_price > 0
        pv_kwh = float(session.get("energy_pv_kwh") or 0)
        record = build_record(
            cycle=cycle,
            ended_at=session.get("ended_at"),
            energy_wh=self._session_energy_wh,
            grid_wh=self._session_grid_wh,
            seconds=self._session_seconds,
            grid_price=self.grid_price if priced else None,
            pv_price=self.pv_price if priced else None,
            cost=session.get("cost"),
            # Same formula as the finish event, but stored.
            saved=(
                round(pv_kwh * max(self.grid_price - self.pv_price, 0), 3)
                if self.grid_price > 0
                else None
            ),
            mode_end=self._mode(),
            vehicle=session.get("vehicle"),
            end_reason=end_reason,
            still_plugged=still_plugged,
            now=_utcnow(),
        )
        self._pending_record = record
        self._persist_session(force=True)
        history = getattr(self, "_history", None)
        if history is not None:
            history.upsert(record)

    @callback
    def async_apply_correction(self, record: dict) -> bool:
        """Carry a corrected history entry over to the snapshot of the last charge.

        The session sensors and the card read that snapshot, so a corrected car or
        tariff would otherwise keep its old value there until the next charge ends.
        Only the last finished charge has one; every other entry is history only.
        """
        pending = getattr(self, "_pending_record", None)
        if not self._last_session or not pending or pending.get("id") != record.get("id"):
            return False
        self._pending_record = {**pending, **record}
        session = {**self._last_session, "vehicle": record.get("vehicle")}
        for key in ("cost", "saved"):
            session.pop(key, None)
            if record.get(key) is not None:
                session[key] = record[key]
        self._last_session = session
        if self.data is not None:
            self.data.last_session = dict(session)
        self._persist_session(force=True)
        return True

    async def async_flush_history(self) -> None:
        """Force pending history writes (unload / reload)."""
        history = getattr(self, "_history", None)
        if history is not None:
            await history.async_flush()

    def history_diagnostics(self) -> dict:
        history = getattr(self, "_history", None)
        if history is None:
            return {
                "enabled": False,
                "sessions": 0,
                "load_error": None,
                "last_write_at": None,
                "reconciled": 0,
            }
        return history.diagnostics()

    # ------------------------------------------------------------------
    # WebSocket lifecycle
    # ------------------------------------------------------------------

    async def async_start_websockets(
        self, smart_meter: bool = True, evse: bool = True
    ) -> None:
        """Start the live streams – each switch is independent."""
        token = self.client.token
        if not token:
            _LOGGER.warning("Cannot start the live streams – no access token yet")
            return

        if smart_meter:
            self.smart_meter_ws = SmartMeterWebSocket(
                self.client.host,
                token,
                self._on_smart_meter_reading,
                self.client.port,
                on_state_change=self._on_stream_state_change,
            )
        if evse:
            self.evse_ws = EVSEWebSocket(
                self.client.host,
                token,
                self._on_evse_reading,
                self.client.port,
                on_state_change=self._on_stream_state_change,
            )

        # Without the wallbox stream nothing reports the car's plug state, so the
        # cycle has to end on the power alone.
        self._plugged = self.evse_ws is not None

        for stream in (self.smart_meter_ws, self.evse_ws):
            if stream is not None:
                await stream.start()

    async def async_stop_websockets(self) -> None:
        # Set before the clients stop: a task scheduled by the finishing cycle must
        # not lock the wallbox of an entry that is on its way out.
        self.unloading = True
        self._cancel_live_update()
        for client in (self.smart_meter_ws, self.evse_ws):
            if client is not None:
                await client.stop()
        self.smart_meter_ws = None
        self.evse_ws = None

    @callback
    def _on_stream_state_change(self, _connected: bool) -> None:
        """Refresh entities so stream availability is reflected immediately."""
        self.async_update_listeners()

    # ------------------------------------------------------------------
    # Stream callbacks
    # ------------------------------------------------------------------

    #: Default for the live update interval (option "live_update_interval").
    LIVE_UPDATE_INTERVAL = float(DEFAULT_LIVE_UPDATE_INTERVAL)
    #: The wallbox sends about once per second, with or without a car. A configured or
    #: remembered box that stayed silent this long while another one publishes is gone.
    WALLBOX_FALLBACK_SECONDS = 300.0

    @callback
    def _request_live_update(self, urgent: bool = False) -> None:
        """Hand the live values to the entities, at most once per interval.

        The meter pushes about five frames per second and the wallbox one. Every
        entity update that changes a value is a row in the recorder database, so the
        streams are throttled to the live update interval. The last frame of a window
        is never lost: a trailing update follows at the end of it. Urgent changes
        (plug-in, unplug, status) go out at once.
        """
        now = time.monotonic()
        last = getattr(self, "_last_live_update", None)
        if urgent or last is None or now - last >= self.LIVE_UPDATE_INTERVAL:
            self._cancel_live_update()
            self._last_live_update = now
            self.async_update_listeners()
            return
        if getattr(self, "_live_timer", None) is not None:
            return  # the trailing update of this window is already scheduled
        hass = getattr(self, "hass", None)
        if hass is None or getattr(self, "unloading", False):
            return  # nothing may fire after the entry started to unload
        self._live_timer = async_call_later(
            hass, self.LIVE_UPDATE_INTERVAL - (now - last), self._async_live_update_due
        )

    @callback
    def _async_live_update_due(self, _now=None) -> None:
        self._live_timer = None
        if getattr(self, "unloading", False):
            return
        self._last_live_update = time.monotonic()
        self.async_update_listeners()

    @callback
    def _cancel_live_update(self) -> None:
        timer = getattr(self, "_live_timer", None)
        self._live_timer = None
        if timer is not None:
            timer()

    @callback
    def _on_smart_meter_reading(self, reading: SmartMeterReading) -> None:
        # Stored on every frame: the session accounting reads the newest value.
        self._latest_smart_meter = reading
        if self.data is not None:
            self.data.smart_meter = reading
        self._request_live_update()

    # ------------------------------------------------------------------
    # Several wallboxes on one stream
    # ------------------------------------------------------------------

    def _note_wallbox(self, reading: EVSEReading) -> bool:
        """Remember the box of this frame; True when it was not seen before."""
        boxes = self.__dict__.setdefault("_wallboxes", {})
        now = time.monotonic()
        seen = boxes.get(reading.uuid)
        new = seen is None
        if new:
            seen = boxes[reading.uuid] = WallboxSeen(order=len(boxes))
            if getattr(self, "_first_evse_frame_at", None) is None:
                self._first_evse_frame_at = now
        if reading.evse_serial:
            seen.serial = reading.evse_serial
        elif seen.serial:
            # The firmware sometimes sends an empty serial; it did not change.
            reading.evse_serial = seen.serial
        seen.last_seen = now
        seen.status = reading.evse_status
        return new

    def _automatic_wallbox(self) -> str | None:
        """The first box with a serial number, else the first box seen."""
        boxes = sorted(self._wallboxes.items(), key=lambda item: item[1].order)
        if not boxes:
            return None
        with_serial = [uuid for uuid, seen in boxes if seen.serial]
        return with_serial[0] if with_serial else boxes[0][0]

    def _wallbox_silent_too_long(self, wanted: str) -> bool:
        """The wanted box never sent in this run while others did, for long enough."""
        if wanted in self._wallboxes or not self._wallboxes:
            return False
        first = getattr(self, "_first_evse_frame_at", None)
        return first is not None and time.monotonic() - first >= self.WALLBOX_FALLBACK_SECONDS

    def _select_wallbox(self) -> str | None:
        """Which wallbox the entities and the charge detection follow.

        The stream subscribes with a wildcard, so every wallbox of the eMS Home
        publishes on it. Exposing whichever frame came last made serial and status
        alternate between the boxes (and mixed their plug state in the charge
        cycle). One box is followed instead: the one picked in the options, else the
        remembered automatic choice, else the first box that reports a serial number.
        """
        boxes = self.__dict__.setdefault("_wallboxes", {})
        configured = getattr(self, "wallbox_option", None)
        if configured:
            if not self._wallbox_silent_too_long(configured):
                self._wallbox_mode = "configured"
                return configured
            # Replaced or removed: follow another box for now, the option wins as
            # soon as its box publishes again.
            self._warn_wallbox_gone(configured)
            self._wallbox_mode = "fallback"
            return self._automatic_wallbox()

        pick = getattr(self, "_wallbox_pick", None)
        if pick and self._wallbox_silent_too_long(pick):
            self._warn_wallbox_gone(pick)
            pick = self._wallbox_pick = None
            self._wallbox_fell_back = True
            if len(boxes) < 2:
                self._persist_session(force=True)
        if pick:
            self._wallbox_mode = (
                "fallback" if getattr(self, "_wallbox_fell_back", False)
                else getattr(self, "_wallbox_pick_origin", "persisted")
            )
            return pick
        if len(boxes) < 2:
            # One box: nothing to choose and nothing to remember, so a replaced
            # wallbox is picked up at once.
            self._wallbox_mode = (
                "fallback" if getattr(self, "_wallbox_fell_back", False) else "single"
            )
            return next(iter(boxes), None)
        self._wallbox_pick = self._automatic_wallbox()
        self._wallbox_pick_origin = "automatic"
        self._wallbox_mode = (
            "fallback" if getattr(self, "_wallbox_fell_back", False) else "automatic"
        )
        self._persist_session(force=True)
        return self._wallbox_pick

    def _warn_wallbox_gone(self, uuid: str) -> None:
        warned = self.__dict__.setdefault("_wallbox_gone_warned", set())
        if uuid in warned:
            return
        warned.add(uuid)
        _LOGGER.warning(
            "Wallbox %s has not published for %d s while other wallboxes did – "
            "following %s instead. Check Configure → Wallbox if it was replaced",
            uuid,
            int(self.WALLBOX_FALLBACK_SECONDS),
            self._automatic_wallbox() or "none",
        )

    def _describe_wallbox(self, uuid: str) -> str:
        seen = self._wallboxes.get(uuid)
        serial = seen.serial if seen is not None else ""
        return f"{uuid} (serial {serial})" if serial else f"{uuid} (no serial)"

    @callback
    def _on_evse_reading(self, reading: EVSEReading) -> None:
        if not reading.uuid:
            # A frame without a wallbox id cannot be attributed. Counting it as a box
            # would turn a single wallbox into "several" for the rest of the run;
            # it is only used while no box with an id has been seen at all.
            if getattr(self, "_wallboxes", None):
                return
        else:
            new_box = self._note_wallbox(reading)
            selected = self._select_wallbox()
            if new_box and len(self._wallboxes) > 1:
                boxes = sorted(self._wallboxes.items(), key=lambda item: item[1].order)
                _LOGGER.warning(
                    "Several wallboxes publish on the live stream: %s. The wallbox "
                    "entities follow %s. Choose another one under Configure → Wallbox",
                    ", ".join(self._describe_wallbox(uuid) for uuid, _ in boxes),
                    selected,
                )
            if reading.uuid != selected:
                return  # another wallbox: only remembered, never shown or tracked

        previous = getattr(self, "_latest_evse", None)
        urgent = (
            previous is None
            or previous.uuid != reading.uuid
            or previous.evse_status != reading.evse_status
            or previous.is_plugged != reading.is_plugged
            or previous.evse_serial != reading.evse_serial
            or previous.evse_error_code != reading.evse_error_code
        )
        self._track_session_cycle(reading)
        self._latest_evse = reading
        self._track_unplug(reading)
        if self.data is not None:
            self.data.evse = reading
            self.data.tracked_session_energy_wh = self._session_energy_wh
            self.data.tracked_session_grid_wh = self._session_grid_wh
            self.data.tracked_session_seconds = self._session_seconds
            self.data.last_session = dict(self._last_session)
        self._request_live_update(urgent=urgent)

    def wallbox_frames_fresh(self) -> bool:
        """False when several boxes publish and the followed one fell silent.

        The other boxes keep the stream alive, so the stream's age alone would keep
        the last values of a dead wallbox on screen. With one box the stream age is
        the box's age and nothing extra is needed.
        """
        latest = getattr(self, "_latest_evse", None)
        boxes = getattr(self, "_wallboxes", None) or {}
        if latest is None or len(boxes) < 2:
            return True
        seen = boxes.get(latest.uuid)
        return seen is None or time.monotonic() - seen.last_seen <= self.EVSE_MAX_AGE

    @property
    def wallbox_diagnostics(self) -> list[dict]:
        """Every wallbox seen on the stream, and which one is followed."""
        now = time.monotonic()
        selected = getattr(self, "_latest_evse", None)
        selected_uuid = selected.uuid if selected is not None else None
        return [
            {
                "uuid": uuid,
                "serial": seen.serial or None,
                "status": seen.status,
                "seconds_since_last_frame": round(now - seen.last_seen, 1),
                "selected": uuid == selected_uuid,
            }
            for uuid, seen in sorted(
                getattr(self, "_wallboxes", {}).items(), key=lambda item: item[1].order
            )
        ]

    @property
    def stream_stats(self) -> dict[str, dict]:
        """Connection statistics for diagnostics."""
        stats: dict[str, dict] = {}
        for name, ws in (("smart_meter", self.smart_meter_ws), ("evse", self.evse_ws)):
            if ws is None:
                continue
            plain = ws.stats.as_dict()
            # The debug line below reads frames/age; as_dict() names them
            # frames_received/seconds_since_last_frame and used to raise KeyError.
            stats[name] = {
                **plain,
                "connected": plain["connected"],
                "frames": plain["frames_received"],
                "reconnects": plain["reconnects"],
                "age": plain["seconds_since_last_frame"],
            }
        return stats

    # ------------------------------------------------------------------
    # HTTP poll
    # ------------------------------------------------------------------

    async def _async_update_data(self) -> EMSHomeData:
        self._poll_count += 1

        try:
            (
                device_status,
                emobility_state,
                charge_mode,
                emobility_fresh,
            ) = await self.hass.async_add_executor_job(self._fetch_all)
        except Exception as exc:  # noqa: BLE001
            self._failed_polls += 1
            # The eMS Home occasionally stalls for a few seconds. Marking every
            # entity unavailable for a single missed poll is worse than briefly
            # showing the previous values – the live streams keep them fresh.
            self._overload_samples = 0
            # A failed poll says nothing about the charge: drop the time base so the
            # unanswered gap is not integrated, and stop the idle/start clocks from
            # counting a gap as confirmed.
            self._energy_last_ts = None
            self._flow_stopped_since = None
            self._charge_since = None
            if self.data is not None and self._failed_polls < 2:
                _LOGGER.warning(
                    "Poll failed (%s) – keeping the last values, retrying in %ss",
                    exc,
                    self.update_interval.total_seconds() if self.update_interval else "?",
                )
                return self.data
            raise UpdateFailed(f"Error communicating with eMS Home: {exc}") from exc

        self._failed_polls = 0

        # A confirmed value clears the optimistic one immediately – waiting for the
        # 20 s timeout would leave a lie on screen after the device answered.
        if self._pending_mode is not None and charge_mode.mode == self._pending_mode:
            self._pending_mode = None
        self._review_own_lock(charge_mode.mode)
        if self.evse_connected:
            # The frames normally decide this; a wallbox that only reports changes
            # sends a single "no vehicle" and nothing after it.
            self._unlock_if_car_left()
        if getattr(self, "debug_logging", False) and self._poll_count % 3 == 0:
            # Once a minute: is data actually flowing? That is what the debug
            # option promises (and the docs describe).
            parts = []
            for name, info in self.stream_stats.items():
                parts.append(
                    f"{name}: {'up' if info['connected'] else 'DOWN'}, "
                    f"{info['frames']} frames, {info['reconnects']} reconnects, "
                    f"last frame {info['age'] if info['age'] is not None else '-'}s ago"
                )
            _LOGGER.info("Streams | %s | poll #%d", " | ".join(parts) or "none", self._poll_count)

        confirmed_quotas = {
            PV_QUOTA_KEY: (
                charge_mode.min_pv_power_quota,
                charge_mode.last_min_pv_power_quota,
            ),
            MIN_CHARGING_QUOTA_KEY: (
                charge_mode.min_charging_power_quota,
                charge_mode.last_min_charging_power_quota,
            ),
        }
        now_mono = time.monotonic()
        for key, (value, deadline) in list(self._pending_quota.items()):
            if value in confirmed_quotas.get(key, ()) or deadline <= now_mono:
                self._pending_quota.pop(key, None)

        _LOGGER.debug(
            "Poll #%d – charging %.3f kW, mode %s",
            self._poll_count,
            emobility_state.ev_charging_power.total / 1_000_000,
            charge_mode.mode,
        )

        if emobility_fresh:
            self._accumulate_session_energy(emobility_state)
        else:
            # A reused power value is not a measurement. Integrating it would invent
            # energy, and a stale zero would count as confirmed idle time, so drop
            # the time base and every confirmation clock until a real reading arrives.
            self._energy_last_ts = None
            self._flow_stopped_since = None
            self._charge_since = None

        # None when the device did not say anything (null / missing field).
        raw_overload = emobility_state.overload_protection_active
        self._update_overload_counter(raw_overload, emobility_fresh)

        return EMSHomeData(
            overload_raw=raw_overload,
            overload_sustained=self._overload_samples >= self.OVERLOAD_CONFIRM_SAMPLES,
            vehicle_name=self._vehicle() or None,
            device_status=device_status,
            emobility_state=emobility_state,
            charge_mode=charge_mode,
            smart_meter=self._latest_smart_meter,
            evse=self._latest_evse,
            session_ended=self._session_ended,
            tracked_session_energy_wh=self._session_energy_wh,
            tracked_session_grid_wh=self._session_grid_wh,
            tracked_session_seconds=self._session_seconds,
            grid_price=self.grid_price,
            pv_price=self.pv_price,
            self_supply_kw=self._self_supply_kw(),
            last_session=dict(self._last_session),
        )

    #: A meter frame older than this is not used for the source split.
    METER_MAX_AGE = 60.0
    #: How long the wallbox values stay valid without a frame. The box sends about
    #: once per second (measured with and without a car), but a 60 s window made its
    #: sensors flap to unavailable around reconnects; 15 minutes is generous on purpose.
    EVSE_MAX_AGE = 900.0
    #: A charge only counts as a session above this power …
    MIN_CYCLE_POWER_KW = 1.0
    #: … and only when it lasts at least this long. The wallbox reports single
    #: samples of 0,11–0,27 kW every few minutes while plugged in; those are not
    #: charging and must not start a new cycle.
    MIN_CYCLE_SECONDS = float(DEFAULT_MIN_CYCLE_SECONDS)
    #: Below this the integration does not integrate at all (standby noise).
    NOISE_FLOOR_KW = 0.35

    def _entity_power_kw(self, entity_id: str | None) -> float | None:
        """Read a power sensor and normalise it to kW."""
        if not entity_id:
            return None
        hass = getattr(self, "hass", None)
        if hass is None:
            return None
        state = hass.states.get(entity_id)
        if state is None or state.state in ("unknown", "unavailable"):
            return None
        try:
            value = float(state.state)
        except (TypeError, ValueError):
            return None
        unit = str(state.attributes.get("unit_of_measurement", "W")).lower()
        if unit in ("kw", "kilowatt"):
            return value
        if unit in ("mw", "megawatt"):
            return value * 1000
        return value / 1000  # W is the default for power sensors

    def _self_supply_kw(self) -> float | None:
        """Own generation: PV plus battery discharge (positive = discharging).

        Returns None when neither sensor is configured, so the caller can fall
        back to the meter-only attribution.
        """
        pv = self._entity_power_kw(getattr(self, "pv_power_entity", None))
        battery = self._entity_power_kw(getattr(self, "battery_power_entity", None))
        if pv is None and battery is None:
            return None
        return max(pv or 0.0, 0.0) + max(battery or 0.0, 0.0)

    def _grid_share_kw(self, power_kw: float) -> float | None:
        """How much of the car's draw came from the grid, or None if unknown."""
        if getattr(self, "pv_only_savings", False):
            # Only what the PV sensor reports right now is own energy. No meter cap:
            # a discharging house battery lowers the import, so the cap would book its
            # energy as solar again. Without a PV reading the callers count it as grid.
            pv_kw = self._entity_power_kw(getattr(self, "pv_power_entity", None))
            return None if pv_kw is None else max(power_kw - max(pv_kw, 0.0), 0.0)

        self_kw = self._self_supply_kw()
        meter_kw = self._current_grid_kw()

        if self_kw is not None:
            # Own generation covers the car first; the meter caps what could
            # actually have been imported.
            share = max(power_kw - self_kw, 0.0)
            if meter_kw is not None:
                share = min(share, meter_kw)
            return min(share, power_kw)

        if meter_kw is not None:
            return min(meter_kw, power_kw)
        return None

    def _current_grid_kw(self) -> float | None:
        """Grid power in kW, or None when there is no usable meter reading."""
        if self._latest_smart_meter is None:
            return None
        stream = getattr(self, "smart_meter_ws", None)
        if stream is not None and stream.stats.seconds_since_frame > self.METER_MAX_AGE:
            return None
        return max(self._latest_smart_meter.power_total / 1000, 0.0)

    # ------------------------------------------------------------------
    # Per-cycle session energy
    # ------------------------------------------------------------------

    @callback
    def _track_session_cycle(self, reading: EVSEReading) -> None:
        """Start a new cycle when the car is plugged in or the counter restarts."""
        duration = reading.session_duration
        plugged = reading.is_plugged

        # A reconnect can deliver a frame with a reset session counter; that is
        # not a new charge. Only the power gate starts a cycle now – otherwise a
        # short drop of the stream wiped the figures of the last charge.

        self._plugged = plugged
        self._session_prev = {"duration": duration, "plugged": plugged}
        self._persist_session()

    @callback
    def async_set_last_session(
        self,
        energy_kwh: float | None = None,
        energy_grid_kwh: float | None = None,
        energy_pv_kwh: float | None = None,
        duration_min: float | None = None,
        cost: float | None = None,
    ) -> None:
        """Overwrite the stored last session – for testing automations.

        The live counters are cleared, so the entities report these values until
        a real charge starts.
        """
        energy = max(float(energy_kwh or 0.0), 0.0)
        grid = max(float(energy_grid_kwh or 0.0), 0.0)
        pv = energy - grid if energy_pv_kwh is None else max(float(energy_pv_kwh), 0.0)

        session = {
            "energy_kwh": round(energy, 3),
            "energy_grid_kwh": round(grid, 3),
            "energy_pv_kwh": round(pv, 3),
            "duration_min": round(float(duration_min or 0.0), 1),
            "ended_at": _utcnow().isoformat(),
            "manual": True,
        }
        if cost is not None:
            session["cost"] = round(float(cost), 3)
        elif self.grid_price > 0 or self.pv_price > 0:
            session["cost"] = round(grid * self.grid_price + pv * self.pv_price, 3)

        self._last_session = session
        self._session_energy_wh = 0.0
        self._session_grid_wh = 0.0
        self._session_seconds = 0.0
        self._vehicle_wh = {}
        self._session_ended = True
        self._gate_energy_wh = 0.0
        self._gate_grid_wh = 0.0
        self._gate_seconds = 0.0
        self._flow_stopped_since = None
        self._charge_since = None
        self._unplugged_samples = 0
        self._energy_last_ts = None
        # A hand-set snapshot belongs to no real charge: no id, no history entry.
        self._cycle = None
        self._pending_record = None
        self._persist_session(force=True)  # the figures of a finished charge

        if self.data is not None:
            self.data.last_session = dict(session)
            self.data.tracked_session_energy_wh = 0.0
            self.data.tracked_session_grid_wh = 0.0
            self.data.tracked_session_seconds = 0.0
        self.async_update_listeners()

    # -- notification / event side ---------------------------------------

    #: Used when a test notification is sent before any real charge happened.
    SAMPLE_SESSION = {
        "energy_kwh": 12.4,
        "energy_grid_kwh": 5.1,
        "energy_pv_kwh": 7.3,
        "duration_min": 48.0,
        "cost": 1.78,
    }

    def test_payload(self, kind: str = "finish") -> dict:
        """Data for a test event – the stored session if there is one."""
        mode = self._mode() or "hybrid"
        if kind == "start":
            return {
                "mode": mode,
                "mode_label": notifications.mode_label(
                    getattr(self, "hass", None), mode
                )
                if getattr(self, "hass", None)
                else mode,
                "price_per_kwh": self.grid_price,
                "vehicle": self._vehicle(),
                "test": True,
            }

        session = dict(self._last_session or {})
        if not session.get("energy_kwh"):
            session = dict(self.SAMPLE_SESSION)

        cycle = getattr(self, "_cycle", None) or {}
        pv = float(session.get("energy_pv_kwh") or 0)
        return {
            "energy_kwh": session.get("energy_kwh", 0),
            "energy_grid_kwh": session.get("energy_grid_kwh", 0),
            "energy_pv_kwh": pv,
            "duration_min": session.get("duration_min", 0),
            "cost": session.get("cost"),
            "saved": round(pv * max(self.grid_price - self.pv_price, 0), 3),
            "mode": self._mode(),
            "mode_label": notifications.mode_label(
                getattr(self, "hass", None), self._mode()
            )
            if getattr(self, "hass", None)
            else self._mode(),
            "vehicle": session.get("vehicle") or self._vehicle(),
            "ended_at": session.get("ended_at"),
            "session_id": cycle.get("id"),
            "started_at": cycle.get("started_at"),
            "test": True,
        }

    async def async_send_test(self, kind: str = "finish", send: bool = True) -> None:
        """Fire a test event, and optionally push the built-in message as well."""
        payload = self.test_payload(kind)
        event = (
            notifications.EVENT_STARTED if kind == "start" else notifications.EVENT_FINISHED
        )
        self._fire(event, payload)

        if not (send and self.notify_service and getattr(self, "hass", None)):
            return
        if kind == "start":
            title, body = notifications.start_messages(
                self.hass, payload["mode"], payload["price_per_kwh"], payload["vehicle"]
            )
        else:
            session = {**payload, "vehicle_entity": self.notify_vehicle_entity}
            title, body = notifications.finish_messages(self.hass, session, payload["saved"])
        await notifications.async_send(
            self.hass, self.notify_service, title, body, self._notify_extra()
        )

    def _fire(self, event_type: str, data: dict) -> None:
        hass = getattr(self, "hass", None)
        if hass is None:
            return
        hass.bus.async_fire(event_type, data)

    def _notify_extra(self) -> dict:
        """Channel, importance, tag and icon – what Android needs to group and label."""
        return notifications.notification_data(
            channel=getattr(self, "notify_channel", None),
            importance=getattr(self, "notify_importance", None),
            tag=getattr(self, "notify_tag", None),
            icon=getattr(self, "notify_icon", None),
        )

    def _mode(self) -> str | None:
        data = getattr(self, "data", None)
        if data is None:
            return None
        return getattr(getattr(data, "charge_mode", None), "mode", None)

    def _vehicle(self) -> str:
        hass = getattr(self, "hass", None)
        if hass is None:
            return ""
        return notifications.vehicle_name(
            hass, getattr(self, "notify_vehicle_entity", None)
        )

    def _vote_vehicle(self, energy_wh: float) -> None:
        """Credit this sample's energy to the car the vehicle sensor names now."""
        if energy_wh <= 0:
            return
        name = self._vehicle()
        if not name:
            return
        votes = getattr(self, "_vehicle_wh", None)
        if votes is None:
            votes = self._vehicle_wh = {}
        votes[name] = votes.get(name, 0.0) + energy_wh

    def _session_vehicle(self) -> str | None:
        """The car of the finished cycle: the one that drew most of its energy.

        A vehicle sensor built from car data lags the wallbox. With two cars, one of
        them without any data, it names the other car for a few seconds at plug-in
        and at unplug. Reading it only at the end recorded a four-hour charge of one
        car under the name of the other. Without any vote (no sensor, or a restart
        right before the end) the current name is the best there is.
        """
        votes = getattr(self, "_vehicle_wh", None) or {}
        if votes:
            return max(votes.items(), key=lambda item: item[1])[0]
        return self._vehicle() or None

    @callback
    def _update_overload_counter(self, raw: bool | None, fresh: bool) -> None:
        """Count consecutive fresh samples of the device's overload flag.

        A reused value from a partial poll proves nothing, so it neither confirms
        nor clears – otherwise one real frame plus one stale poll would already
        count as two (the reason issue #4's sensor blinked).
        """
        if not fresh:
            return
        if raw is True:
            self._overload_samples = getattr(self, "_overload_samples", 0) + 1
        elif raw is False:
            self._overload_samples = 0
        # None: the device said nothing – leave the counter as it is

    @callback
    def _announce_start(self) -> None:
        """A confirmed charge begins – event, and a push if it is switched on."""
        try:
            self._announce_start_inner()
        except Exception:  # noqa: BLE001 - must not break the cycle bookkeeping
            _LOGGER.exception("Could not announce the start of the charge")

    def _announce_start_inner(self) -> None:
        mode = self._mode()
        data = {
            "mode": mode,
            "mode_label": notifications.mode_label(self.hass, mode),
            "price_per_kwh": self.grid_price,
            "vehicle": self._vehicle(),
        }
        self._fire(notifications.EVENT_STARTED, data)

        if (
            getattr(self, "notify_enabled", False)
            and getattr(self, "notify_on_start", False)
            and self.notify_service
            and getattr(self, "hass", None) is not None
        ):
            title, body = notifications.start_messages(
                self.hass, mode, self.grid_price, data["vehicle"]
            )
            hass = self.hass
            hass.async_create_task(
                notifications.async_send(
                    hass, self.notify_service, title, body, self._notify_extra()
                )
            )

    @callback
    def _announce_finish(self) -> None:
        """The cycle ended – event with the whole cycle, plus an optional push."""
        try:
            self._announce_finish_inner()
        except Exception:  # noqa: BLE001 - must not break the cycle bookkeeping
            _LOGGER.exception("Could not announce the end of the charge")

    def _announce_finish_inner(self) -> None:
        session = dict(self._last_session or {})
        if not session:
            return

        pv = float(session.get("energy_pv_kwh") or 0)
        saved = round(pv * max(self.grid_price - self.pv_price, 0), 3)
        data = {
            "energy_kwh": session.get("energy_kwh", 0),
            "energy_grid_kwh": session.get("energy_grid_kwh", 0),
            "energy_pv_kwh": pv,
            "duration_min": session.get("duration_min", 0),
            "cost": session.get("cost"),
            "saved": saved,
            "mode": self._mode(),
            "mode_label": notifications.mode_label(self.hass, self._mode()),
            # the car of *this* session, not whatever the sensor says now
            "vehicle": session.get("vehicle") or "",
            "ended_at": session.get("ended_at"),
        }
        # Reference to the history entry; added fields only, nothing above changes.
        cycle = getattr(self, "_cycle", None) or {}
        data["session_id"] = cycle.get("id")
        data["started_at"] = cycle.get("started_at")
        self._fire(notifications.EVENT_FINISHED, data)

        if (
            getattr(self, "notify_enabled", False)
            and getattr(self, "notify_on_finish", True)
            and self.notify_service
            and getattr(self, "hass", None) is not None
        ):
            payload = dict(session)
            payload.pop("vehicle_entity", None)
            title, body = notifications.finish_messages(self.hass, payload, saved)
            hass = self.hass
            hass.async_create_task(
                notifications.async_send(
                    hass, self.notify_service, title, body, self._notify_extra()
                )
            )

        self._lock_after_charge_if_wanted()

    # ------------------------------------------------------------------
    # Lock after a charge, unlock when the car leaves (both optional)
    # ------------------------------------------------------------------

    #: "No vehicle" has to last this long, uninterrupted, before a lock is lifted.
    #: The wallbox reports it for single frames while a car is plugged in; on the
    #: other hand cars are swapped in well under a minute, and the next one must not
    #: find the wallbox locked.
    UNLOCK_CONFIRM_SECONDS = 10.0
    #: An unlock the device did not take over is repeated after this long.
    UNLOCK_RETRY_SECONDS = 60.0
    #: The device has this long to report a lock that was written after a charge.
    OWN_LOCK_CONFIRM_SECONDS = 60.0

    unlock_mode: str | None = None
    #: The wallbox is locked because a charge ended. Only this lock is ever lifted:
    #: one set by the user, an automation or the automatic release is theirs.
    _own_lock = False
    #: Until then a different mode may still be the old one; None = lock confirmed.
    _own_lock_deadline: float | None = None
    _no_vehicle_since: float | None = None
    _unlocking = False
    _unlock_retry_at = 0.0
    #: Counts every mode change, so a write can tell that another one came after it.
    _mode_writes = 0

    @callback
    def _lock_after_charge_if_wanted(self) -> None:
        """Schedule one optional mode write only when a confirmed charge ends.

        Called exclusively from the finish announcement, independently of push
        notifications: never at charge start and never on subsequent idle polls.
        """
        if not getattr(self, "lock_after_charge", False):
            return
        mode = self._mode()
        if "lock" in (mode, getattr(self, "_pending_mode", None)) or mode == "locked":
            return  # somebody else locked it, or is doing so right now
        hass = getattr(self, "hass", None)
        if hass is None:
            return
        unplugged = getattr(self, "_unplugged_samples", 0) >= self.UNPLUG_CONFIRM_SAMPLES
        if self.unlock_mode and (
            self._car_left() or (unplugged and self._no_vehicle_since is not None)
        ):
            # The charge ended because the car was unplugged: locking now would only
            # be undone a moment later.
            if mode != self.unlock_mode:
                hass.async_create_task(self._unlock_after_unplug())
            return
        hass.async_create_task(self._lock_after_charge())

    async def _lock_after_charge(self) -> None:
        if getattr(self, "unloading", False):
            return
        write = self._mode_writes + 1
        try:
            locked = await self.async_set_charge_mode("lock")
        except Exception as exc:  # noqa: BLE001 - the charge already ended
            _LOGGER.warning("Could not lock the wallbox after the charge: %s", exc)
            return
        if locked and self._mode_writes == write:
            self._own_lock_deadline = time.monotonic() + self.OWN_LOCK_CONFIRM_SECONDS
            self._unlock_retry_at = 0.0  # the pause belonged to an earlier lock
            self._set_own_lock(True)

    @callback
    def _set_own_lock(self, own: bool) -> None:
        if self._own_lock != own:
            self._own_lock = own
            # Written right away: the car may leave while Home Assistant restarts.
            self._persist_session(force=True)

    @callback
    def _review_own_lock(self, mode: str | None) -> None:
        """Compare the claim with the mode the device reports."""
        if not self._own_lock or mode in (None, "", "unknown"):
            return
        if mode in ("lock", "locked"):
            self._own_lock_deadline = None
        elif self._own_lock_deadline is None or time.monotonic() >= self._own_lock_deadline:
            # Unlocked, by us or by somebody else: a later lock is not ours.
            self._set_own_lock(False)

    @callback
    def _track_unplug(self, reading: EVSEReading) -> None:
        if not reading.no_vehicle:
            # A car, an error or an unknown state: nothing that allows an unlock.
            self._no_vehicle_since = None
            return
        if self._no_vehicle_since is None:
            self._no_vehicle_since = time.monotonic()
        self._unlock_if_car_left()

    def _car_left(self) -> bool:
        since = self._no_vehicle_since
        return since is not None and time.monotonic() - since >= self.UNLOCK_CONFIRM_SECONDS

    @callback
    def _unlock_if_car_left(self) -> None:
        """Lift the lock that was set after a charge, once the car is gone."""
        if not self._own_lock or not self.unlock_mode or not self._car_left():
            return
        if self._unlocking or time.monotonic() < self._unlock_retry_at:
            return
        if self._mode() not in ("lock", "locked") or self._pending_mode not in (None, "lock"):
            return  # not reported yet, or somebody is choosing a mode right now
        self._unlocking = True
        self.hass.async_create_task(self._unlock_after_unplug())

    async def _unlock_after_unplug(self) -> None:
        try:
            if getattr(self, "unloading", False):
                return
            _LOGGER.debug("The car was unplugged, switching to mode %s", self.unlock_mode)
            await self.async_set_charge_mode(self.unlock_mode)
        except Exception as exc:  # noqa: BLE001 - tried again below
            _LOGGER.warning("Could not unlock the wallbox after the car left: %s", exc)
        finally:
            # The claim stays until a poll reports the new mode. Until then a failed
            # or ignored write is repeated, but not with every frame.
            self._unlock_retry_at = time.monotonic() + self.UNLOCK_RETRY_SECONDS
            self._unlocking = False

    def _finish_cycle(self, previous: Optional[dict]) -> None:
        if self._session_energy_wh <= 0:
            self._session_ended = True
            self._persist_session(force=True)
            return
        vehicle = self._session_vehicle()

        self._last_session = {
            # Which car it was – the card and a delayed message both read this.
            "vehicle": vehicle or None,
            "energy_kwh": round(self._session_energy_wh / 1000, 3),
            "energy_grid_kwh": round(self._session_grid_wh / 1000, 3),
            "energy_pv_kwh": round(
                max(self._session_energy_wh - self._session_grid_wh, 0) / 1000, 3
            ),
            "duration_min": round(self._session_seconds / 60, 1),
            "ended_at": _utcnow().isoformat(),
        }
        if self.grid_price > 0 or self.pv_price > 0:
            self._last_session["cost"] = round(
                self._last_session["energy_grid_kwh"] * self.grid_price
                + self._last_session["energy_pv_kwh"] * self.pv_price,
                3,
            )
        if self.grid_price > 0:
            self._last_session["saved"] = round(
                self._last_session["energy_pv_kwh"]
                * max(self.grid_price - self.pv_price, 0),
                3,
            )

        # The figures of a finished charge must survive a restart even when no
        # further wallbox frame arrives to trigger a save.
        self._session_ended = True
        self._persist_session(force=True)

    def _reset_cycle(self) -> None:
        self._session_energy_wh = 0.0
        self._session_grid_wh = 0.0
        self._session_seconds = 0.0
        self._vehicle_wh = {}
        self._energy_last_ts = None
        self._session_ended = False
        self._gate_energy_wh = 0.0
        self._gate_grid_wh = 0.0
        self._gate_seconds = 0.0
        self._flow_stopped_since = None

    @callback
    def _accumulate_session_energy(self, state: EMobilityState) -> None:
        """Integrate the reported charging power over time."""
        now = time.monotonic()
        power_kw = state.ev_charging_power.total / 1_000_000
        running = not getattr(self, "_session_ended", True)
        if running:
            self._track_cycle_clock(
                self._energy_last_ts, now, power_kw > self.NOISE_FLOOR_KW
            )

        if power_kw > self.NOISE_FLOOR_KW:
            self._flow_stopped_since = None
        elif getattr(self, "_flow_stopped_since", None) is None:
            self._flow_stopped_since = now

        # End the cycle only when the car is gone *and* nothing flows – for a few
        # samples in a row. A single misreported status frame must not close a
        # session, and one status flap during a pause must not either.
        idle_since = getattr(self, "_flow_stopped_since", None)
        idle_long_enough = (
            idle_since is not None and now - idle_since >= self.IDLE_END_SECONDS
        )
        if idle_long_enough and running and self._session_energy_wh > 0:
            # The charge is over even though the car may still be plugged in.
            self._finish_cycle(self._session_prev)
            self._last_session["still_plugged"] = bool(getattr(self, "_plugged", False))
            self._record_history(END_IDLE, self._last_session["still_plugged"])
            self._announce_finish()
            self._session_ended = True
            self._unplugged_samples = 0
            running = False
            self._flow_stopped_since = None

        if running and not getattr(self, "_plugged", True) and power_kw <= self.NOISE_FLOOR_KW:
            self._unplugged_samples = getattr(self, "_unplugged_samples", 0) + 1
            if self._unplugged_samples >= self.UNPLUG_CONFIRM_SAMPLES and self._session_energy_wh > 0:
                self._finish_cycle(self._session_prev)
                self._record_history(END_UNPLUGGED, False)
                self._announce_finish()
                self._session_ended = True
                self._unplugged_samples = 0
                running = False
        else:
            self._unplugged_samples = 0

        # Track when the power crossed the gate, so a heartbeat of 0,11 kW cannot
        # pass for a charge.
        started = getattr(self, "_charge_since", None)
        if power_kw >= self.MIN_CYCLE_POWER_KW:
            if started is None:
                self._charge_since = started = now
        elif not running:
            self._charge_since = started = None
            # The candidate ended (power fell away): its buffer is worthless.
            self._gate_energy_wh = 0.0
            self._gate_grid_wh = 0.0
            self._gate_seconds = 0.0

        if not running:
            # Everything below the gate is only a candidate: integrate it into a
            # buffer, so a charge that is confirmed after the confirmation window
            # does not lose its first samples.
            previous = self._energy_last_ts
            self._energy_last_ts = now
            if power_kw > self.NOISE_FLOOR_KW and previous is not None:
                elapsed = now - previous
                if 0 < elapsed < 300:
                    hours = elapsed / 3600
                    energy_wh = power_kw * hours * 1000
                    self._gate_energy_wh += energy_wh
                    self._gate_seconds += elapsed
                    share_kw = self._grid_share_kw(power_kw)
                    self._gate_grid_wh += energy_wh if share_kw is None else share_kw * hours * 1000

            if started is None or now - started < self.MIN_CYCLE_SECONDS:
                # Too short or too weak: keep the figures of the last session.
                return

            buffered = self._gate_energy_wh
            buffered_grid = self._gate_grid_wh
            buffered_seconds = self._gate_seconds

            self._reset_cycle()  # a real charge begins – start counting
            self._start_cycle_record(now - started)
            self._announce_start()
            self._session_energy_wh = buffered
            self._session_seconds = buffered_seconds
            self._session_grid_wh = min(buffered, buffered_grid)
            self._track_cycle_clock(None, now, power_kw > self.NOISE_FLOOR_KW)
            self._persist_session(force=True)

        previous = self._energy_last_ts
        self._energy_last_ts = now

        if previous is None or power_kw <= self.NOISE_FLOOR_KW:
            return
        elapsed = now - previous
        if not 0 < elapsed < 300:  # a poll gap this long is a restart, not a sample
            return

        hours = elapsed / 3600
        self._session_seconds += elapsed
        energy_wh = power_kw * hours * 1000
        self._session_energy_wh += energy_wh
        self._vote_vehicle(energy_wh)

        # How much of the draw came from the grid. Unknown sources count as grid –
        # calling them solar would invent savings.
        share_kw = self._grid_share_kw(power_kw)
        if share_kw is None:
            self._session_grid_wh += energy_wh
        else:
            self._session_grid_wh += share_kw * hours * 1000
        self._persist_session()

    def _fetch_all(self) -> tuple[DeviceStatus, EMobilityState, ChargeModeConfig, bool]:
        # Keep the stream tokens in sync with the (renewed) HTTP session token.
        token = self.client.token
        if token:
            if self.smart_meter_ws is not None:
                self.smart_meter_ws.update_token(token)
            if self.evse_ws is not None:
                self.evse_ws.update_token(token)

        previous = self.data
        device_status: Optional[DeviceStatus] = None
        emobility_state: Optional[EMobilityState] = None
        charge_mode: Optional[ChargeModeConfig] = None
        errors: list[str] = []

        try:
            device_status = self.client.get_device_status()
        except Exception as exc:  # noqa: BLE001
            errors.append(f"device status: {exc}")

        emobility_state_fresh = False
        try:
            emobility_state = self.client.get_emobility_state()
            emobility_state_fresh = True
        except Exception as exc:  # noqa: BLE001
            errors.append(f"e-mobility state: {exc}")

        try:
            charge_mode = self.client.get_charge_mode()
        except Exception as exc:  # noqa: BLE001
            errors.append(f"charge mode: {exc}")

        if device_status is None and emobility_state is None and charge_mode is None:
            raise ConnectionError("; ".join(errors) or "all endpoints failed")

        # Partial failures fall back to the previous values – the device is a
        # small embedded web server and regularly drops a single request.
        if errors:
            _LOGGER.debug("Partial poll failure: %s", "; ".join(errors))

        if device_status is None:
            device_status = previous.device_status if previous else DeviceStatus("unknown", 0, 0, 1, 1, 1, 1, 1, 1)
        if emobility_state is None:
            emobility_state = previous.emobility_state if previous else EMobilityState(PhaseValues(0, 0, 0, 0), PhaseValues(0, 0, 0, 0), False)
        if charge_mode is None:
            charge_mode = previous.charge_mode if previous else ChargeModeConfig("unknown", 0, 0, 0, 0)

        # A reused e-mobility state is not a new measurement: callers must not treat
        # it as one (the overload debounce would confirm a single real frame twice).
        fresh = bool(emobility_state_fresh)
        return device_status, emobility_state, charge_mode, fresh

    # ------------------------------------------------------------------
    # Writes
    # ------------------------------------------------------------------

    #: The device accepts one connection at a time and sometimes not at all for a
    #: few seconds. Writes are retried and the UI shows the target value right
    #: away instead of waiting for the next poll.
    WRITE_ATTEMPTS = 3
    WRITE_RETRY_DELAY = 2.0
    #: How many samples in a row must say "car gone and nothing flows" before the
    #: cycle ends. At the default poll interval that is about a minute.
    UNPLUG_CONFIRM_SAMPLES = 3
    #: The device's `OverloadProtectionActive` flips on single frames. Two *fresh*
    #: samples in a row (about 40 s at the default poll interval) are needed before
    #: the entity turns on – a blinking state in the UI is worse than a 40 s delay.
    OVERLOAD_CONFIRM_SAMPLES = 2
    #: A charge is finished when nothing flows for this long – also while the car
    #: stays plugged in. Without it a full battery (wallbox reports
    #: 'paused') never produced an end event or a notification.
    IDLE_END_SECONDS = 300.0
    #: How long the optimistic value survives when the device never confirms it.
    PENDING_TIMEOUT = 20.0

    @property
    def pending_charge_mode(self) -> str | None:
        return self._pending_mode

    @property
    def pending_quota(self) -> int | None:
        """Compatibility view: the newest pending quota."""
        if not self._pending_quota:
            return None
        return max(self._pending_quota.values(), key=lambda v: v[1])[0]

    def pending_quota_for(self, key: str) -> int | None:
        entry = self._pending_quota.get(key)
        return entry[0] if entry else None

    async def _write_with_retry(self, func, *args) -> bool:
        """Run a blocking write in the executor, retrying a stalled device."""
        for attempt in range(self.WRITE_ATTEMPTS):
            try:
                await self.hass.async_add_executor_job(func, *args)
                return True
            except Exception as exc:  # noqa: BLE001
                last = exc
                if attempt + 1 < self.WRITE_ATTEMPTS:
                    _LOGGER.debug(
                        "Write to the eMS Home failed (%s), attempt %d/%d",
                        exc, attempt + 1, self.WRITE_ATTEMPTS,
                    )
                    await asyncio.sleep(self.WRITE_RETRY_DELAY)
        _LOGGER.warning(
            "The eMS Home did not accept the change after %d attempts: %s",
            self.WRITE_ATTEMPTS, last,
        )
        return False

    async def _clear_pending_later(self, delay: float) -> None:
        """Forget the optimistic values even if the device never confirms them."""
        await asyncio.sleep(delay)
        now = time.monotonic()
        stale = [k for k, (_, deadline) in self._pending_quota.items() if deadline <= now]
        if stale:
            for key in stale:
                self._pending_quota.pop(key, None)
        if self._pending_mode is not None and now >= self._pending_mode_deadline:
            self._pending_mode = None
        if stale or self._pending_mode is None:
            self.async_update_listeners()

    async def async_set_charge_mode(self, mode: str) -> bool:
        """Select the charge mode, keeping the configured PV quota.

        Returns whether the device accepted the write.
        """
        self._mode_writes += 1
        if mode == "lock":
            # A deliberate lock replaces the one set after a charge and stays.
            self._set_own_lock(False)
        data = self.data
        pv_quota = data.effective_pv_quota if data else 0

        # Show the choice immediately – the device can take seconds to answer.
        self._pending_mode = mode
        self._pending_mode_deadline = time.monotonic() + self.PENDING_TIMEOUT
        self.async_update_listeners()

        accepted = await self._write_with_retry(self._set_mode, mode, pv_quota)
        if accepted:
            # Keep showing it until a poll reports it (or the timeout ends it).
            self.hass.async_create_task(self._clear_pending_later(self.PENDING_TIMEOUT))
        else:
            self._pending_mode = None
            self.async_update_listeners()
        await self.async_request_refresh()
        return accepted

    async def async_set_pv_quota(self, quota: int) -> None:
        """Write the minimum PV surplus quota while keeping the current mode."""
        data = self.data
        mode = data.charge_mode.mode if data else ChargeMode.HYBRID

        self._pending_quota[PV_QUOTA_KEY] = (
            quota,
            time.monotonic() + self.PENDING_TIMEOUT,
        )
        self.async_update_listeners()
        if await self._write_with_retry(self._set_quota, mode, quota):
            self.hass.async_create_task(self._clear_pending_later(self.PENDING_TIMEOUT))
        else:
            self._pending_quota.pop(PV_QUOTA_KEY, None)
            self._pending_quota.pop(MIN_CHARGING_QUOTA_KEY, None)
            self.async_update_listeners()
        await self.async_request_refresh()

    async def async_set_min_charging_quota(self, quota: int) -> None:
        """Write the minimum charging power quota (used by grid/hybrid)."""
        data = self.data
        mode = data.charge_mode.mode if data else ChargeMode.HYBRID
        pv_quota = data.effective_pv_quota if data else 0

        self._pending_quota[MIN_CHARGING_QUOTA_KEY] = (
            quota,
            time.monotonic() + self.PENDING_TIMEOUT,
        )
        self.async_update_listeners()
        if await self._write_with_retry(
            self.client.set_charge_mode, mode, quota, pv_quota
        ):
            self.hass.async_create_task(self._clear_pending_later(self.PENDING_TIMEOUT))
        else:
            self._pending_quota.pop(PV_QUOTA_KEY, None)
            self._pending_quota.pop(MIN_CHARGING_QUOTA_KEY, None)
            self.async_update_listeners()
        await self.async_request_refresh()

    def _set_mode(self, mode: str, pv_quota: int) -> None:
        # Always send the known PV quota: omitting it made the firmware fall
        # back to 0, so switching PV -> Grid silently wiped the configured quota.
        self.client.set_charge_mode(mode, min_pv_power_quota=pv_quota)

    def _set_quota(self, mode: str, quota: int) -> None:
        self.client.set_charge_mode(mode, min_pv_power_quota=quota)

    # ------------------------------------------------------------------
    # Helper for entities
    # ------------------------------------------------------------------

    @property
    def smart_meter_connected(self) -> bool:
        return bool(self.smart_meter_ws and self.smart_meter_ws.stats.connected)

    @property
    def evse_connected(self) -> bool:
        return bool(self.evse_ws and self.evse_ws.stats.connected)

    @property
    def last_frame_age(self) -> Optional[float]:
        return self.smart_meter_ws.stats.seconds_since_frame if self.smart_meter_ws else None

    def diagnostics_snapshot(self) -> dict:
        """Everything that helps to debug a device in the field."""
        return {
            "host": self.client.host,
            "port": self.client.port,
            "https": self.client.uses_https,
            "poll_interval": self.update_interval.total_seconds() if self.update_interval else None,
            "polls": self._poll_count,
            "streams": self.stream_stats,
            "wallboxes": self.wallbox_diagnostics,
            "wallbox_selection": getattr(self, "_wallbox_mode", None),
            "locked_after_charge": self._own_lock,
            "live_update_interval": self.LIVE_UPDATE_INTERVAL,
            "last_update": time.time(),
        }
