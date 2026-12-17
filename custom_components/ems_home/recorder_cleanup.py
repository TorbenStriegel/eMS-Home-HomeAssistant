"""Offer to delete the history that older versions wrote for diagnostic entities.

Versions before 1.4.2 stored the stream counters (frames, bytes, seconds) as attributes
of the two live stream sensors, so the recorder wrote about two rows per second for each
of them, and an installation with two wallboxes wrote the serial number sensor on every
frame. Those rows have no further use, but they stay in the database until
``purge_keep_days`` has passed and fill the activity log in the meantime.

When an entry still has many of them, a fixable repair issue offers to delete exactly
those entities' history. Nothing is deleted without the user's click.
"""
from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import Callable, Iterable
from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_call_later
from homeassistant.util import dt as dt_util

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

#: (platform, description key) of the entities whose history may be deleted. Each one
#: is a diagnostic entity: its history carries nothing the card, the energy dashboard
#: or the charging history reads.
CLEANUP_ENTITIES: tuple[tuple[str, str], ...] = (
    ("binary_sensor", "smart_meter_connected"),
    ("binary_sensor", "wallbox_connected"),
    ("sensor", "evse_serial"),
)

ISSUE_TRANSLATION_KEY = "recorder_cleanup"
#: Below this many rows the entities are left alone. Version 1.4.2 writes a few rows a
#: day for them; older versions wrote this many in under two hours.
ROW_THRESHOLD = 10_000
#: The check waits until the start has settled; one indexed query, then nothing.
CHECK_DELAY = 120.0
POLL_INTERVAL = 30.0
POLL_TIMEOUT = 6 * 3600.0
LEARN_MORE_URL = (
    "https://github.com/TorbenStriegel/eMS-Home-HomeAssistant/blob/main/"
    "docs/troubleshooting.md#database-size"
)

DATA_CLEANUP_TASKS = f"{DOMAIN}_recorder_cleanup"

TEXTS = {
    "de": {
        "title": "eMS Home · Datenbank aufgeräumt",
        "done": "{rows} alte Einträge der Diagnose-Entitäten von {device} wurden gelöscht.",
        "repack": (
            "Home Assistant verkleinert jetzt die Datenbankdatei. Das kann einige "
            "Minuten dauern."
        ),
        "no_repack": (
            "Der frei gewordene Platz wird für neue Daten wiederverwendet. Die Datei "
            "selbst schrumpft beim nächsten automatischen Verkleinern (einmal im Monat)."
        ),
    },
    "en": {
        "title": "eMS Home · Database cleaned up",
        "done": "{rows} old entries of the diagnostic entities of {device} were deleted.",
        "repack": (
            "Home Assistant is now shrinking the database file. This can take a few "
            "minutes."
        ),
        "no_repack": (
            "The freed space is reused for new data. The file itself shrinks at the next "
            "automatic repack (once a month)."
        ),
    },
}


def issue_id(entry_id: str) -> str:
    """One issue per config entry."""
    return f"{ISSUE_TRANSLATION_KEY}_{entry_id}"


def _german(hass: HomeAssistant) -> bool:
    return (getattr(hass.config, "language", "en") or "en").lower().startswith("de")


def texts(hass: HomeAssistant) -> dict[str, str]:
    """German or English, following the configured language."""
    return TEXTS["de"] if _german(hass) else TEXTS["en"]


def format_rows(hass: HomeAssistant, rows: int) -> str:
    """1.835.539 in German, 1,835,539 otherwise."""
    text = f"{rows:,}"
    return text.replace(",", ".") if _german(hass) else text


@callback
def cleanup_entity_ids(hass: HomeAssistant, entry_id: str) -> list[str]:
    """The current entity ids of this entry's diagnostic entities.

    Looked up by unique id, so a renamed device or a German entity id does not matter.
    """
    registry = er.async_get(hass)
    found: list[str] = []
    for platform, key in CLEANUP_ENTITIES:
        entity_id = registry.async_get_entity_id(platform, DOMAIN, f"{entry_id}_{key}")
        if entity_id:
            found.append(entity_id)
    return found


# --- database access (runs in the recorder's executor) -------------------------------


def _metadata_ids(session: Any, entity_ids: Iterable[str]) -> list[int]:
    from sqlalchemy import bindparam, text

    stmt = text(
        "SELECT metadata_id FROM states_meta WHERE entity_id IN :entity_ids"
    ).bindparams(bindparam("entity_ids", expanding=True))
    return [row[0] for row in session.execute(stmt, {"entity_ids": list(entity_ids)})]


def rows_at_least(session: Any, entity_ids: Iterable[str], minimum: int) -> bool:
    """True when these entities have at least ``minimum`` rows.

    Stops after ``minimum`` index entries instead of counting millions.
    """
    from sqlalchemy import bindparam, text

    ids = _metadata_ids(session, entity_ids)
    if not ids:
        return False
    if minimum <= 0:
        return True
    stmt = text(
        "SELECT state_id FROM states WHERE metadata_id IN :ids LIMIT 1 OFFSET :skip"
    ).bindparams(bindparam("ids", expanding=True))
    return session.execute(stmt, {"ids": ids, "skip": minimum - 1}).first() is not None


def count_rows(session: Any, entity_ids: Iterable[str]) -> int:
    """All rows of these entities."""
    from sqlalchemy import bindparam, text

    ids = _metadata_ids(session, entity_ids)
    if not ids:
        return 0
    stmt = text("SELECT COUNT(*) FROM states WHERE metadata_id IN :ids").bindparams(
        bindparam("ids", expanding=True)
    )
    return int(session.execute(stmt, {"ids": ids}).scalar() or 0)


def rows_before(session: Any, entity_ids: Iterable[str], timestamp: float) -> bool:
    """True while a row older than ``timestamp`` is left."""
    from sqlalchemy import bindparam, text

    ids = _metadata_ids(session, entity_ids)
    if not ids:
        return False
    stmt = text(
        "SELECT state_id FROM states WHERE metadata_id IN :ids "
        "AND last_updated_ts < :before LIMIT 1"
    ).bindparams(bindparam("ids", expanding=True))
    return session.execute(stmt, {"ids": ids, "before": timestamp}).first() is not None


async def _async_query(
    hass: HomeAssistant, query: Callable[..., Any], *args: Any
) -> Any:
    """Run a read-only query in the recorder; None if there is no usable recorder.

    Uses only ``get_instance`` and ``session_scope`` from the recorder helper: both
    exist from 2024.12 to 2026.12, while ``async_wait_recorder`` was removed on the way.
    """
    if "recorder" not in hass.config.components:
        return None  # recorder switched off: nothing to clean up
    try:
        from homeassistant.helpers.recorder import get_instance, session_scope

        instance = get_instance(hass)
        if not await instance.async_db_ready:
            return None

        def _run() -> Any:
            with session_scope(hass=hass, read_only=True) as session:
                return query(session, *args)

        return await instance.async_add_executor_job(_run)
    # A cleanup hint must never break the setup or the flow, but a failing query
    # must be visible: a silent one hid that the feature never ran.
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning("Could not check the database for old diagnostic rows: %r", err)
        return None


async def async_count_rows(hass: HomeAssistant, entity_ids: list[str]) -> int | None:
    """Rows of these entities, or None without a recorder."""
    return await _async_query(hass, count_rows, entity_ids)


# --- the repair issue ------------------------------------------------------------------


async def async_check(hass: HomeAssistant, entry: Any, coordinator: Any) -> None:
    """Create the issue when old rows are there, remove it when they are gone."""
    entity_ids = cleanup_entity_ids(hass, entry.entry_id)
    if not entity_ids:
        ir.async_delete_issue(hass, DOMAIN, issue_id(entry.entry_id))
        return
    if cleanup_running(hass, entry.entry_id):
        return
    many = await _async_query(hass, rows_at_least, entity_ids, ROW_THRESHOLD)
    if many is None:
        return
    if not many:
        ir.async_delete_issue(hass, DOMAIN, issue_id(entry.entry_id))
        return
    if getattr(coordinator, "debug_logging", False):
        # Verbose logging stores the counters on purpose; offer the cleanup after it.
        ir.async_delete_issue(hass, DOMAIN, issue_id(entry.entry_id))
        return
    _LOGGER.info(
        "The database holds at least %s rows of the diagnostic entities %s; "
        "Settings → Repairs offers to delete them",
        ROW_THRESHOLD,
        ", ".join(entity_ids),
    )
    ir.async_create_issue(
        hass,
        DOMAIN,
        issue_id(entry.entry_id),
        is_fixable=True,
        is_persistent=False,
        severity=ir.IssueSeverity.WARNING,
        translation_key=ISSUE_TRANSLATION_KEY,
        translation_placeholders={"device": entry.title},
        learn_more_url=LEARN_MORE_URL,
        data={"entry_id": entry.entry_id},
    )


@callback
def async_schedule_check(
    hass: HomeAssistant, entry: Any, coordinator: Any, delay: float = CHECK_DELAY
) -> Callable[[], None]:
    """Run the check once, ``delay`` seconds from now.

    The returned handle cancels the timer, or the check if it is already running.
    """
    running: list[asyncio.Task] = []

    @callback
    def _run(_now: Any) -> None:
        running.append(
            hass.async_create_background_task(
                async_check(hass, entry, coordinator),
                f"{DOMAIN} recorder cleanup check {entry.entry_id}",
            )
        )

    cancel_timer = async_call_later(hass, delay, _run)

    @callback
    def _cancel() -> None:
        cancel_timer()
        for task in running:
            task.cancel()

    return _cancel


@callback
def async_remove_issue(hass: HomeAssistant, entry_id: str) -> None:
    """The entry is gone; so are its issue and a cleanup that is still followed.

    A reload keeps the follower: the recorder keeps deleting either way, and the
    repack and the notification still belong to the click.
    """
    task = hass.data.get(DATA_CLEANUP_TASKS, {}).pop(entry_id, None)
    if task is not None and not task.done():
        task.cancel()
    try:
        ir.async_delete_issue(hass, DOMAIN, issue_id(entry_id))
    except KeyError:
        pass  # no issue registry loaded (bare test instance)


# --- the cleanup -------------------------------------------------------------------------


def cleanup_running(hass: HomeAssistant, entry_id: str) -> bool:
    """True while a cleanup for this entry is being followed."""
    task = hass.data.get(DATA_CLEANUP_TASKS, {}).get(entry_id)
    return task is not None and not task.done()


async def async_start_cleanup(
    hass: HomeAssistant,
    entry_id: str,
    device: str,
    entity_ids: list[str],
    *,
    repack: bool,
    rows: int | None,
) -> None:
    """Ask the recorder to delete the history, then follow it to the end.

    ``recorder.purge_entities`` works in batches and re-queues itself, so a repack
    queued right behind it would run after the first batch and shrink almost nothing.
    The repack is therefore requested only once no old row is left.
    """
    if cleanup_running(hass, entry_id):
        return
    started = dt_util.utcnow().timestamp()
    await hass.services.async_call(
        "recorder",
        "purge_entities",
        {"entity_id": entity_ids, "keep_days": 0},
        blocking=True,
    )
    _LOGGER.info("Deleting the recorded history of %s", ", ".join(entity_ids))
    task = hass.async_create_background_task(
        _async_follow(hass, entry_id, device, entity_ids, started, repack, rows),
        f"{DOMAIN} recorder cleanup {entry_id}",
    )
    hass.data.setdefault(DATA_CLEANUP_TASKS, {})[entry_id] = task


async def _async_follow(
    hass: HomeAssistant,
    entry_id: str,
    device: str,
    entity_ids: list[str],
    started: float,
    repack: bool,
    rows: int | None,
) -> None:
    deadline = time.monotonic() + POLL_TIMEOUT
    while True:
        await asyncio.sleep(POLL_INTERVAL)
        left = await _async_query(hass, rows_before, entity_ids, started)
        if left is None:
            _LOGGER.warning("Lost the recorder while deleting old diagnostic rows")
            return
        if not left:
            break
        if time.monotonic() > deadline:
            _LOGGER.warning(
                "Deleting the old diagnostic rows did not finish within %s hours; "
                "the recorder keeps working on it",
                int(POLL_TIMEOUT // 3600),
            )
            return

    if repack:
        await hass.services.async_call(
            "recorder", "purge", {"repack": True}, blocking=True
        )
    remaining = await async_count_rows(hass, entity_ids)
    deleted = max((rows or 0) - (remaining or 0), 0) if rows is not None else None
    _LOGGER.info(
        "Deleted the old history of %s (%s rows)%s",
        ", ".join(entity_ids),
        deleted if deleted is not None else "?",
        ", repacking the database" if repack else "",
    )
    text = texts(hass)
    message = text["done"].format(
        rows=format_rows(hass, deleted) if deleted is not None else "?", device=device
    )
    message += "\n\n" + (text["repack"] if repack else text["no_repack"])
    await hass.services.async_call(
        "persistent_notification",
        "create",
        {
            "title": text["title"],
            "message": message,
            "notification_id": f"{DOMAIN}_recorder_cleanup_{entry_id}",
        },
        blocking=True,
    )
