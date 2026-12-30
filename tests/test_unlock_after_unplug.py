"""Optional: lift the lock set after a charge as soon as the car is unplugged.

The real coordinator runs against a simulated eMS Home: one wallbox frame per second,
one poll every 20 s, and mode writes that the device reports back on the next poll.
"""
from __future__ import annotations

import asyncio
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

pytest.importorskip("homeassistant")

from homeassistant.core import HomeAssistant  # noqa: E402
from homeassistant.helpers import frame  # noqa: E402

from custom_components.ems_home import coordinator as coord_mod  # noqa: E402
from custom_components.ems_home.config_flow import EMSHomeOptionsFlow, options_schema  # noqa: E402
from custom_components.ems_home.coordinator import EMSHomeCoordinator  # noqa: E402
from custom_components.ems_home.ems_home_api import (  # noqa: E402
    ChargeModeConfig,
    DeviceStatus,
    EMobilityState,
    PhaseValues,
)
from custom_components.ems_home.ws_proto import EVSE_STATUS_TEXT, EVSEReading  # noqa: E402

from test_recorder_load import Clock, Timers  # noqa: E402

COMPONENT = Path(__file__).resolve().parents[1] / "custom_components" / "ems_home"
NO_CAR, CHARGING, PAUSED, ERROR = 1, 10, 12, 21


class Device:
    """The eMS Home: mode, charging power, and writes that can fail."""

    host, port, uses_https, token = "127.0.0.1", 80, False, None

    def __init__(self, mode="grid"):
        self.mode, self.power_kw, self.writes, self.fail = mode, 0.0, [], False

    def get_device_status(self):
        return DeviceStatus("idle", 0, 0, 1, 1, 1, 1, 1, 1)

    def get_emobility_state(self):
        zero = PhaseValues(0, 0, 0, 0)
        return EMobilityState(PhaseValues(int(self.power_kw * 1_000_000), 0, 0, 0), zero, False)

    def get_charge_mode(self):
        return ChargeModeConfig(self.mode, 0, 60, 0, 60)

    def set_charge_mode(self, mode, *_args, **_kwargs):
        if self.fail:
            raise ConnectionError("device away")
        self.writes.append(mode)
        self.mode = mode


class FileStore:
    """Keeps what a restart would find on disk."""

    def __init__(self):
        self.saved = None

    def async_delay_save(self, build, _delay):
        self.saved = json.loads(json.dumps(build()))

    async def async_load(self):
        return self.saved


class Rig:
    def __init__(self, hass, clock, device, store, poll_every=20, **options):
        self.clock, self.device, self.poll_every = clock, device, poll_every
        options.setdefault("lock_after_charge", True)
        options.setdefault("unlock_mode", "hybrid")
        self.c = EMSHomeCoordinator(hass, device, **options)
        self.c._store = store
        self.c.WRITE_RETRY_DELAY = 0
        self.c.evse_ws = SimpleNamespace(
            stats=SimpleNamespace(connected=True, as_dict=dict), update_token=lambda _t: None
        )
        self.c.async_request_refresh = self.poll

    async def poll(self):
        self.c.data = await self.c._async_update_data()

    async def run(self, seconds, status, power=0.0, frames=True):
        self.device.power_kw = power
        for _ in range(int(seconds)):
            self.clock.advance(1)
            if frames:
                self.c._on_evse_reading(EVSEReading(uuid="box", evse_status=status))
            if int(self.clock.t) % self.poll_every == 0:
                await self.poll()
            for _ in range(12):
                await asyncio.sleep(0)

    async def charge_until_full(self):
        """A normal charge; the car stays plugged in afterwards."""
        await self.run(300, CHARGING, 9.0)
        await self.run(400, PAUSED)


@pytest.fixture()
def scenario(tmp_path, monkeypatch):
    """Run an async scenario with a simulated clock, device and storage."""
    clock = Clock()
    monkeypatch.setattr(coord_mod.time, "monotonic", clock.monotonic)
    monkeypatch.setattr(coord_mod, "async_call_later", Timers())

    def play(story, *, mode="grid", **options):
        async def main():
            hass = HomeAssistant(str(tmp_path))
            if hasattr(frame, "async_setup"):  # newer versions insist on it
                frame.async_setup(hass)

            async def direct(func, *args):
                return func(*args)

            hass.async_add_executor_job = direct
            device, store = Device(mode), FileStore()

            async def start(**changed):
                rig = Rig(hass, clock, device, store, **{**options, **changed})
                await rig.c.async_load_session()
                await rig.poll()
                return rig

            await story(await start(), device, start)
            for task in asyncio.all_tasks() - {asyncio.current_task()}:
                task.cancel()

        asyncio.run(main())

    return play


@pytest.mark.parametrize("target", ["hybrid", "pv", "grid"])
def test_the_lock_is_lifted_in_the_chosen_mode_when_the_car_leaves(scenario, target):
    async def story(rig, device, _start):
        await rig.charge_until_full()
        assert device.writes == ["lock"]
        await rig.run(3600, PAUSED)
        assert device.writes == ["lock"], "a plugged-in car keeps the lock"
        await rig.run(15, NO_CAR)
        assert device.writes == ["lock", target]
        await rig.run(600, NO_CAR)
        assert device.writes == ["lock", target], "one write is enough"
        # The next car charges, and the cycle repeats.
        await rig.charge_until_full()
        await rig.run(15, NO_CAR)
        assert device.writes == ["lock", target] * 2

    scenario(story, unlock_mode=target)


@pytest.mark.parametrize("choice", [None, "stay_locked", "lock", "nonsense"])
def test_without_a_mode_the_wallbox_stays_locked(scenario, choice):
    async def story(rig, device, _start):
        await rig.charge_until_full()
        await rig.run(600, NO_CAR)
        assert device.writes == ["lock"]

    scenario(story, unlock_mode=choice)


def test_nothing_is_written_while_the_lock_option_is_off(scenario):
    async def story(rig, device, _start):
        await rig.charge_until_full()
        await rig.run(600, NO_CAR)
        assert device.writes == []

    scenario(story, lock_after_charge=False)


def test_short_wrong_readings_do_not_unlock(scenario):
    async def story(rig, device, _start):
        await rig.charge_until_full()
        for _ in range(20):
            await rig.run(8, NO_CAR)
            await rig.run(1, PAUSED)
        assert device.writes == ["lock"]

    scenario(story)


@pytest.mark.parametrize("status", [code for code in EVSE_STATUS_TEXT if code != NO_CAR] + [99])
def test_only_a_positive_no_vehicle_unlocks(scenario, status):
    """An error or an unknown state is not a car that left."""

    async def story(rig, device, _start):
        await rig.charge_until_full()
        await rig.run(300, status)
        assert device.writes == ["lock"]

    scenario(story)


def test_a_quick_change_of_cars_does_not_meet_a_locked_wallbox(scenario):
    """Measured on a real wallbox: 46 s between the two cars."""

    async def story(rig, device, _start):
        await rig.charge_until_full()
        await rig.run(46, NO_CAR)
        assert device.mode == "hybrid"

    scenario(story)


def test_a_lock_set_by_hand_stays(scenario):
    async def story(rig, device, _start):
        await rig.c.async_set_charge_mode("lock")
        await rig.run(300, PAUSED)
        await rig.run(300, NO_CAR)
        assert device.writes == ["lock"]

    scenario(story)


def test_a_lock_set_by_hand_during_the_charge_stays(scenario):
    async def story(rig, device, _start):
        await rig.run(300, CHARGING, 9.0)
        await rig.c.async_set_charge_mode("lock")
        await rig.run(400, PAUSED)
        await rig.run(300, NO_CAR)
        assert device.writes == ["lock"]

    scenario(story)


def test_locking_again_by_hand_takes_the_lock_over(scenario):
    """The automatic release arms with the same call, so its hold is safe as well."""

    async def story(rig, device, _start):
        await rig.charge_until_full()
        await rig.c.async_set_charge_mode("lock")
        await rig.run(300, NO_CAR)
        assert device.writes == ["lock", "lock"]

    scenario(story)


def test_a_lock_that_follows_a_manual_unlock_is_not_ours(scenario):
    async def story(rig, device, _start):
        await rig.charge_until_full()
        device.mode = "grid"  # changed in the vendor app
        await rig.run(60, PAUSED)
        device.mode = "lock"  # and locked again there
        await rig.run(60, PAUSED)
        await rig.run(300, NO_CAR)
        assert device.writes == ["lock"]

    scenario(story)


@pytest.mark.parametrize("leaves", ["before", "during"])
def test_a_restart_does_not_forget_the_lock(scenario, leaves):
    async def story(rig, device, start):
        await rig.charge_until_full()
        if leaves == "before":
            await rig.run(5, NO_CAR)
        rig.c.unloading = True
        restarted = await start()
        await restarted.run(15, NO_CAR)
        assert device.writes == ["lock", "hybrid"]
        again = await start()
        await again.run(300, NO_CAR)
        assert device.writes == ["lock", "hybrid"]

    scenario(story)


def test_a_wallbox_unlocked_during_the_restart_is_left_alone(scenario):
    async def story(rig, device, start):
        await rig.charge_until_full()
        device.mode = "pv"
        restarted = await start()
        await restarted.run(60, PAUSED)
        device.mode = "lock"
        await restarted.run(300, NO_CAR)
        assert device.writes == ["lock"]

    scenario(story)


def test_a_failed_unlock_is_repeated_without_flooding_the_device(scenario):
    async def story(rig, device, _start):
        await rig.charge_until_full()
        device.fail = True
        attempts = []
        write = rig.c.async_set_charge_mode

        async def counted(mode):
            attempts.append(mode)
            return await write(mode)

        rig.c.async_set_charge_mode = counted
        await rig.run(200, NO_CAR)
        assert 3 <= len(attempts) <= 4
        device.fail = False
        await rig.run(60, NO_CAR)
        assert device.writes == ["lock", "hybrid"]

    scenario(story)


def test_a_failed_lock_leaves_nothing_to_unlock(scenario):
    async def story(rig, device, _start):
        await rig.run(300, CHARGING, 9.0)
        device.fail = True
        await rig.run(400, PAUSED)
        device.fail = False
        device.mode = "lock"  # somebody locks it later
        await rig.run(300, NO_CAR)
        assert device.writes == []

    scenario(story)


@pytest.mark.parametrize("poll_every", [3, 20, 60])
def test_unplugging_during_the_charge_goes_straight_to_the_mode(scenario, poll_every):
    async def story(rig, device, _start):
        await rig.run(300, CHARGING, 9.0)
        await rig.run(240, NO_CAR)
        assert device.writes == ["hybrid"], "no lock in between"

    scenario(story, poll_every=poll_every)


def test_a_wallbox_error_at_the_end_of_a_charge_still_locks(scenario):
    """An error is not a car that left, so the lock is set – and stays."""

    async def story(rig, device, _start):
        await rig.run(300, CHARGING, 9.0)
        await rig.run(400, ERROR)
        assert device.writes == ["lock"]

    scenario(story)


def test_two_short_charges_in_a_row_do_not_delay_the_unlock(scenario):
    """The pause between two attempts must not carry over to the next lock."""

    async def story(rig, device, _start):
        rig.c.UNLOCK_RETRY_SECONDS = 3600.0
        for _ in range(2):
            await rig.charge_until_full()
            assert device.mode == "lock"
            await rig.run(15, NO_CAR)
            assert device.mode == "hybrid"

    scenario(story)


def test_unplugging_during_the_charge_writes_nothing_if_the_mode_fits(scenario):
    async def story(rig, device, _start):
        await rig.run(300, CHARGING, 9.0)
        await rig.run(200, NO_CAR)
        assert device.writes == []

    scenario(story, mode="hybrid")


def test_a_wallbox_that_only_reports_changes_is_unlocked_by_the_poll(scenario):
    async def story(rig, device, _start):
        await rig.charge_until_full()
        await rig.run(1, NO_CAR)
        await rig.run(60, NO_CAR, frames=False)
        assert device.writes == ["lock", "hybrid"]

    scenario(story)


def test_an_old_reading_of_a_dead_stream_does_not_unlock(scenario):
    async def story(rig, device, _start):
        await rig.charge_until_full()
        await rig.run(1, NO_CAR)
        rig.c.evse_ws.stats.connected = False
        await rig.run(300, NO_CAR, frames=False)
        assert device.writes == ["lock"]

    scenario(story)


def test_a_choice_made_while_the_car_leaves_wins(scenario):
    async def story(rig, device, _start):
        await rig.charge_until_full()
        rig.c._pending_mode, rig.c._pending_mode_deadline = "pv", rig.clock.t + 20
        await rig.run(15, NO_CAR)
        assert device.writes == ["lock"]

    scenario(story)


# -- options dialog ------------------------------------------------------------


def submit(options, submitted):
    entry = SimpleNamespace(options=options, data={}, entry_id="unlock")
    flow = EMSHomeOptionsFlow()
    flow.hass = SimpleNamespace(
        config_entries=SimpleNamespace(async_get_known_entry=lambda _: entry),
        services=SimpleNamespace(async_services=lambda: {}), data={},
    )
    flow.handler = entry.entry_id
    return asyncio.run(flow.async_step_init(options_schema(entry)(submitted)))


def test_existing_installations_keep_their_behaviour():
    saved = submit({"lock_after_charge": True}, {})["data"]
    assert saved["lock_after_charge"] is True
    assert saved["unlock_after_unplug"] == "stay_locked"


def test_the_choice_is_stored_and_survives_a_save_without_its_section():
    section = {"lock_after_charge": True, "unlock_after_unplug": "pv"}
    saved = submit({}, {"after_charge": section})["data"]
    assert {key: saved[key] for key in section} == section
    again = submit(saved, {"notify": {}})["data"]
    assert {key: again[key] for key in section} == section


def test_the_choice_cannot_be_cleared():
    """A cleared field would silently keep the old mode; "stay locked" is in the list."""
    from custom_components.ems_home.config_flow import after_charge_schema

    schema = after_charge_schema(SimpleNamespace(options={"unlock_after_unplug": "grid"})).schema
    field = next(key for key in schema if key == "unlock_after_unplug")
    assert type(field).__name__ == "Required" and field.default() == "grid"
    stored = {"lock_after_charge": True, "unlock_after_unplug": "grid"}
    off = {"lock_after_charge": True, "unlock_after_unplug": "stay_locked"}
    assert submit(stored, {"after_charge": off})["data"]["unlock_after_unplug"] == "stay_locked"


def test_unlocking_needs_the_wallbox_stream(monkeypatch):
    seen = {}
    monkeypatch.setattr(
        EMSHomeOptionsFlow, "async_show_form", lambda self, **kw: seen.update(kw) or {"type": "form"}
    )
    form = {"connection": {"enable_evse_stream": False}}
    assert submit({}, {**form, "after_charge": {"lock_after_charge": True, "unlock_after_unplug": "pv"}})["type"] == "form"
    assert seen["errors"] == {"connection": "unlock_needs_evse"}
    assert submit({}, {**form, "after_charge": {"lock_after_charge": True}})["type"] != "form"
    assert submit({}, {**form, "after_charge": {"unlock_after_unplug": "pv"}})["type"] != "form"


@pytest.mark.parametrize("relative", ["strings.json", "translations/en.json", "translations/de.json"])
def test_everything_in_the_section_is_translated(relative):
    texts = json.loads((COMPONENT / relative).read_text())
    step = texts["options"]["step"]["init"]["sections"]
    fields = {"lock_after_charge", "unlock_after_unplug"}
    assert set(step["after_charge"]["data"]) == set(step["after_charge"]["data_description"]) == fields
    assert not fields & set(step["notify"]["data"])
    assert set(texts["selector"]["unlock_after_unplug"]["options"]) == {"stay_locked", "hybrid", "pv", "grid"}
    assert texts["options"]["error"]["unlock_needs_evse"]
