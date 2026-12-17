"""The repair that deletes the diagnostic rows older versions wrote.

Runs against a real Home Assistant core with the real recorder on a SQLite file: the
queries, ``recorder.purge_entities``, the issue registry and the repair flow are the
production code paths, only the thresholds and the poll interval are shortened.
"""
from __future__ import annotations

import asyncio
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

pytest.importorskip("homeassistant")
pytest.importorskip("sqlalchemy")

from homeassistant import loader
from homeassistant.config_entries import ConfigEntries
from homeassistant.const import EVENT_CALL_SERVICE
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import category_registry as cr
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import floor_registry as fr
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers import label_registry as lr
from homeassistant.helpers import recorder as recorder_helper
from homeassistant.setup import async_setup_component

from custom_components.ems_home import recorder_cleanup as rc
from custom_components.ems_home import repairs

ROOT = Path(__file__).resolve().parents[1] / "custom_components" / "ems_home"
ENTRY_ID = "entry1"
LIVE = "binary_sensor.dev_smart_meter_livestream"
WALLBOX = "binary_sensor.dev_wallbox_livestream"
SERIAL = "sensor.dev_wallbox_serial"
GRID = "sensor.dev_grid_power"


async def _boot(tmp_path: Path, *, language: str = "en") -> HomeAssistant:
    hass = HomeAssistant(str(tmp_path))
    await hass.config.async_set_time_zone("Europe/Berlin")
    hass.config.language = language
    hass.config.skip_pip = True
    loader.async_setup(hass)
    # Like bootstrap: newer cores load the registries and the config entries together.
    for registry in (fr, lr, cr, ar, dr, er, ir):
        if hasattr(registry, "async_setup"):
            registry.async_setup(hass)
    hass.config_entries = ConfigEntries(hass, {})
    await asyncio.gather(
        *(registry.async_load(hass) for registry in (fr, lr, cr, ar, dr, er, ir)),
        hass.config_entries.async_initialize(),
    )
    recorder_helper.async_initialize_recorder(hass)
    assert await async_setup_component(
        hass,
        "recorder",
        {"recorder": {"db_url": f"sqlite:///{tmp_path}/db.sqlite", "commit_interval": 0}},
    )
    assert await async_setup_component(hass, "persistent_notification", {})
    await hass.async_start()
    await hass.async_block_till_done()
    # Stopping a recorder that has not finished starting waits 60 s for it.
    instance = recorder_helper.get_instance(hass)
    assert await instance.async_db_ready
    await instance.async_block_till_done()
    registry = er.async_get(hass)
    for platform, key, object_id in (
        ("binary_sensor", "smart_meter_connected", "dev_smart_meter_livestream"),
        ("binary_sensor", "wallbox_connected", "dev_wallbox_livestream"),
        ("sensor", "evse_serial", "dev_wallbox_serial"),
        ("sensor", "grid_power", "dev_grid_power"),
    ):
        registry.async_get_or_create(
            platform, "ems_home", f"{ENTRY_ID}_{key}", suggested_object_id=object_id
        )
    entry = SimpleNamespace(entry_id=ENTRY_ID, title="eMS Home (test)")
    hass.config_entries.async_get_entry = (  # type: ignore[method-assign]
        lambda entry_id: entry if entry_id == ENTRY_ID else None
    )
    return hass


async def _write(hass: HomeAssistant, entity_id: str, rows: int) -> None:
    """``rows`` state changes, each with a new counter like the old versions."""
    for i in range(rows):
        hass.states.async_set(entity_id, "on", {"frames_received": i})
    await hass.async_block_till_done()
    await recorder_helper.get_instance(hass).async_block_till_done()


async def _rows(hass: HomeAssistant, *entity_ids: str) -> int:
    return await rc.async_count_rows(hass, list(entity_ids))


async def _stop(hass: HomeAssistant) -> None:
    await hass.async_stop(force=True)


def _coordinator(debug: bool = False) -> SimpleNamespace:
    return SimpleNamespace(debug_logging=debug)


def _entry(hass: HomeAssistant) -> SimpleNamespace:
    return hass.config_entries.async_get_entry(ENTRY_ID)


@pytest.fixture
def fast(monkeypatch):
    monkeypatch.setattr(rc, "ROW_THRESHOLD", 100)
    monkeypatch.setattr(rc, "POLL_INTERVAL", 0.05)


def test_entity_ids_come_from_the_registry_not_from_the_name(tmp_path, fast):
    async def run():
        hass = await _boot(tmp_path)
        try:
            assert rc.cleanup_entity_ids(hass, ENTRY_ID) == [LIVE, WALLBOX, SERIAL]
            assert rc.cleanup_entity_ids(hass, "other") == []
        finally:
            await _stop(hass)

    asyncio.run(run())


def test_check_raises_the_issue_only_with_many_rows(tmp_path, fast):
    async def run():
        hass = await _boot(tmp_path)
        try:
            issues = ir.async_get(hass)
            await _write(hass, LIVE, 60)
            await rc.async_check(hass, _entry(hass), _coordinator())
            assert issues.async_get_issue("ems_home", rc.issue_id(ENTRY_ID)) is None

            await _write(hass, WALLBOX, 60)  # 120 rows over both sensors
            await rc.async_check(hass, _entry(hass), _coordinator())
            issue = issues.async_get_issue("ems_home", rc.issue_id(ENTRY_ID))
            assert issue is not None and issue.is_fixable
            assert issue.translation_key == "recorder_cleanup"
            assert issue.translation_placeholders == {"device": "eMS Home (test)"}
            assert issue.data == {"entry_id": ENTRY_ID}
            assert issue.learn_more_url.endswith("troubleshooting.md#database-size")
        finally:
            await _stop(hass)

    asyncio.run(run())


def test_grid_rows_never_count(tmp_path, fast):
    async def run():
        hass = await _boot(tmp_path)
        try:
            await _write(hass, GRID, 300)
            await rc.async_check(hass, _entry(hass), _coordinator())
            assert ir.async_get(hass).async_get_issue(
                "ems_home", rc.issue_id(ENTRY_ID)
            ) is None
        finally:
            await _stop(hass)

    asyncio.run(run())


def test_verbose_logging_does_not_raise_the_issue(tmp_path, fast):
    async def run():
        hass = await _boot(tmp_path)
        try:
            await _write(hass, LIVE, 150)
            await rc.async_check(hass, _entry(hass), _coordinator(debug=True))
            assert ir.async_get(hass).async_get_issue(
                "ems_home", rc.issue_id(ENTRY_ID)
            ) is None
        finally:
            await _stop(hass)

    asyncio.run(run())


def test_issue_disappears_when_the_rows_are_gone(tmp_path, fast, monkeypatch):
    async def run():
        hass = await _boot(tmp_path)
        try:
            await _write(hass, LIVE, 150)
            await rc.async_check(hass, _entry(hass), _coordinator())
            issues = ir.async_get(hass)
            assert issues.async_get_issue("ems_home", rc.issue_id(ENTRY_ID))
            monkeypatch.setattr(rc, "ROW_THRESHOLD", 1000)
            await rc.async_check(hass, _entry(hass), _coordinator())
            assert issues.async_get_issue("ems_home", rc.issue_id(ENTRY_ID)) is None
        finally:
            await _stop(hass)

    asyncio.run(run())


async def _start_flow(hass: HomeAssistant) -> repairs.RecorderCleanupFlow:
    flow = await repairs.async_create_fix_flow(
        hass, rc.issue_id(ENTRY_ID), {"entry_id": ENTRY_ID}
    )
    assert isinstance(flow, repairs.RecorderCleanupFlow)
    flow.hass = hass
    # Newer cores read issue_id from the context the manager sets, older ones from
    # the attribute; setting the attribute there is deprecated.
    flow.context = {"issue_id": rc.issue_id(ENTRY_ID)}
    if not isinstance(getattr(type(flow), "issue_id", None), property):
        flow.issue_id = rc.issue_id(ENTRY_ID)
    flow.handler = "ems_home"
    flow.flow_id = "test"
    return flow


def _calls(hass: HomeAssistant) -> list[tuple[str, str, dict]]:
    calls: list[tuple[str, str, dict]] = []
    hass.bus.async_listen(
        EVENT_CALL_SERVICE,
        lambda event: calls.append(
            (event.data["domain"], event.data["service"], dict(event.data["service_data"]))
        ),
    )
    return calls


@pytest.mark.parametrize("repack", [False, True])
def test_fix_flow_deletes_exactly_the_diagnostic_history(
    tmp_path, fast, monkeypatch, repack
):
    async def run():
        hass = await _boot(tmp_path)
        try:
            calls = _calls(hass)
            # The recorder deletes in batches of max_bind_vars rows and re-queues
            # itself; small batches make that happen here as on a big database.
            recorder_helper.get_instance(hass).max_bind_vars = 40
            checks = rc.rows_before

            def logged(session, entity_ids, timestamp):
                left = checks(session, entity_ids, timestamp)
                calls.append(("check", "rows_before", {"left": left}))
                return left

            monkeypatch.setattr(rc, "rows_before", logged)
            from homeassistant.components.recorder import purge as recorder_purge

            batches: list[bool] = []
            purge_entity_data = recorder_purge.purge_entity_data

            def counted(*args, **kwargs):
                finished = purge_entity_data(*args, **kwargs)
                batches.append(finished)
                return finished

            monkeypatch.setattr(recorder_purge, "purge_entity_data", counted)
            await _write(hass, LIVE, 120)
            await _write(hass, WALLBOX, 80)
            await _write(hass, SERIAL, 30)
            await _write(hass, GRID, 50)
            await rc.async_check(hass, _entry(hass), _coordinator())

            flow = await _start_flow(hass)
            form = await flow.async_step_init()
            assert form["type"] == FlowResultType.FORM
            assert form["step_id"] == "confirm"
            placeholders = form["description_placeholders"]
            assert placeholders["rows"] == "230"
            assert placeholders["device"] == "eMS Home (test)"
            for entity_id in (LIVE, WALLBOX, SERIAL):
                assert f"`{entity_id}`" in placeholders["entities"]
            assert GRID not in placeholders["entities"]
            assert list(form["data_schema"].schema) == ["repack"]

            done = await flow.async_step_confirm({"repack": repack})
            assert done["type"] == FlowResultType.CREATE_ENTRY
            task = hass.data[rc.DATA_CLEANUP_TASKS][ENTRY_ID]
            await asyncio.wait_for(asyncio.shield(task), 30)
            await hass.async_block_till_done()

            assert await _rows(hass, LIVE, WALLBOX, SERIAL) == 0
            assert await _rows(hass, GRID) == 50
            services = [(domain, service) for domain, service, _ in calls]
            assert ("recorder", "purge_entities") in services
            purge = [data for domain, service, data in calls if (domain, service) == ("recorder", "purge")]
            assert purge == ([{"repack": True}] if repack else [])
            # The recorder needed several batches (it re-queued itself) ...
            assert batches.count(False) >= 2
            # ... and the follower stopped only when no old row was left.
            polls = [data["left"] for domain, _, data in calls if domain == "check"]
            assert polls and polls[-1] is False
            if repack:
                # Only after the deletion finished, or the repack shrinks nothing.
                last_poll = max(i for i, call in enumerate(calls) if call[0] == "check")
                purge_at = next(
                    i for i, (d, s_, _) in enumerate(calls) if (d, s_) == ("recorder", "purge")
                )
                assert purge_at > last_poll
            notes = [data for domain, service, data in calls if domain == "persistent_notification"]
            assert len(notes) == 1
            assert "230 old entries" in notes[0]["message"]
            assert notes[0]["notification_id"] == f"ems_home_recorder_cleanup_{ENTRY_ID}"
            purge_entities = [data for domain, service, data in calls if service == "purge_entities"]
            assert purge_entities == [{"entity_id": [LIVE, WALLBOX, SERIAL], "keep_days": 0}]

            # After the cleanup the check finds nothing to offer.
            await rc.async_check(hass, _entry(hass), _coordinator())
            assert ir.async_get(hass).async_get_issue(
                "ems_home", rc.issue_id(ENTRY_ID)
            ) is None
        finally:
            await _stop(hass)

    asyncio.run(run())


def test_home_assistant_finds_the_flow_and_closes_the_issue(tmp_path, fast):
    """Through the real repairs flow manager, the way the frontend drives it."""

    async def run():
        from homeassistant.components.repairs import issue_handler, repairs_flow_manager

        hass = await _boot(tmp_path)
        try:
            await _write(hass, LIVE, 150)
            await rc.async_check(hass, _entry(hass), _coordinator())
            hass.data["repairs"] = {}  # older cores expect the dict first
            issue_handler.async_setup(hass)
            hass.config.components.add("ems_home")  # loaded, as after setup
            manager = repairs_flow_manager(hass)
            # Older cores take the issue from data, newer ones from the context.
            form = await manager.async_init(
                "ems_home",
                context={"issue_id": rc.issue_id(ENTRY_ID)},
                data={"issue_id": rc.issue_id(ENTRY_ID)},
            )
            assert form["type"] == FlowResultType.FORM
            assert form["description_placeholders"]["rows"] == "150"
            done = await manager.async_configure(form["flow_id"], {"repack": False})
            assert done["type"] == FlowResultType.CREATE_ENTRY
            assert ir.async_get(hass).async_get_issue(
                "ems_home", rc.issue_id(ENTRY_ID)
            ) is None
            task = hass.data[rc.DATA_CLEANUP_TASKS][ENTRY_ID]
            await asyncio.wait_for(asyncio.shield(task), 30)
            assert await _rows(hass, LIVE) == 0
        finally:
            await _stop(hass)

    asyncio.run(run())


def test_a_second_click_while_it_runs_starts_nothing(tmp_path, fast, monkeypatch):
    monkeypatch.setattr(rc, "POLL_INTERVAL", 3600)

    async def run():
        hass = await _boot(tmp_path)
        try:
            calls = _calls(hass)
            await _write(hass, LIVE, 150)
            entity_ids = rc.cleanup_entity_ids(hass, ENTRY_ID)
            await rc.async_start_cleanup(
                hass, ENTRY_ID, "dev", entity_ids, repack=False, rows=150
            )
            assert rc.cleanup_running(hass, ENTRY_ID)
            await rc.async_start_cleanup(
                hass, ENTRY_ID, "dev", entity_ids, repack=False, rows=150
            )
            await hass.async_block_till_done()
            assert [s for _, s, _ in calls].count("purge_entities") == 1
            # While it runs, the check must not raise the issue again.
            await rc.async_check(hass, _entry(hass), _coordinator())
            assert ir.async_get(hass).async_get_issue(
                "ems_home", rc.issue_id(ENTRY_ID)
            ) is None
            hass.data[rc.DATA_CLEANUP_TASKS][ENTRY_ID].cancel()
        finally:
            await _stop(hass)

    asyncio.run(run())


def test_flow_aborts_and_drops_the_issue_when_nothing_is_left(tmp_path, fast):
    async def run():
        hass = await _boot(tmp_path)
        try:
            await _write(hass, LIVE, 150)
            await rc.async_check(hass, _entry(hass), _coordinator())
            await hass.services.async_call(
                "recorder", "purge_entities", {"entity_id": [LIVE]}, blocking=True
            )
            for _ in range(100):
                await recorder_helper.get_instance(hass).async_block_till_done()
                if await _rows(hass, LIVE) == 0:
                    break
                await asyncio.sleep(0.05)
            flow = await _start_flow(hass)
            result = await flow.async_step_init()
            assert result["type"] == FlowResultType.ABORT
            assert result["reason"] == "nothing_to_clean"
            assert ir.async_get(hass).async_get_issue(
                "ems_home", rc.issue_id(ENTRY_ID)
            ) is None
        finally:
            await _stop(hass)

    asyncio.run(run())


def test_verbose_logging_withdraws_an_offered_issue(tmp_path, fast):
    async def run():
        hass = await _boot(tmp_path)
        try:
            await _write(hass, LIVE, 150)
            await rc.async_check(hass, _entry(hass), _coordinator())
            issues = ir.async_get(hass)
            assert issues.async_get_issue("ems_home", rc.issue_id(ENTRY_ID))
            await rc.async_check(hass, _entry(hass), _coordinator(debug=True))
            assert issues.async_get_issue("ems_home", rc.issue_id(ENTRY_ID)) is None
        finally:
            await _stop(hass)

    asyncio.run(run())


def test_flow_keeps_the_issue_when_the_recorder_does_not_answer(
    tmp_path, fast, monkeypatch
):
    async def run():
        hass = await _boot(tmp_path)
        try:
            await _write(hass, LIVE, 150)
            await rc.async_check(hass, _entry(hass), _coordinator())

            async def no_answer(*_args):
                return None

            monkeypatch.setattr(repairs, "async_count_rows", no_answer)
            calls = _calls(hass)
            flow = await _start_flow(hass)
            result = await flow.async_step_init()
            assert result["type"] == FlowResultType.ABORT
            assert result["reason"] == "recorder_unavailable"
            assert ir.async_get(hass).async_get_issue("ems_home", rc.issue_id(ENTRY_ID))
            assert not [c for c in calls if c[1] == "purge_entities"]
        finally:
            await _stop(hass)

    asyncio.run(run())


def test_removing_the_entry_stops_the_follower_and_the_issue(
    tmp_path, fast, monkeypatch
):
    monkeypatch.setattr(rc, "POLL_INTERVAL", 3600)

    async def run():
        hass = await _boot(tmp_path)
        try:
            await _write(hass, LIVE, 150)
            await rc.async_check(hass, _entry(hass), _coordinator())
            await rc.async_start_cleanup(
                hass, ENTRY_ID, "dev", [LIVE], repack=True, rows=150
            )
            task = hass.data[rc.DATA_CLEANUP_TASKS][ENTRY_ID]
            rc.async_remove_issue(hass, ENTRY_ID)
            await asyncio.sleep(0)
            assert task.cancelled() or task.done()
            assert not rc.cleanup_running(hass, ENTRY_ID)
            assert ir.async_get(hass).async_get_issue(
                "ems_home", rc.issue_id(ENTRY_ID)
            ) is None
        finally:
            await _stop(hass)

    asyncio.run(run())


def test_unload_cancels_a_pending_check(tmp_path, fast, monkeypatch):
    async def run():
        hass = await _boot(tmp_path)
        try:
            started = asyncio.Event()
            release = asyncio.Event()

            async def slow_check(*_args):
                started.set()
                await release.wait()

            monkeypatch.setattr(rc, "async_check", slow_check)
            cancel = rc.async_schedule_check(hass, _entry(hass), _coordinator(), delay=0)
            await asyncio.wait_for(started.wait(), 5)
            cancel()
            await asyncio.sleep(0)
            pending = [
                t for t in asyncio.all_tasks()
                if "recorder cleanup check" in t.get_name() and not t.done()
            ]
            assert pending == []
        finally:
            await _stop(hass)

    asyncio.run(run())


def test_german_numbers_and_notification(tmp_path, fast):
    async def run():
        hass = await _boot(tmp_path, language="de")
        try:
            assert rc.format_rows(hass, 1835539) == "1.835.539"
            assert rc.texts(hass)["title"].endswith("Datenbank aufgeräumt")
        finally:
            await _stop(hass)

    asyncio.run(run())


def test_without_a_recorder_nothing_happens(tmp_path):
    async def run():
        hass = HomeAssistant(str(tmp_path))
        for registry in (fr, lr, cr, ar, dr):
            if hasattr(registry, "async_setup"):
                registry.async_setup(hass)
        hass.config_entries = ConfigEntries(hass, {})
        await asyncio.gather(
            *(registry.async_load(hass) for registry in (fr, lr, cr, ar, dr, er, ir)),
            hass.config_entries.async_initialize(),
        )
        er.async_get(hass).async_get_or_create(
            "binary_sensor", "ems_home", f"{ENTRY_ID}_smart_meter_connected"
        )
        assert await rc.async_count_rows(hass, [LIVE]) is None
        await rc.async_check(hass, SimpleNamespace(entry_id=ENTRY_ID, title="x"), _coordinator())
        assert ir.async_get(hass).async_get_issue("ems_home", rc.issue_id(ENTRY_ID)) is None
        await hass.async_stop(force=True)

    asyncio.run(run())


def test_unknown_issue_gets_the_plain_confirmation():
    flow = asyncio.run(repairs.async_create_fix_flow(None, "something_else", None))
    assert type(flow).__name__ == "ConfirmRepairFlow"


def test_defaults_are_meant_for_old_versions_only():
    # 1.4.2 writes a few rows a day for these entities, older versions this many in
    # under two hours: the issue must never show for a current installation.
    assert rc.ROW_THRESHOLD == 10_000
    assert rc.CHECK_DELAY >= 60
    keys = {key for _, key in rc.CLEANUP_ENTITIES}
    assert keys == {"smart_meter_connected", "wallbox_connected", "evse_serial"}


def _issue_block(name: str) -> dict:
    return json.loads((ROOT / name).read_text(encoding="utf-8"))["issues"]["recorder_cleanup"]


@pytest.mark.parametrize("name", ["strings.json", "translations/en.json", "translations/de.json"])
def test_issue_texts_exist_and_follow_hassfest(name):
    block = _issue_block(name)
    # hassfest: a fixable issue has fix_flow and no description.
    assert "description" not in block
    assert "{device}" in block["title"]
    step = block["fix_flow"]["step"]["confirm"]
    for placeholder in ("{device}", "{rows}", "{entities}"):
        assert placeholder in step["description"]
    assert step["data"]["repack"] and step["data_description"]["repack"]
    assert step["submit"]
    assert block["fix_flow"]["abort"]["nothing_to_clean"]
    assert block["fix_flow"]["abort"]["recorder_unavailable"]
    assert block["fix_flow"]["create_entry"]["default"]


def test_english_files_match():
    assert _issue_block("strings.json") == _issue_block("translations/en.json")
