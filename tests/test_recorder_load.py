"""Recorder load and wallbox selection (1.4.2-beta.2).

A user's database reached 1.85 GB in ten days. Measured causes: the two live stream
binary sensors wrote their frame counters as attributes (~2 rows per second each), the
session-energy sensor wrote the device session time every 6 s while a car was plugged
in, every wallbox frame updated every entity unthrottled, and two wallboxes on the
wildcard stream made serial and status alternate every few seconds.
"""
from __future__ import annotations

import asyncio
import json
import logging
from pathlib import Path
from types import SimpleNamespace

import pytest

pytest.importorskip("homeassistant")

from custom_components.ems_home import coordinator as coord_mod  # noqa: E402
from custom_components.ems_home.binary_sensor import (  # noqa: E402
    BINARY_SENSOR_DESCRIPTIONS,
    EMSBinarySensor,
)
from custom_components.ems_home.config_flow import (  # noqa: E402
    EMSHomeOptionsFlow,
    options_schema,
    wallbox_choices,
)
from custom_components.ems_home.const import (  # noqa: E402
    DATA_COORDINATOR,
    DEFAULT_LIVE_UPDATE_INTERVAL,
    DOMAIN,
)
from custom_components.ems_home.coordinator import (  # noqa: E402
    EMSHomeCoordinator,
    EMSHomeData,
)
from custom_components.ems_home.ws_client import StreamStats  # noqa: E402
from custom_components.ems_home.ws_proto import EVSEReading, SmartMeterReading  # noqa: E402

COMPONENT = Path(__file__).resolve().parents[1] / "custom_components" / "ems_home"
COUNTERS = ("frames_received", "bytes_received", "seconds_since_last_frame", "seconds_connected")


class Clock:
    def __init__(self) -> None:
        self.t = 10_000.0

    def monotonic(self) -> float:
        return self.t

    def advance(self, seconds: float) -> None:
        self.t += seconds


@pytest.fixture()
def clock(monkeypatch):
    fake = Clock()
    monkeypatch.setattr(coord_mod.time, "monotonic", fake.monotonic)
    return fake


class Timers:
    """Stand-in for async_call_later: records calls, fires on demand."""

    def __init__(self) -> None:
        self.scheduled: list[dict] = []

    def __call__(self, hass, delay, callback):
        timer = {"delay": delay, "callback": callback, "cancelled": False}
        self.scheduled.append(timer)

        def cancel() -> None:
            timer["cancelled"] = True

        return cancel

    @property
    def pending(self) -> list[dict]:
        return [t for t in self.scheduled if not t["cancelled"] and not t.get("fired")]

    def fire(self) -> None:
        for timer in self.pending:
            timer["fired"] = True
            timer["callback"](None)


@pytest.fixture()
def timers(monkeypatch):
    fake = Timers()
    monkeypatch.setattr(coord_mod, "async_call_later", fake)
    return fake


def coordinator(clock: Clock | None = None, *, timers: Timers | None = None) -> EMSHomeCoordinator:
    c = object.__new__(EMSHomeCoordinator)
    # Without a scheduler there is no trailing update; the throttle tests bring one.
    c.hass = object() if timers is not None else None
    c.data = None
    c._store = None
    c._session_energy_wh = 0.0
    c._session_grid_wh = 0.0
    c._session_seconds = 0.0
    c._session_prev = None
    c._session_ended = True
    c._last_session = {}
    c.updates = []
    c.tracked = []
    c.persisted = []
    c.async_update_listeners = lambda: c.updates.append(clock.t if clock else None)
    c._track_session_cycle = lambda reading: c.tracked.append(reading.uuid)
    c._persist_session = lambda force=False: c.persisted.append(force)
    return c


def meter(power_w: float = 1000.0) -> SmartMeterReading:
    reading = SmartMeterReading()
    reading.power_total = power_w
    return reading


def evse(uuid: str, serial: str = "", status: int = 1) -> EVSEReading:
    return EVSEReading(uuid=uuid, evse_serial=serial, evse_status=status)


# ---------------------------------------------------------------------------
# 1. Live stream binary sensors
# ---------------------------------------------------------------------------


def _stream_sensor(key: str, debug: bool):
    stats = StreamStats("Meter", connected=True, connected_since=0.0)
    stream = SimpleNamespace(stats=stats)
    coord = SimpleNamespace(
        smart_meter_ws=stream, evse_ws=stream, debug_logging=debug, data=None
    )
    description = next(d for d in BINARY_SENSOR_DESCRIPTIONS if d.key == key)
    return EMSBinarySensor(coord, SimpleNamespace(entry_id="t"), description), stats


@pytest.mark.parametrize("key", ["smart_meter_connected", "wallbox_connected"])
def test_live_stream_attributes_do_not_change_with_every_frame(clock, key):
    entity, stats = _stream_sensor(key, debug=False)
    stats.note_frame(120)
    first = entity.extra_state_attributes
    for _ in range(50):
        clock.advance(0.2)
        stats.note_frame(120)
    assert entity.extra_state_attributes == first
    assert not set(COUNTERS) & set(first)
    assert set(first) == {"connected", "reconnects", "undecodable_frames", "last_error", "last_error_at"}


def test_live_stream_attributes_change_when_something_happens(clock):
    entity, stats = _stream_sensor("smart_meter_connected", debug=False)
    before = entity.extra_state_attributes
    stats.reconnects += 1
    stats.note_error("timeout")
    after = entity.extra_state_attributes
    assert after["reconnects"] == before["reconnects"] + 1
    assert after["last_error"] == "timeout"


@pytest.mark.parametrize("key", ["smart_meter_connected", "wallbox_connected"])
def test_debug_logging_brings_the_counters_back(clock, key):
    entity, stats = _stream_sensor(key, debug=True)
    stats.note_frame(120)
    attributes = entity.extra_state_attributes
    assert set(COUNTERS) <= set(attributes)
    assert attributes["frames_received"] == 1


# ---------------------------------------------------------------------------
# 2. Session energy sensor
# ---------------------------------------------------------------------------


def _session_energy_attributes(debug: bool) -> dict:
    from custom_components.ems_home.sensor import SENSOR_DESCRIPTIONS, EMSHomeSensor

    data = EMSHomeData(
        device_status=None,
        emobility_state=None,
        charge_mode=None,
        evse=EVSEReading(uuid="a", session_duration=600),
        grid_price=0.35,
        last_session={"energy_kwh": 5.0, "vehicle": "Seat"},
    )
    coord = SimpleNamespace(
        client=SimpleNamespace(uses_https=False, host="127.0.0.1", port=80),
        data=data,
        debug_logging=debug,
        NOISE_FLOOR_KW=0.35,
        MIN_CYCLE_POWER_KW=1.0,
    )
    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == "evse_session_energy")
    return EMSHomeSensor(coord, SimpleNamespace(entry_id="t"), description).extra_state_attributes


def test_device_session_minutes_only_with_debug_logging():
    normal = _session_energy_attributes(debug=False)
    debug = _session_energy_attributes(debug=True)
    assert "device_session_minutes" not in normal
    assert debug["device_session_minutes"] == 10.0
    # Everything the card reads is still there, unchanged.
    assert {k: v for k, v in debug.items() if k != "device_session_minutes"} == normal
    for key in ("noise_floor_kw", "price_per_kwh", "cost", "saved", "vehicle", "last_vehicle", "last_energy_kwh"):
        assert key in normal


# ---------------------------------------------------------------------------
# 3. Automatic release status sensor
# ---------------------------------------------------------------------------


def test_live_readings_of_the_automatic_are_not_recorded():
    from custom_components.ems_home.auto_charge_entities import AutoChargeStateSensor

    assert {
        "surplus_w", "soc", "surplus_deficit_w", "hold_remaining_s", "next_transition_at"
    } <= AutoChargeStateSensor._unrecorded_attributes
    # The rest (armed, reason_code, settings, …) stays in the history.
    assert "reason_code" not in AutoChargeStateSensor._unrecorded_attributes


# ---------------------------------------------------------------------------
# 4. Throttle
# ---------------------------------------------------------------------------


def test_the_default_interval_comes_from_the_constant():
    assert EMSHomeCoordinator.LIVE_UPDATE_INTERVAL == float(DEFAULT_LIVE_UPDATE_INTERVAL) == 5.0


@pytest.mark.parametrize(("value", "expected"), [(None, 5.0), (0.2, 1.0), (1, 1.0), (12, 12.0), (600, 60.0)])
def test_the_interval_option_is_clamped(monkeypatch, value, expected):
    from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

    monkeypatch.setattr(DataUpdateCoordinator, "__init__", lambda self, *a, **k: None)
    c = EMSHomeCoordinator(None, SimpleNamespace(), live_update_interval=value)
    assert c.LIVE_UPDATE_INTERVAL == expected


def test_meter_frames_update_at_most_once_per_interval(clock, timers):
    c = coordinator(clock, timers=timers)
    c._on_smart_meter_reading(meter(1000))
    assert c.updates == [clock.t]  # the first frame goes out at once

    for watts in range(1001, 1021):  # 20 frames, 4 s
        clock.advance(0.2)
        c._on_smart_meter_reading(meter(watts))
    assert len(c.updates) == 1
    assert len(timers.pending) == 1  # exactly one trailing update
    assert timers.pending[0]["delay"] == pytest.approx(4.8)
    # Every frame is stored, even when the entities are not told yet.
    assert c._latest_smart_meter.power_total == 1020

    clock.advance(0.8)
    timers.fire()
    assert len(c.updates) == 2 and not timers.pending


def test_the_last_value_is_not_stuck_when_frames_stop(clock, timers):
    c = coordinator(clock, timers=timers)
    c._on_smart_meter_reading(meter(1000))
    clock.advance(1)
    c._on_smart_meter_reading(meter(2000))  # the last frame for a while
    assert len(c.updates) == 1
    timers.fire()
    assert len(c.updates) == 2


def test_a_frame_after_the_window_goes_out_at_once_and_cancels_the_timer(clock, timers):
    c = coordinator(clock, timers=timers)
    c._on_smart_meter_reading(meter(1000))
    clock.advance(1)
    c._on_smart_meter_reading(meter(1100))
    timer = timers.pending[0]
    clock.advance(4)
    c._on_smart_meter_reading(meter(1200))
    assert len(c.updates) == 2
    assert timer["cancelled"]


def test_status_changes_of_the_wallbox_are_urgent(clock, timers):
    c = coordinator(clock, timers=timers)
    c._on_evse_reading(evse("a", "1", status=1))
    assert len(c.updates) == 1  # first reading: at once
    clock.advance(1)
    c._on_evse_reading(evse("a", "1", status=1))  # session timer tick only
    assert len(c.updates) == 1 and len(timers.pending) == 1
    trailing = timers.pending[0]
    clock.advance(1)
    c._on_evse_reading(evse("a", "1", status=2))  # car plugged in
    assert len(c.updates) == 2
    assert trailing["cancelled"]


def test_stopping_the_streams_cancels_the_trailing_update(clock, timers):
    c = coordinator(clock, timers=timers)
    c.smart_meter_ws = None
    c.evse_ws = None
    c._on_smart_meter_reading(meter(1000))
    clock.advance(1)
    c._on_smart_meter_reading(meter(1100))
    timer = timers.pending[0]
    asyncio.run(c.async_stop_websockets())
    assert timer["cancelled"]
    # A frame that still arrives schedules nothing, a late callback does nothing.
    c._on_smart_meter_reading(meter(1200))
    assert not timers.pending
    c._async_live_update_due()
    assert len(c.updates) == 1


def test_no_ui_min_interval_left():
    source = (COMPONENT / "coordinator.py").read_text()
    assert "UI_MIN_INTERVAL" not in source


# ---------------------------------------------------------------------------
# 5. Wallbox selection
# ---------------------------------------------------------------------------


def test_a_single_wallbox_without_serial_is_followed_and_nothing_is_stored(clock):
    c = coordinator(clock)
    for _ in range(5):
        c._on_evse_reading(evse("a"))
        clock.advance(1)
    assert c.tracked == ["a"] * 5
    assert getattr(c, "_wallbox_pick", None) is None
    assert c.persisted == []
    assert c._wallbox_mode == "single"


def test_the_serial_sticks_when_the_firmware_sends_an_empty_one(clock):
    c = coordinator(clock)
    c._on_evse_reading(evse("a", "10398766"))
    c._on_evse_reading(evse("a", ""))
    assert c._latest_evse.evse_serial == "10398766"


def test_two_wallboxes_serial_first_never_alternate(clock):
    c = coordinator(clock)
    for _ in range(10):
        c._on_evse_reading(evse("a", "10398766", status=1))
        c._on_evse_reading(evse("b", "", status=12))
        clock.advance(1)
    assert set(c.tracked) == {"a"}
    assert c._latest_evse.uuid == "a" and c._latest_evse.evse_serial == "10398766"
    assert c._wallbox_pick == "a"
    assert c.persisted == [True]  # remembered once


def test_two_wallboxes_unnamed_first_switch_at_most_once(clock):
    c = coordinator(clock)
    for _ in range(10):
        c._on_evse_reading(evse("b", "", status=12))
        c._on_evse_reading(evse("a", "10398766", status=1))
        clock.advance(1)
    # b was the only box for one frame, then a with its serial took over for good.
    assert c.tracked[0] == "b"
    assert set(c.tracked[1:]) == {"a"}
    assert c._wallbox_pick == "a"


def test_two_wallboxes_without_any_serial_keep_the_first_one(clock):
    c = coordinator(clock)
    for _ in range(5):
        c._on_evse_reading(evse("b"))
        c._on_evse_reading(evse("a"))
    assert set(c.tracked) == {"b"}
    assert c._wallbox_pick == "b"


def test_the_second_wallbox_is_announced_once(clock, caplog):
    c = coordinator(clock)
    with caplog.at_level(logging.WARNING, logger=coord_mod.__name__):
        for _ in range(10):
            c._on_evse_reading(evse("a", "10398766"))
            c._on_evse_reading(evse("b"))
    messages = [r.getMessage() for r in caplog.records if "Several wallboxes" in r.getMessage()]
    assert len(messages) == 1
    assert "a (serial 10398766)" in messages[0] and "b (no serial)" in messages[0]
    assert "follow a" in messages[0]


class FakeStore:
    def __init__(self, payload) -> None:
        self.payload = payload

    async def async_load(self):
        return self.payload


def _restored(clock, payload) -> EMSHomeCoordinator:
    c = coordinator(clock)
    c._store = FakeStore({"energy_wh": 0, "grid_wh": 0, "seconds": 0, "ended": True, **payload})
    c._history = None
    c._reconcile_history = lambda: None
    asyncio.run(c.async_load_session())
    return c


def test_the_remembered_wallbox_wins_from_the_first_frame(clock):
    c = _restored(clock, {"wallbox_uuid": "b"})
    assert c._wallbox_pick == "b"
    c._on_evse_reading(evse("a", "10398766"))
    c._on_evse_reading(evse("b"))
    c._on_evse_reading(evse("a", "10398766"))
    assert c.tracked == ["b"]
    assert c._wallbox_mode == "persisted"


@pytest.mark.parametrize("broken", [42, "", None, ["b"], {"uuid": "b"}])
def test_a_broken_remembered_wallbox_is_ignored(clock, broken):
    c = _restored(clock, {"wallbox_uuid": broken})
    assert c._wallbox_pick is None


def test_the_store_payload_carries_the_choice():
    c = object.__new__(EMSHomeCoordinator)
    saved = {}

    class Store:
        def async_delay_save(self, factory, delay):
            saved.update(factory())

    c._store = Store()
    c._session_energy_wh = c._session_grid_wh = c._session_seconds = 0.0
    c._session_prev = None
    c._session_ended = True
    c._last_session = {}
    c._wallbox_pick = "b"
    c._persist_session(force=True)
    assert saved["wallbox_uuid"] == "b"


def test_the_configured_wallbox_overrides_the_remembered_one(clock):
    c = _restored(clock, {"wallbox_uuid": "a"})
    c.wallbox_option = "b"
    c._on_evse_reading(evse("a", "10398766"))
    c._on_evse_reading(evse("b"))
    assert c.tracked == ["b"]
    assert c._wallbox_mode == "configured"


def test_a_configured_wallbox_that_never_sends_falls_back_and_returns(clock, caplog):
    c = coordinator(clock)
    c.wallbox_option = "gone"
    with caplog.at_level(logging.WARNING, logger=coord_mod.__name__):
        for _ in range(299):
            c._on_evse_reading(evse("a", "10398766"))
            clock.advance(1)
        assert c.tracked == []  # waiting for the configured box
        for _ in range(10):
            c._on_evse_reading(evse("a", "10398766"))
            clock.advance(1)
    assert set(c.tracked) == {"a"}
    assert c._wallbox_mode == "fallback"
    gone = [r for r in caplog.records if "has not published" in r.getMessage()]
    assert len(gone) == 1
    # The option wins again as soon as its box publishes.
    c._on_evse_reading(evse("gone", "1"))
    assert c.tracked[-1] == "gone"
    c._on_evse_reading(evse("a", "10398766"))
    assert c.tracked[-1] == "gone"


def test_a_remembered_wallbox_that_never_sends_is_replaced(clock, caplog):
    c = _restored(clock, {"wallbox_uuid": "old"})
    with caplog.at_level(logging.WARNING, logger=coord_mod.__name__):
        for _ in range(301):
            c._on_evse_reading(evse("b"))
            c._on_evse_reading(evse("a", "10398766"))
            clock.advance(1)
    assert c._wallbox_pick == "a"
    assert c.tracked and set(c.tracked) == {"a"}
    assert True in c.persisted
    assert len([r for r in caplog.records if "has not published" in r.getMessage()]) == 1
    # The old box turning up again changes nothing in this run.
    c._on_evse_reading(evse("old", "9"))
    assert c.tracked[-1] == "a" and c._wallbox_pick == "a"


def test_no_fallback_once_the_selected_box_was_seen(clock):
    c = _restored(clock, {"wallbox_uuid": "a"})
    c._on_evse_reading(evse("a", "10398766"))
    for _ in range(1000):
        clock.advance(1)
        c._on_evse_reading(evse("b"))
    assert c.tracked == ["a"] and c._wallbox_pick == "a"


def test_a_replaced_single_wallbox_is_picked_up_at_once(clock):
    """Nothing is remembered for one box, so a new uuid works immediately."""
    c = coordinator(clock)
    c._on_evse_reading(evse("old", "1"))
    restarted = coordinator(clock)
    restarted._on_evse_reading(evse("new", "2"))
    assert restarted.tracked == ["new"]


def test_a_frame_without_wallbox_id_does_not_make_a_second_box(clock):
    """Review F1: one uuid-less frame latched a single-box install into "several"."""
    c = coordinator(clock)
    for _ in range(5):
        c._on_evse_reading(evse("abc", "1"))
    c._on_evse_reading(evse("", "", status=99))
    c._on_evse_reading(evse("abc", "1"))
    assert list(c._wallboxes) == ["abc"]
    assert c._wallbox_mode == "single"
    assert c.persisted == []
    assert c.tracked == ["abc"] * 6
    assert c._latest_evse.evse_status == 1
    hass = SimpleNamespace(data={DOMAIN: {"e1": {DATA_COORDINATOR: c}}})
    assert wallbox_choices(_entry(), hass) is None


def test_firmware_without_wallbox_ids_still_works(clock):
    c = coordinator(clock)
    c._on_evse_reading(evse("", "1", status=1))
    c._on_evse_reading(evse("", "1", status=2))
    assert c.tracked == ["", ""]
    assert c._latest_evse.evse_status == 2
    assert not getattr(c, "_wallboxes", {})


def test_a_followed_box_that_falls_silent_goes_unavailable(clock):
    """Review F4: the other box keeps the stream alive; its age alone would keep a
    dead wallbox's last values on screen. Not swapped for another box mid-run."""
    c = coordinator(clock)
    c.EVSE_MAX_AGE = 900.0
    c._on_evse_reading(evse("a", "10398766"))
    c._on_evse_reading(evse("b"))
    assert c.wallbox_frames_fresh()
    for _ in range(901):
        clock.advance(1)
        c._on_evse_reading(evse("b"))
    assert not c.wallbox_frames_fresh()
    assert set(c.tracked) == {"a"}  # b is still not shown
    c._on_evse_reading(evse("a", "10398766"))
    assert c.wallbox_frames_fresh()


def test_a_single_box_is_judged_by_the_stream_alone(clock):
    c = coordinator(clock)
    c._on_evse_reading(evse("a"))
    clock.advance(5000)
    assert c.wallbox_frames_fresh()


@pytest.mark.parametrize("fresh", [True, False])
def test_wallbox_entities_follow_the_freshness_of_their_box(clock, fresh):
    from custom_components.ems_home.sensor import SENSOR_DESCRIPTIONS, EMSHomeSensor

    stats = StreamStats("Wallbox", connected=True, connected_since=clock.t)
    stats.note_frame(100)
    stats.note_decoded()
    coord = SimpleNamespace(
        client=SimpleNamespace(uses_https=False, host="127.0.0.1", port=80),
        data=None,
        last_update_success=True,
        evse_ws=SimpleNamespace(stats=stats),
        smart_meter_ws=SimpleNamespace(stats=stats),
        EVSE_MAX_AGE=900.0,
        METER_MAX_AGE=60.0,
        wallbox_frames_fresh=lambda: fresh,
    )
    entry = SimpleNamespace(entry_id="t")
    status = EMSHomeSensor(coord, entry, next(d for d in SENSOR_DESCRIPTIONS if d.key == "evse_status"))
    grid = EMSHomeSensor(coord, entry, next(d for d in SENSOR_DESCRIPTIONS if d.key == "grid_power_total"))
    plugged = EMSBinarySensor(coord, entry, next(d for d in BINARY_SENSOR_DESCRIPTIONS if d.key == "ev_plugged"))
    assert status.available is fresh
    assert plugged.available is fresh
    assert grid.available is True  # the meter does not care about wallboxes


def test_the_cleanup_example_names_both_spellings():
    """Review F2: English installs have …_live_stream, German ones …_livestream."""
    text = (COMPONENT.parents[1] / "docs" / "troubleshooting.md").read_text()
    for name in ("smart_meter", "wallbox"):
        assert f"{name}_live_stream" in text and f"{name}_livestream" in text
    english = json.loads((COMPONENT / "translations" / "en.json").read_text())
    assert english["entity"]["binary_sensor"]["smart_meter_connected"]["name"] == "Smart meter live stream"


def test_diagnostics_list_every_wallbox(clock):
    c = coordinator(clock)
    c._on_evse_reading(evse("a", "10398766", status=1))
    clock.advance(2)
    c._on_evse_reading(evse("b", "", status=12))
    boxes = c.wallbox_diagnostics
    assert [b["uuid"] for b in boxes] == ["a", "b"]
    assert boxes[0] == {
        "uuid": "a", "serial": "10398766", "status": 1,
        "seconds_since_last_frame": 2.0, "selected": True,
    }
    assert boxes[1]["selected"] is False and boxes[1]["serial"] is None and boxes[1]["status"] == 12


# ---------------------------------------------------------------------------
# 6. Options dialog
# ---------------------------------------------------------------------------


def _entry(options=None):
    return SimpleNamespace(options=options or {}, data={}, entry_id="e1")


def _hass_with_boxes(boxes):
    coord = SimpleNamespace(wallbox_diagnostics=boxes)
    return SimpleNamespace(data={DOMAIN: {"e1": {DATA_COORDINATOR: coord}}})


def _connection(entry, hass=None):
    return options_schema(entry, hass).schema["connection"].schema


def _fields(schema) -> list[str]:
    return [str(key) for key in schema.schema]


def test_live_interval_field_defaults_to_five_seconds():
    schema = _connection(_entry())
    assert "live_update_interval" in _fields(schema)
    result = schema({"scan_interval": 20, "timeout": 10})
    assert result["live_update_interval"] == 5
    for bad in (0, 61):
        with pytest.raises(Exception):
            schema({"scan_interval": 20, "timeout": 10, "live_update_interval": bad})


@pytest.mark.parametrize("boxes", [[], [{"uuid": "a", "serial": "1"}]])
def test_no_wallbox_field_with_a_single_wallbox(boxes):
    assert wallbox_choices(_entry(), _hass_with_boxes(boxes)) is None
    assert "wallbox" not in _fields(_connection(_entry(), _hass_with_boxes(boxes)))
    assert "wallbox" not in _fields(_connection(_entry()))


def test_the_wallbox_field_lists_every_box():
    hass = _hass_with_boxes([{"uuid": "a", "serial": "10398766"}, {"uuid": "b", "serial": None}])
    choices = wallbox_choices(_entry(), hass)
    assert [c["value"] for c in choices] == ["auto", "a", "b"]
    assert choices[1]["label"] == "SN 10398766 · a"
    assert choices[2]["label"] == "b"
    schema = _connection(_entry(), hass)
    assert "wallbox" in _fields(schema)
    assert schema({"scan_interval": 20, "timeout": 10})["wallbox"] == "auto"
    assert schema({"scan_interval": 20, "timeout": 10, "wallbox": "b"})["wallbox"] == "b"


def test_a_stored_wallbox_that_is_offline_is_still_offered():
    choices = wallbox_choices(_entry({"wallbox": "gone"}), _hass_with_boxes([]))
    assert [c["value"] for c in choices] == ["auto", "gone"]


def _save(options, submitted, hass=None):
    entry = SimpleNamespace(options=options, data={}, entry_id="e1")
    flow = EMSHomeOptionsFlow()
    flow.hass = SimpleNamespace(
        config_entries=SimpleNamespace(async_get_known_entry=lambda _: entry), data={}
    )
    flow.handler = entry.entry_id
    validated = options_schema(entry, hass)({"connection": submitted})
    return asyncio.run(flow.async_step_init(validated))["data"]


def test_saving_keeps_the_wallbox_while_the_field_is_hidden():
    assert _save({"wallbox": "b"}, {})["wallbox"] == "b"
    assert _save({}, {})["wallbox"] == "auto"
    hass = _hass_with_boxes([{"uuid": "a", "serial": "1"}, {"uuid": "b", "serial": None}])
    assert _save({}, {"wallbox": "b"}, hass)["wallbox"] == "b"


def test_saving_stores_the_live_interval():
    assert _save({}, {})["live_update_interval"] == 5
    assert _save({}, {"live_update_interval": 2})["live_update_interval"] == 2


def test_new_fields_have_labels_in_every_language():
    texts = {}
    for relative in ("strings.json", "translations/en.json", "translations/de.json"):
        document = json.loads((COMPONENT / relative).read_text("utf-8"))
        step = document["options"]["step"]["init"]["sections"]["connection"]
        for field in ("live_update_interval", "wallbox"):
            assert step["data"][field], (relative, field)
            assert step["data_description"][field], (relative, field)
        assert document["selector"]["wallbox"]["options"]["auto"]
        assert "database" in step["data_description"]["debug_logging"] or "Datenbank" in step["data_description"]["debug_logging"]
        texts[relative] = step
    assert texts["strings.json"] == texts["translations/en.json"]
    assert "(Sekunden)" in texts["translations/de.json"]["data"]["live_update_interval"]
