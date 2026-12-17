"""End to end with a real Home Assistant state machine: how many rows would the
recorder write? The recorder stores one row per ``state_changed`` event; writing an
unchanged state with unchanged attributes only fires ``state_reported``.

One minute of smart-meter frames at five per second, the power changing on every
frame, is replayed through the real coordinator callbacks and real entities.
"""
from __future__ import annotations

import asyncio
import logging
from datetime import timedelta
from types import SimpleNamespace

import pytest

pytest.importorskip("homeassistant")

from homeassistant.const import EVENT_STATE_CHANGED  # noqa: E402
from homeassistant.core import HomeAssistant  # noqa: E402
from homeassistant.helpers.entity_platform import EntityPlatform  # noqa: E402

from custom_components.ems_home import coordinator as coord_mod  # noqa: E402
from custom_components.ems_home.binary_sensor import (  # noqa: E402
    BINARY_SENSOR_DESCRIPTIONS,
    EMSBinarySensor,
)
from custom_components.ems_home.coordinator import EMSHomeCoordinator, EMSHomeData  # noqa: E402
from custom_components.ems_home.sensor import SENSOR_DESCRIPTIONS, EMSHomeSensor  # noqa: E402
from custom_components.ems_home.ws_client import StreamStats  # noqa: E402
from custom_components.ems_home.ws_proto import SmartMeterReading  # noqa: E402

from test_recorder_load import Clock, Timers  # noqa: E402


class ClockedTimers(Timers):
    """Timers that remember when they are due on the fake clock."""

    def __init__(self, clock: Clock) -> None:
        super().__init__()
        self.clock = clock

    def __call__(self, hass, delay, callback):
        cancel = super().__call__(hass, delay, callback)
        self.scheduled[-1]["due"] = self.clock.t + delay
        return cancel

    def fire_due(self) -> None:
        for timer in self.pending:
            if timer["due"] <= self.clock.t + 1e-9:
                timer["fired"] = True
                timer["callback"](None)


def _replay(tmp_path, monkeypatch, *, debug: bool, interval: float | None) -> dict[str, int]:
    clock = Clock()
    timers = ClockedTimers(clock)
    monkeypatch.setattr(coord_mod.time, "monotonic", clock.monotonic)
    monkeypatch.setattr(coord_mod, "async_call_later", timers)

    async def run() -> dict[str, int]:
        hass = HomeAssistant(str(tmp_path))
        client = SimpleNamespace(host="127.0.0.1", port=80, uses_https=False)
        c = EMSHomeCoordinator(
            hass, client, debug_logging=debug, live_update_interval=interval
        )
        stats = StreamStats("Meter", connected=True, connected_since=clock.t)
        c.smart_meter_ws = SimpleNamespace(stats=stats)
        c.evse_ws = None
        c.data = EMSHomeData(device_status=None, emobility_state=None, charge_mode=None)

        platforms = {
            domain: EntityPlatform(
                hass=hass, logger=logging.getLogger(__name__), domain=domain,
                platform_name="ems_home", platform=None,
                scan_interval=timedelta(seconds=20), entity_namespace=None,
            )
            for domain in ("sensor", "binary_sensor")
        }
        entry = SimpleNamespace(entry_id="e2e")
        entities = [
            EMSHomeSensor(c, entry, next(d for d in SENSOR_DESCRIPTIONS if d.key == "grid_power_total")),
            EMSBinarySensor(
                c, entry, next(d for d in BINARY_SENSOR_DESCRIPTIONS if d.key == "smart_meter_connected")
            ),
        ]
        for entity in entities:
            domain = "sensor" if isinstance(entity, EMSHomeSensor) else "binary_sensor"
            entity.hass = hass
            entity.platform = platforms[domain]
            entity.entity_id = f"{domain}.{entity.entity_description.key}"
            c.async_add_listener(entity._handle_coordinator_update)

        changed: dict[str, int] = {e.entity_id: 0 for e in entities}

        def count(event) -> None:
            changed[event.data["entity_id"]] += 1

        hass.bus.async_listen(EVENT_STATE_CHANGED, count)

        for frame in range(300):  # 60 s at 5 frames per second
            clock.advance(0.2)
            timers.fire_due()
            stats.note_frame(130)
            stats.note_decoded()
            reading = SmartMeterReading()
            reading.power_total = 1000.0 + frame  # a new value on every frame
            c._on_smart_meter_reading(reading)
        await hass.async_block_till_done()
        await hass.async_stop(force=True)
        return changed

    return asyncio.run(run())


def test_default_settings_write_a_fraction_of_the_rows(tmp_path, monkeypatch):
    changed = _replay(tmp_path, monkeypatch, debug=False, interval=None)
    # Grid power: one row per 5 s instead of one per second (or per frame).
    assert 11 <= changed["sensor.grid_power_total"] <= 13
    # The stream sensor does not change at all while the stream runs.
    assert changed["binary_sensor.smart_meter_connected"] == 1


def test_one_second_interval_behaves_like_before(tmp_path, monkeypatch):
    changed = _replay(tmp_path, monkeypatch, debug=False, interval=1)
    assert 59 <= changed["sensor.grid_power_total"] <= 61
    assert changed["binary_sensor.smart_meter_connected"] == 1


def test_debug_logging_records_the_counters(tmp_path, monkeypatch):
    changed = _replay(tmp_path, monkeypatch, debug=True, interval=None)
    assert changed["binary_sensor.smart_meter_connected"] >= 11
