"""Repair flows of the eMS Home integration."""
from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant import data_entry_flow
from homeassistant.components.repairs import ConfirmRepairFlow, RepairsFlow
from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir

from .const import DOMAIN
from .recorder_cleanup import (
    ISSUE_TRANSLATION_KEY,
    async_count_rows,
    async_start_cleanup,
    cleanup_entity_ids,
    format_rows,
)

CONF_REPACK = "repack"


class RecorderCleanupFlow(RepairsFlow):
    """Delete the recorded history of the diagnostic entities after a confirmation."""

    def __init__(self, entry_id: str) -> None:
        self._entry_id = entry_id
        self._rows: int | None = None

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> data_entry_flow.FlowResult:
        return await self.async_step_confirm()

    async def async_step_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> data_entry_flow.FlowResult:
        entity_ids = cleanup_entity_ids(self.hass, self._entry_id)
        entry = self.hass.config_entries.async_get_entry(self._entry_id)
        if entry is None or not entity_ids:
            ir.async_delete_issue(self.hass, DOMAIN, self.issue_id)
            return self.async_abort(reason="nothing_to_clean")

        if user_input is not None:
            await async_start_cleanup(
                self.hass,
                self._entry_id,
                entry.title,
                entity_ids,
                repack=bool(user_input.get(CONF_REPACK, False)),
                rows=self._rows,
            )
            return self.async_create_entry(data={})

        self._rows = await async_count_rows(self.hass, entity_ids)
        if self._rows is None:
            # The recorder is gone or does not answer; keep the issue for later.
            return self.async_abort(reason="recorder_unavailable")
        if self._rows == 0:
            ir.async_delete_issue(self.hass, DOMAIN, self.issue_id)
            return self.async_abort(reason="nothing_to_clean")

        names = []
        for entity_id in entity_ids:
            state = self.hass.states.get(entity_id)
            name = state.name if state is not None else None
            names.append(f"- {name} (`{entity_id}`)" if name else f"- `{entity_id}`")
        return self.async_show_form(
            step_id="confirm",
            data_schema=vol.Schema({vol.Optional(CONF_REPACK, default=False): bool}),
            description_placeholders={
                "device": entry.title,
                "rows": format_rows(self.hass, self._rows),
                "entities": "\n".join(names),
            },
        )


async def async_create_fix_flow(
    hass: HomeAssistant,
    issue_id: str,
    data: dict[str, str | int | float | None] | None,
) -> RepairsFlow:
    """Hand out the flow that belongs to the issue."""
    if issue_id.startswith(f"{ISSUE_TRANSLATION_KEY}_") and data and data.get("entry_id"):
        return RecorderCleanupFlow(str(data["entry_id"]))
    return ConfirmRepairFlow()
