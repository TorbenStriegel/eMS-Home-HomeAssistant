"""Optional: only direct PV counts as savings, the house battery like grid energy."""
from __future__ import annotations

import asyncio
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

pytest.importorskip("homeassistant")

from custom_components.ems_home.config_flow import EMSHomeOptionsFlow, options_schema  # noqa: E402
from test_cycle_regressions import clock, coordinator, run_samples  # noqa: E402, F401
from test_session_energy import _Hass, _State, meter, with_sensors  # noqa: E402

COMPONENT = Path(__file__).resolve().parents[1] / "custom_components/ems_home"
PV, BATTERY = "sensor.pv", "sensor.battery"

# Five-minute means of a real charge after sunset: (car, meter, battery) in kW. The
# battery carries about half of it until it is empty; PV is zero throughout.
EVENING = [
    (6.954, 6.119, 3.813), (8.960, 7.549, 4.965), (8.963, 6.372, 4.973), (8.978, 5.024, 4.995),
    (8.979, 4.976, 4.972), (8.983, 4.937, 4.928), (8.991, 5.004, 4.907), (8.981, 5.124, 4.913),
    (8.988, 5.027, 4.927), (8.992, 5.664, 4.936), (8.965, 9.858, 1.949), (8.978, 9.728, 0.069),
    (8.978, 9.651, 0.048), (4.447, 4.312, 0.066),
]


def strict(pv=None, battery=None, grid=None):
    c = with_sensors(pv=pv, battery=battery)
    c.pv_only_savings = True
    if grid is not None:
        c._latest_smart_meter = meter(grid)
    return c


def test_the_battery_counts_as_grid_energy():
    assert strict(pv=2.0, battery=4.0, grid=3.5)._grid_share_kw(9.0) == 7.0


def test_a_low_import_does_not_turn_the_battery_into_solar_energy():
    """The meter cap would book 5 kW of battery as PV, with or without its sensor."""
    assert strict(pv=0.0, grid=4.0)._grid_share_kw(9.0) == 9.0
    assert strict(pv=0.0, battery=5.0, grid=4.0)._grid_share_kw(9.0) == 9.0


def test_direct_pv_still_saves():
    assert strict(pv=9.5, battery=0.0, grid=-0.5)._grid_share_kw(9.0) == 0.0
    assert strict(pv=3.0, grid=7.0)._grid_share_kw(9.0) == 6.0


def test_a_slightly_negative_inverter_reading_is_no_extra_grid_energy():
    assert strict(pv=-0.02, grid=9.5)._grid_share_kw(9.0) == 9.0


def test_an_unavailable_pv_sensor_invents_no_savings(clock):  # noqa: F811
    c = coordinator()
    c.hass = _Hass({PV: _State("unavailable", "kW"), BATTERY: _State(5.0, "kW")})
    c.pv_power_entity, c.battery_power_entity, c.pv_only_savings = PV, BATTERY, True
    c._latest_smart_meter = meter(4.0)
    assert c._grid_share_kw(9.0) is None
    run_samples(c, clock, 9.0, 600)
    assert c._session_energy_wh > 1000
    assert c._session_grid_wh == pytest.approx(c._session_energy_wh)


def test_off_is_the_default_and_changes_nothing():
    c = with_sensors(pv=1.0, battery=1.5)
    assert not getattr(c, "pv_only_savings", False)
    assert c._grid_share_kw(3.5) == 1.0


@pytest.mark.parametrize("pv_only, with_battery, own_kwh", [
    (False, True, 4.2), (False, False, 2.7), (True, True, 0.0), (True, False, 0.0),
])
def test_a_real_evening_charge(clock, pv_only, with_battery, own_kwh):  # noqa: F811
    """Removing the battery sensor alone is not enough; the switch is, with or without it."""
    c = coordinator()
    c.pv_power_entity, c.battery_power_entity = PV, BATTERY if with_battery else None
    c.pv_only_savings = pv_only
    for car, grid, battery in EVENING:
        c.hass = _Hass({PV: _State(0.0, "kW"), BATTERY: _State(battery, "kW")})
        c._latest_smart_meter = meter(grid)
        run_samples(c, clock, car, 300)
    assert c._session_energy_wh / 1000 == pytest.approx(9.93, abs=0.05)
    assert (c._session_energy_wh - c._session_grid_wh) / 1000 == pytest.approx(own_kwh, abs=0.06)


# -- options dialog ------------------------------------------------------------


def submit(options, submitted):
    entry = SimpleNamespace(options=options, data={}, entry_id="pv-only")
    flow = EMSHomeOptionsFlow()
    flow.hass = SimpleNamespace(
        config_entries=SimpleNamespace(async_get_known_entry=lambda _: entry),
        services=SimpleNamespace(async_services=lambda: {}), data={},
    )
    flow.handler = entry.entry_id
    return asyncio.run(flow.async_step_init(options_schema(entry)({"solar": submitted})))


def test_the_switch_is_off_until_chosen_and_then_stored():
    assert submit({}, {})["data"]["pv_only_savings"] is False
    saved = submit({}, {"pv_only_savings": True, "pv_power_entity": PV})["data"]
    assert saved["pv_only_savings"] is True and saved["battery_power_entity"] is None
    again = submit(saved, {"pv_power_entity": PV, "battery_power_entity": BATTERY})["data"]
    assert again["pv_only_savings"] is True and again["battery_power_entity"] == BATTERY


def test_the_switch_needs_the_pv_sensor(monkeypatch):
    seen = {}
    monkeypatch.setattr(EMSHomeOptionsFlow, "async_show_form", lambda self, **kw: seen.update(kw) or {"type": "form"})
    assert submit({}, {"pv_only_savings": True})["type"] == "form"
    assert seen["errors"] == {"solar": "pv_only_needs_pv"}


@pytest.mark.parametrize("relative", ["strings.json", "translations/en.json", "translations/de.json"])
def test_the_switch_and_its_error_are_translated(relative):
    options = json.loads((COMPONENT / relative).read_text())["options"]
    step = options["step"]["init"]["sections"]["solar"]
    assert step["data"]["pv_only_savings"] and step["data_description"]["pv_only_savings"]
    assert options["error"]["pv_only_needs_pv"]


@pytest.mark.parametrize("options, expected", [({}, False), ({"pv_only_savings": True}, True)])
def test_setup_passes_the_switch_on(monkeypatch, options, expected):
    from unittest.mock import AsyncMock, Mock

    from custom_components import ems_home as integration
    from test_history import FakeStore

    monkeypatch.setattr(integration, "HistoryStore", Mock(return_value=FakeStore()))
    monkeypatch.setattr(integration, "EMSHomeHTTP", Mock())
    factory = Mock(return_value=SimpleNamespace(
        async_load_session=AsyncMock(), async_config_entry_first_refresh=AsyncMock(),
        async_start_websockets=AsyncMock(), async_stop_websockets=AsyncMock(),
    ))
    monkeypatch.setattr(integration, "EMSHomeCoordinator", factory)
    monkeypatch.setattr(integration, "_async_register_services", Mock())
    monkeypatch.setattr(integration, "_async_register_card", AsyncMock())
    hass = SimpleNamespace(
        data={}, async_add_executor_job=AsyncMock(),
        config=SimpleNamespace(config_dir="/tmp", path=lambda *parts: "/tmp"),
        config_entries=SimpleNamespace(async_forward_entry_setups=AsyncMock()),
        bus=SimpleNamespace(async_listen_once=Mock()),
    )
    entry = SimpleNamespace(
        entry_id="runtime", options=options, data={"host": "localhost", "password": "test-only"},
        async_on_unload=Mock(), add_update_listener=Mock(),
    )
    assert asyncio.run(integration.async_setup_entry(hass, entry))
    assert factory.call_args.kwargs["pv_only_savings"] is expected
