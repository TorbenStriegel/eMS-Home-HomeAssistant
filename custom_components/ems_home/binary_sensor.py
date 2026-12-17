"""Binary sensors for eMS Home."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.const import EntityCategory
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .auto_charge_entities import async_setup_problem
from .const import DATA_COORDINATOR, DOMAIN
from .coordinator import EMSHomeCoordinator, EMSHomeData
from .sensor import stream_alive, wallbox_fresh

#: Live stream attributes that change rarely – safe to record. The counters
#: (frames, bytes, seconds) only appear with debug logging.
STREAM_ATTRIBUTES = (
    "connected",
    "reconnects",
    "undecodable_frames",
    "last_error",
    "last_error_at",
)


@dataclass(kw_only=True)
class EMSBinarySensorDescription(BinarySensorEntityDescription):
    value_fn: Callable[[EMSHomeData], bool | None]


BINARY_SENSOR_DESCRIPTIONS: tuple[EMSBinarySensorDescription, ...] = (
    EMSBinarySensorDescription(
        key="ev_charging",
        translation_key="ev_charging",
        device_class=BinarySensorDeviceClass.BATTERY_CHARGING,
        icon="mdi:ev-station",
        value_fn=lambda d: d.charge_state == "charging",
    ),
    EMSBinarySensorDescription(
        key="ev_plugged",
        translation_key="ev_plugged",
        device_class=BinarySensorDeviceClass.PLUG,
        icon="mdi:ev-plug-type2",
        value_fn=lambda d: (
            d.evse.is_plugged if d.evse is not None else d.charging_power_kw > 0
        ),
    ),
    EMSBinarySensorDescription(
        key="overload_protection",
        translation_key="overload_protection",
        # No PROBLEM: the flag means "the protection is currently limiting the
        # charging current", which is the feature doing its job, not a fault.
        icon="mdi:shield-check-outline",
        # Debounced: the firmware toggles the flag on single frames.
        value_fn=lambda d: d.overload_sustained,
    ),
    EMSBinarySensorDescription(
        key="smart_meter_connected",
        translation_key="smart_meter_connected",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: None,
    ),
    EMSBinarySensorDescription(
        key="wallbox_connected",
        translation_key="wallbox_connected",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: None,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: EMSHomeCoordinator = hass.data[DOMAIN][entry.entry_id][DATA_COORDINATOR]
    async_add_entities(
        EMSBinarySensor(coordinator, entry, description)
        for description in BINARY_SENSOR_DESCRIPTIONS
    )
    await async_setup_problem(hass, entry, async_add_entities)


class EMSBinarySensor(CoordinatorEntity[EMSHomeCoordinator], BinarySensorEntity):
    """Binary sensor for charging/plugged state and stream health."""

    entity_description: EMSBinarySensorDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: EMSHomeCoordinator,
        entry: ConfigEntry,
        description: EMSBinarySensorDescription,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="eMS Home",
            manufacturer="ABL",
            model="eMS Home",
            model_id="ems-home",
        )

    @property
    def available(self) -> bool:
        """Charging/plugged come from the wallbox stream, so a dead stream means
        no statement – otherwise the last cached value looks like fresh news."""
        if not super().available:
            return False
        if self.entity_description.key in ("ev_charging", "ev_plugged"):
            ws = self.coordinator.evse_ws
            if ws is None:
                return False
            return stream_alive(ws.stats, self.coordinator.EVSE_MAX_AGE) and wallbox_fresh(
                self.coordinator
            )
        return True

    @property
    def is_on(self) -> bool | None:
        key = self.entity_description.key
        if key == "smart_meter_connected":
            return self.coordinator.smart_meter_connected
        if key == "wallbox_connected":
            return self.coordinator.evse_connected
        data = self.coordinator.data
        if data is None:
            return None
        try:
            return self.entity_description.value_fn(data)
        except (AttributeError, TypeError):
            return None

    @property
    def extra_state_attributes(self) -> dict | None:
        key = self.entity_description.key
        stream = {
            "smart_meter_connected": self.coordinator.smart_meter_ws,
            "wallbox_connected": self.coordinator.evse_ws,
        }.get(key)
        if key == "overload_protection":
            data = self.coordinator.data
            if data is None:
                return None
            # What the device reported on the last poll – the state above is the
            # debounced version of it.
            return {"raw_active": data.overload_raw}
        if stream is None:
            return None
        stats = stream.stats.as_dict()
        if getattr(self.coordinator, "debug_logging", False):
            return stats
        # Frames, bytes and seconds change on every update, and every attribute
        # change is a new row in the recorder database (~2 per second and sensor).
        # They stay in the diagnostics download; debug logging adds them back here.
        return {key: stats.get(key) for key in STREAM_ATTRIBUTES}
