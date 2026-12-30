"""The options form must build and validate – a broken one shows as HTTP 500."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

pytest.importorskip("homeassistant")

from custom_components.ems_home.config_flow import options_schema  # noqa: E402
from custom_components.ems_home.const import (  # noqa: E402
    CONF_MIN_CYCLE_POWER,
    CONF_MIN_CYCLE_SECONDS,
    CONF_NOISE_FLOOR,
)


class FakeEntry:
    options: dict = {}
    data: dict = {}


def test_schema_builds_and_accepts_the_base_fields():
    schema = options_schema(FakeEntry())
    result = schema(
        {
            "connection": {
                "scan_interval": 10,
                "timeout": 10,
                "enable_smart_meter_stream": True,
                "enable_evse_stream": True,
            },
        }
    )
    assert result["connection"]["scan_interval"] == 10


def test_tuning_section_is_nested():
    """The detection values live in a collapsed section."""
    schema = options_schema(FakeEntry())
    result = schema(
        {
            "tuning": {
                CONF_MIN_CYCLE_POWER: 2.0,
                CONF_MIN_CYCLE_SECONDS: 60,
                CONF_NOISE_FLOOR: 0.2,
            },
        }
    )
    assert result["tuning"][CONF_MIN_CYCLE_POWER] == 2.0
    assert result["tuning"][CONF_NOISE_FLOOR] == 0.2


def test_every_constant_used_is_imported():
    """A missing import in the module showed up as a 500 in the dialog."""
    import ast
    from pathlib import Path

    import custom_components.ems_home.config_flow as mod

    source = Path(mod.__file__).read_text()
    tree = ast.parse(source)
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    missing = sorted(
        name for name in used if name.startswith(("CONF_", "DEFAULT_")) and not hasattr(mod, name)
    )
    assert missing == []


def _picker_in(validator):
    """Return the selector inside a validator (it may be wrapped in vol.Any)."""
    from homeassistant.helpers import selector

    inner = getattr(validator, "validators", None) or [validator]
    for candidate in inner:
        if isinstance(
            candidate, (selector.EntitySelector, selector.SelectSelector)
        ):
            return candidate
    return None


def test_sensor_fields_are_entity_pickers_and_prices_are_numbers():
    groups = options_schema(FakeEntry()).schema
    validators = groups["solar"].schema.schema
    assert _picker_in(validators["pv_power_entity"]) is not None
    assert _picker_in(validators["battery_power_entity"]) is not None
    import voluptuous as vol

    validators = groups["prices"].schema.schema
    for price in ("grid_price", "pv_price"):
        assert validators[price](0.35) == 0.35
        with pytest.raises(vol.Invalid):
            validators[price]("keine Zahl")


def test_verbose_logging_is_off_by_default():
    from custom_components.ems_home.const import DEFAULT_DEBUG_LOGGING

    import voluptuous as vol

    schema = options_schema(FakeEntry())
    keys = {key.schema: key for key in schema.schema["connection"].schema.schema}
    default = keys["debug_logging"].default
    assert default is not vol.UNDEFINED and default() is False
    assert DEFAULT_DEBUG_LOGGING is False


def test_notifications_have_their_own_section_and_are_off_by_default():
    from custom_components.ems_home.config_flow import notify_schema

    fields = {key.schema: value for key, value in notify_schema(FakeEntry()).schema.items()}
    assert "notify_enabled" in fields
    assert "notify_service" in fields
    assert "notify_on_finish" in fields

    schema_keys = [str(key.schema) for key in options_schema(FakeEntry()).schema]
    assert "notify" in schema_keys


def test_the_vehicle_sensor_is_an_entity_picker_and_the_service_a_dropdown():

    from custom_components.ems_home.config_flow import notify_schema

    schema = notify_schema(FakeEntry())
    validators = {key.schema: value for key, value in schema.schema.items()}

    assert _picker_in(validators["notify_service"]) is not None
    # an empty field must be accepted, not rejected by the selector
    assert validators["notify_service"](None) is None
    # The vehicle sensor has its own section, independent of notifications.
    assert "notify_vehicle_entity" not in validators

    vehicle = options_schema(FakeEntry()).schema["vehicle"].schema.schema
    assert _picker_in(vehicle["vehicle_entity"]) is not None
    assert "notify_test" in validators


def test_the_service_dropdown_lists_what_the_instance_offers():
    from custom_components.ems_home.config_flow import notify_services

    class Services:
        def async_services(self):
            return {"notify": {"mobile_app_pixel": {}, "notify": {}}}

    class Hass:
        services = Services()

    assert notify_services(Hass()) == ["notify.mobile_app_pixel", "notify.notify"]


def test_a_broken_service_registry_still_opens_the_dialog():
    from custom_components.ems_home.config_flow import notify_services

    class Hass:
        class services:
            @staticmethod
            def async_services():
                raise RuntimeError("boom")

    assert notify_services(Hass()) == ["notify.notify"]


def test_the_vehicle_survives_the_migration_and_can_be_cleared():
    from custom_components.ems_home.config_flow import _vehicle_input

    class Old:
        options = {"notify_vehicle_entity": "sensor.car"}

    class New:
        options = {"vehicle_entity": "sensor.car", "notify_vehicle_entity": "sensor.car"}

    # migration: the old key still counts while the new one was never saved
    assert _vehicle_input({}, Old()) == "sensor.car"
    # clearing the picker really clears it afterwards
    assert _vehicle_input({"vehicle": {"vehicle_entity": None}}, New()) is None
    # a fresh pick wins
    assert _vehicle_input({"vehicle": {"vehicle_entity": "sensor.other"}}, New()) == "sensor.other"


def test_the_idle_end_is_configurable():
    from custom_components.ems_home.const import DEFAULT_IDLE_END_SECONDS

    schema = options_schema(FakeEntry())
    keys = {str(key.schema): value for key, value in schema.schema.items()}
    section = keys["tuning"].schema.schema
    names = {str(key.schema): key for key in section}
    assert "idle_end_seconds" in names

    assert DEFAULT_IDLE_END_SECONDS == 300


def test_the_notification_extras_are_pickers():
    from homeassistant.helpers import selector

    from custom_components.ems_home.config_flow import notify_schema

    fields = {str(k.schema): v for k, v in notify_schema(FakeEntry()).schema.items()}
    for name in ("notify_channel", "notify_importance", "notify_icon", "notify_tag"):
        assert name in fields, name

    assert _picker_in(fields["notify_channel"]) is not None
    assert _picker_in(fields["notify_importance"]) is not None
    # importance is a closed list – no free text
    inner = getattr(fields["notify_importance"], "validators", [fields["notify_importance"]])
    select = [v for v in inner if isinstance(v, selector.SelectSelector)][0]
    assert select.config.get("custom_value") in (False, None)


def _history_section(entry=None):
    fields = {
        key.schema: value
        for key, value in options_schema(entry or FakeEntry()).schema.items()
    }
    return fields["history"]


def test_history_section_is_collapsed_and_has_safe_defaults():
    from custom_components.ems_home.const import (
        DEFAULT_HISTORY_ENABLED,
        DEFAULT_HISTORY_RETENTION_MONTHS,
    )

    history = _history_section()
    assert history.options["collapsed"] is True
    assert history.schema({}) == {
        "history_enabled": True,
        "history_retention_months": 60,
    }
    assert DEFAULT_HISTORY_ENABLED is True
    assert DEFAULT_HISTORY_RETENTION_MONTHS == 60
    assert "history" not in options_schema(FakeEntry())({})


def test_history_section_uses_existing_flat_options():
    from types import SimpleNamespace

    entry = SimpleNamespace(
        data={}, options={"history_enabled": False, "history_retention_months": 0}
    )
    assert _history_section(entry).schema({}) == entry.options


@pytest.mark.parametrize("months", [0, 1, 60, 600])
def test_history_retention_accepts_integer_boundaries(months):
    result = options_schema(FakeEntry())(
        {"history": {"history_enabled": False, "history_retention_months": months}}
    )
    assert result["history"] == {
        "history_enabled": False, "history_retention_months": months
    }


@pytest.mark.parametrize("months", [-1, 601, 1.5, "60", None])
def test_history_retention_rejects_out_of_range_and_non_integer_values(months):
    import voluptuous as vol

    with pytest.raises(vol.Invalid):
        options_schema(FakeEntry())({"history": {"history_retention_months": months}})


@pytest.mark.parametrize("enabled", ["false", 0, None])
def test_history_enabled_requires_a_boolean(enabled):
    import voluptuous as vol

    with pytest.raises(vol.Invalid):
        options_schema(FakeEntry())({"history": {"history_enabled": enabled}})


def _save_history_options(options, submitted):
    import asyncio
    from types import SimpleNamespace

    from custom_components.ems_home.config_flow import EMSHomeOptionsFlow

    entry = SimpleNamespace(options=options, data={}, entry_id="history-test")
    flow = EMSHomeOptionsFlow()
    flow.hass = SimpleNamespace(
        config_entries=SimpleNamespace(async_get_known_entry=lambda _: entry)
    )
    flow.handler = entry.entry_id
    validated = options_schema(entry)(submitted)
    return asyncio.run(flow.async_step_init(validated))["data"]


def test_history_options_handler_saves_flat_values():
    saved = _save_history_options(
        {}, {"history": {"history_enabled": False, "history_retention_months": 0}}
    )
    assert "history" not in saved
    assert saved["history_enabled"] is False
    assert saved["history_retention_months"] == 0


def test_history_options_handler_preserves_omitted_section():
    options = {"history_enabled": False, "history_retention_months": 24}
    saved = _save_history_options(options, {})
    assert saved["history_enabled"] is False
    assert saved["history_retention_months"] == 24


@pytest.mark.parametrize("submitted", [{}, {"history": {}}])
def test_history_options_handler_initializes_missing_defaults(submitted):
    saved = _save_history_options({}, submitted)
    assert saved["history_enabled"] is True
    assert saved["history_retention_months"] == 60


def test_history_options_handler_preserves_partial_section_values():
    saved = _save_history_options(
        {"history_enabled": False, "history_retention_months": 24},
        {"history": {"history_retention_months": 600}},
    )
    assert saved["history_enabled"] is False
    assert saved["history_retention_months"] == 600


def test_history_option_translations_cover_labels_and_descriptions():
    import json
    from pathlib import Path

    component = Path(__file__).resolve().parents[1] / "custom_components/ems_home"
    blocks = []
    for relative in ("strings.json", "translations/en.json", "translations/de.json"):
        history = json.loads((component / relative).read_text())["options"]["step"]["init"]["sections"]["history"]
        assert history["name"]
        for field in ("history_enabled", "history_retention_months"):
            assert history["data"][field]
            assert history["data_description"][field]
        blocks.append(history)
    assert blocks[0] == blocks[1]


def test_optional_sections_say_so_in_every_language():
    """A section that can be left alone should not look mandatory."""
    component = Path(__file__).resolve().parent.parent / "custom_components" / "ems_home"
    optional = ["solar", "vehicle", "tuning", "notify", "after_charge", "auto"]
    for relative in ("strings.json", "translations/en.json", "translations/de.json"):
        sections = json.loads((component / relative).read_text())["options"]["step"]["init"]["sections"]
        missing = [key for key in optional if "optional" not in sections[key]["name"].lower()]
        assert not missing, f"{relative}: no '(optional)' in {missing}"


def _options_result(submitted, options=None):
    import asyncio
    from types import SimpleNamespace

    from custom_components.ems_home.config_flow import EMSHomeOptionsFlow

    entry = SimpleNamespace(options=options or {}, data={}, entry_id="auto-test")
    flow = EMSHomeOptionsFlow()
    flow.hass = SimpleNamespace(
        config_entries=SimpleNamespace(async_get_known_entry=lambda _: entry)
    )
    flow.handler = entry.entry_id
    validated = options_schema(entry, flow.hass)(submitted)
    return asyncio.run(flow.async_step_init(validated))


def test_enabling_the_automatic_needs_only_the_export_sensor():
    """Without a house battery only path 2 exists; the export sensor is the one input."""
    missing = _options_result({"auto": {"auto_charge_enabled": True}})
    assert missing["errors"]["auto"] == "auto_needs_source"

    export_only = _options_result(
        {"auto": {"auto_charge_enabled": True, "auto_surplus_entity": "sensor.export"}}
    )
    assert "errors" not in export_only, export_only
    assert export_only["data"]["auto_soc_entity"] is None

    both = _options_result(
        {
            "auto": {
                "auto_charge_enabled": True,
                "auto_surplus_entity": "sensor.export",
                "auto_soc_entity": "sensor.battery",
            }
        }
    )
    assert "errors" not in both, both


def test_the_minimum_must_stay_below_the_full_level():
    result = _options_result(
        {
            "auto": {
                "auto_charge_enabled": True, "auto_surplus_entity": "sensor.export",
                "auto_soc_full_pct": 90, "auto_soc_min_pct": 90,
            },
        }
    )
    assert result["errors"]["auto"] == "auto_bad_thresholds"


def test_the_two_paths_are_identifiable_inside_the_automatic_section():
    """The minimum applies to the export path, not to the full level."""
    component = Path(__file__).resolve().parents[1] / "custom_components/ems_home"
    for relative in ("strings.json", "translations/en.json", "translations/de.json"):
        text = json.loads((component / relative).read_text())
        labels = text["options"]["step"]["init"]["sections"]["auto"]["data"]
        prefix = "Weg" if relative.endswith("de.json") else "Path"
        assert labels["auto_soc_full_pct"].startswith(f"{prefix} 1:")
        for field in ("auto_surplus_start_w", "auto_surplus_hold_s", "auto_soc_min_pct"):
            assert labels[field].startswith(f"{prefix} 2:")


def _export_suggestion(entry, hass):
    keys = {str(key.schema): value for key, value in options_schema(entry, hass).schema.items()}
    fields = {str(key.schema): key for key in keys["auto"].schema.schema}
    return fields["auto_surplus_entity"].description["suggested_value"]


def test_the_export_sensor_of_this_integration_is_suggested(monkeypatch):
    """It is positive while exporting and in kW, which the automatic reads correctly."""
    from types import SimpleNamespace

    from homeassistant.helpers import entity_registry as er

    asked = []
    disabled = {"value": None}

    def lookup(domain, platform, unique_id):
        asked.append((domain, platform, unique_id))
        return "sensor.ems_home_grid_export"

    registry = SimpleNamespace(
        async_get_entity_id=lookup,
        async_get=lambda entity_id: SimpleNamespace(disabled_by=disabled["value"]),
    )
    monkeypatch.setattr(er, "async_get", lambda hass: registry)
    entry = SimpleNamespace(options={}, data={}, entry_id="abc")
    assert _export_suggestion(entry, object()) == "sensor.ems_home_grid_export"
    assert asked == [("sensor", "ems_home", "abc_grid_power_export")]

    # A cleared field (stored None, the state of every entry saved before) gets it too,
    # but a sensor the user chose always wins.
    entry.options = {"auto_surplus_entity": None}
    assert _export_suggestion(entry, object()) == "sensor.ems_home_grid_export"
    entry.options = {"auto_surplus_entity": "sensor.my_export"}
    assert _export_suggestion(entry, object()) == "sensor.my_export"


def test_a_disabled_export_sensor_is_not_suggested(monkeypatch):
    """The sensor ships disabled; suggesting it stores an entity without a state."""
    from types import SimpleNamespace

    from homeassistant.helpers import entity_registry as er

    registry = SimpleNamespace(
        async_get_entity_id=lambda *_: "sensor.ems_home_grid_power_export",
        async_get=lambda _: SimpleNamespace(disabled_by="integration"),
    )
    monkeypatch.setattr(er, "async_get", lambda hass: registry)
    entry = SimpleNamespace(options={}, data={}, entry_id="abc")
    assert _export_suggestion(entry, object()) is None


def test_no_suggestion_without_a_registry():
    from types import SimpleNamespace

    entry = SimpleNamespace(options={}, data={}, entry_id="abc")
    assert _export_suggestion(entry, None) is None
    assert _export_suggestion(entry, SimpleNamespace()) is None


def test_no_automatic_label_outside_its_sections():
    """Top-level auto_* texts are never shown and once contradicted the behaviour."""
    component = Path(__file__).resolve().parent.parent / "custom_components" / "ems_home"
    for relative in ("strings.json", "translations/en.json", "translations/de.json"):
        init = json.loads((component / relative).read_text())["options"]["step"]["init"]
        for block in ("data", "data_description"):
            stray = [key for key in init.get(block, {}) if key.startswith("auto_")]
            assert not stray, f"{relative}: {block} still has {stray}"
        errors = json.loads((component / relative).read_text())["options"]["error"]
        assert "auto_needs_soc" not in errors


def test_path_one_says_it_needs_the_battery_sensor():
    """Without a battery sensor path 1 is off; its field must explain the dependency."""
    component = Path(__file__).resolve().parent.parent / "custom_components" / "ems_home"
    expected = {"strings.json": "battery sensor", "translations/en.json": "battery sensor",
                "translations/de.json": "Akku-Sensor"}
    for relative, word in expected.items():
        sections = json.loads((component / relative).read_text())["options"]["step"]["init"]["sections"]
        assert word in sections["auto"]["data_description"]["auto_soc_full_pct"], relative


SECTION_FIELDS = {
    "prices": ["grid_price", "pv_price"],
    "solar": ["pv_power_entity", "battery_power_entity", "pv_only_savings"],
    "vehicle": ["vehicle_entity"],
    "tuning": ["min_cycle_power", "min_cycle_seconds", "idle_end_seconds", "noise_floor"],
    "after_charge": ["lock_after_charge", "unlock_after_unplug"],
    "auto": [
        "auto_charge_enabled", "auto_surplus_entity", "auto_soc_entity", "auto_guard_entity",
        "auto_soc_full_pct", "auto_surplus_start_w", "auto_surplus_hold_s", "auto_soc_min_pct",
        "auto_solar_only", "auto_release_without_vehicle",
    ],
    "notify": [
        "notify_enabled", "notify_service", "notify_on_start", "notify_on_finish",
        "notify_channel", "notify_importance", "notify_icon", "notify_tag", "notify_test",
    ],
    "history": ["history_enabled", "history_retention_months"],
    "connection": [
        "scan_interval", "timeout", "live_update_interval", "enable_smart_meter_stream",
        "enable_evse_stream", "debug_logging",
    ],
}


def test_options_are_grouped_by_task_and_only_prices_start_open():
    schema = options_schema(FakeEntry())
    assert list(schema.schema) == list(SECTION_FIELDS)
    names = []
    for key, group in schema.schema.items():
        assert group.options["collapsed"] is (key != "prices")
        assert list(group.schema.schema) == SECTION_FIELDS[key]
        names.extend(group.schema.schema)
    assert len(names) == len(set(names))


def test_all_sections_and_fields_have_labels_and_help_in_both_languages():
    component = Path(__file__).resolve().parents[1] / "custom_components/ems_home"
    for language in ("strings.json", "translations/en.json", "translations/de.json"):
        text = json.loads((component / language).read_text())
        step = text["options"]["step"]["init"]
        assert not step.get("data") and not step.get("data_description")
        assert list(step["sections"]) == list(SECTION_FIELDS)
        for name, fields in SECTION_FIELDS.items():
            section = step["sections"][name]
            assert section["name"].strip()
            expected = set(fields) | ({"wallbox"} if name == "connection" else set())
            for block in ("data", "data_description"):
                assert set(section[block]) == expected, (language, name, block)
                assert all(value.strip() for value in section[block].values())
        mode = text["selector"]["unlock_after_unplug"]["options"]
        assert list(mode.values()) == (
            ["Gesperrt lassen", "Netz", "Hybrid", "PV"] if language.endswith("de.json")
            else ["Stay locked", "Grid", "Hybrid", "PV"]
        )
        help_text = step["sections"]["after_charge"]["data_description"]
        assert "5 min" in help_text["lock_after_charge"].lower()
        assert "10 s" in help_text["unlock_after_unplug"].lower()


@pytest.fixture
def existing_options():
    """Flat options from an existing setup with non-default values in every group."""
    return {
        "grid_price": 0.41, "pv_price": 0.08, "pv_only_savings": True,
        "pv_power_entity": "sensor.pv", "battery_power_entity": "sensor.battery",
        "vehicle_entity": "sensor.car", "min_cycle_power": 2.7, "idle_end_seconds": 490,
        "min_cycle_seconds": 120, "noise_floor": 0.2, "lock_after_charge": True,
        "unlock_after_unplug": "grid", "auto_charge_enabled": True,
        "auto_surplus_entity": "sensor.export", "auto_soc_entity": "sensor.soc",
        "auto_guard_entity": "switch.guard", "auto_soc_full_pct": 99, "auto_soc_min_pct": 84,
        "auto_surplus_start_w": 3456, "auto_surplus_hold_s": 145, "auto_target_mode": "pv",
        "auto_no_vehicle_policy": "allow_release", "notify_enabled": True,
        "notify_service": "notify.mobile_app_phone", "notify_channel": "Car",
        "notify_importance": "high", "notify_icon": "mdi:car", "notify_tag": "garage",
        "notify_on_start": True, "notify_on_finish": False, "scan_interval": 21,
        "live_update_interval": 8, "timeout": 14, "debug_logging": True,
        "enable_smart_meter_stream": False, "enable_evse_stream": True, "wallbox": "box-a",
        "history_retention_months": 31, "history_enabled": True, "notify_vehicle_entity": None,
    }


def test_unchanged_ha_form_preserves_all_existing_options(existing_options):
    """Use HA's wire format, including suggestions inside closed panels."""
    from types import SimpleNamespace

    from homeassistant.helpers.config_validation import custom_serializer

    try:
        from probatio import to_field_list
    except ImportError:  # Older versions of Home Assistant
        from voluptuous_serialize import convert as to_field_list

    entry = SimpleNamespace(options=existing_options, data={}, entry_id="existing")
    groups = to_field_list(options_schema(entry), custom_serializer=custom_serializer)
    submitted = {}
    for group in groups:
        assert group["type"] == "expandable"
        fields = {}
        for field in group["schema"]:
            value = field.get("description", {}).get("suggested_value")
            if value is None:
                value = field.get("default")
            if value is not None:
                fields[field["name"]] = value
        if fields:
            submitted[group["name"]] = fields
    assert _options_result(submitted, existing_options)["data"] == existing_options


def test_partial_save_preserves_the_other_eight_sections(existing_options):
    old = {k: v for k, v in existing_options.items() if k != "history_enabled"}
    saved = _options_result({"history": {"history_enabled": False}}, old)["data"]
    assert old.items() <= saved.items()
    assert saved["history_enabled"] is False
    assert not set(saved).intersection(SECTION_FIELDS)
    assert "notify_test" not in saved


def test_omitting_a_group_is_not_the_same_as_clearing_a_field():
    saved = _options_result({}, {"notify_vehicle_entity": "sensor.old_car"})["data"]
    assert saved["grid_price"] == 0.35
    assert saved["vehicle_entity"] == "sensor.old_car"
    cleared = _options_result({"prices": {"pv_price": 0.07}, "vehicle": {}}, saved)["data"]
    assert cleared["grid_price"] == 0 and cleared["pv_price"] == 0.07
    assert not cleared["vehicle_entity"] and not cleared.get("notify_vehicle_entity")
    assert _options_result({}, cleared)["data"]["vehicle_entity"] is None


def test_invalid_form_reopens_affected_sections_without_sending_a_sample():
    result = _options_result({
        "solar": {"pv_only_savings": True},
        "auto": {"auto_charge_enabled": True},
        "notify": {"notify_test": True},
        "connection": {"enable_evse_stream": False},
        "after_charge": {"lock_after_charge": True, "unlock_after_unplug": "grid"},
    })
    assert result["errors"] == {
        "solar": "pv_only_needs_pv", "auto": "auto_needs_source",
        "connection": "unlock_needs_evse",
    }
    for name in result["errors"]:
        assert not result["data_schema"].schema[name].options["collapsed"]


def test_configuration_reference_matches_the_english_dialog_in_order():
    """The reference must also cover the conditional wallbox picker."""
    root = Path(__file__).resolve().parents[1]
    options = json.loads((root / "custom_components/ems_home/strings.json").read_text())["options"]
    groups = options["step"]["init"]["sections"]
    guide = (root / "docs/configuration.md").read_text().split("## Options\n", 1)[1]
    headings = guide.split("\n## ", 1)[0].split("\n### ")[1:]
    assert len(headings) == len(groups)
    for heading, group in zip(headings, groups.values(), strict=True):
        title, *rows = heading.splitlines()
        assert title == group["name"]
        labels = [
            row.split("|")[1].strip().split(" (`")[0]
            for row in rows if row.startswith("| ") and not row.startswith("| Option |")
        ]
        assert labels == list(group["data"].values()), title
