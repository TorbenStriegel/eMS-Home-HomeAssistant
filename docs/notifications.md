# Notifications and automations

[Documentation](README.md) · [Guide](GUIDE.md)

Two ways, both fed by the same data. **Use one of them** – enabling both means two
messages per charge.

## Events (recommended)

The integration fires two events, always:

| Event | When | Data |
|---|---|---|
| `ems_home_charging_started` | a charge is confirmed (1,0 kW for 1 min) | `mode` (raw), `mode_label` (translated), `price_per_kwh`, `vehicle` |
| `ems_home_charging_finished` | the cycle ended (car gone and nothing flows, or idle timeout while still plugged in) | `energy_kwh`, `energy_grid_kwh`, `energy_pv_kwh`, `duration_min`, `cost`, `saved`, `mode`, `mode_label`, `vehicle`, `ended_at` |

The data carries the whole cycle, so the automation does not depend on sensors that
may already be reset by the next charge. `mode` is the raw firmware value
(`grid`), `mode_label` the same thing in the Home Assistant language (`Netz`). A ready-made automation:

```yaml
alias: Ladevorgang Benachrichtigung
triggers:
  - trigger: event
    event_type: ems_home_charging_started
    id: start
  - trigger: event
    event_type: ems_home_charging_finished
    id: ende
variables:
  auto: "{{ trigger.event.data.vehicle | default('', true) or 'Fahrzeug' }}"
  kosten: "{{ '%.2f' | format(trigger.event.data.cost | default(0, true) | float(0)) | replace('.', ',') }}"
actions:
  - choose:
      - conditions: [{ condition: trigger, id: start }]
        sequence:
          - action: notify.notify
            data:
              title: "🚗🔋 {{ auto }} – Ladevorgang gestartet ⚡"
              message: "Modus: {{ trigger.event.data.mode_label | default(trigger.event.data.mode) }}"
      - conditions: [{ condition: trigger, id: ende }]
        sequence:
          - action: notify.notify
            data:
              title: "🚗🔋 {{ auto }} – Ladevorgang abgeschlossen ✅"
              message: |-
                💶 Ladekosten: {{ kosten }} €
                ⚡ Geladen: {{ '%.1f' | format(trigger.event.data.energy_kwh | default(0, true) | float(0)) | replace('.', ',') }} kWh
mode: queued
```

Set `mode: queued`, not `single` – a slow push must not drop the next event.

## Built-in notification

Under **Configure → Notifications** (collapsed) the integration can send the same
message itself:

| Option | Meaning |
|---|---|
| **Send a notification** | Master switch, default **off** |
| **Notify service** | e.g. `notify.mobile_app_pixel` (see *Developer tools → Actions*) |
| **… when a charge starts** | short message with mode and price |
| **… when a charge ends** | cost, energy, duration, grid/PV share |
| **Vehicle sensor** | optional, its name appears in the title |
| **Lock the wallbox when a charge ends** | optional, default **off** – switches the mode to `lock` only when a confirmed charge ends, never at start; works even when notifications are disabled |

German and English messages follow the Home Assistant language.

**Locking after a charge** is off by default, because it blocks the wallbox for the
next driver until somebody unlocks it. When it is on, the integration writes the mode
`lock` as the cycle ends, also if no message is sent. A failing write is logged and
changes nothing else: the figures of the charge are already stored at that point.

The four Android extras are optional and use pickers, not free text: the channel is a
dropdown with common names (a new one can still be typed), importance is a fixed list,
the icon comes from the icon picker. iOS ignores `channel`/`importance` and uses the
app's own settings. The title carries
the car's name, the body shows cost with the counterfactual, energy, duration
(`3 h 15 min`) and the grid/PV share.

> **Events or built-in notification – one of them.** The built-in message covers what
> the ready-made automation sends, including Android `channel`, importance, icon and
> `tag` (so the message replaces the previous one instead of stacking). Use an
> automation when you need several recipients, your own wording, or conditions.

## Testing it without a charge

Two helper services, neither touches the wallbox:

| Service | What it does |
|---|---|
| `ems_home.test_notification` | fires the event (and sends the message if a notify service is set) with sample or stored values |
| `ems_home.set_last_session` | writes a made-up finished session into the stored cycle, so the **sensors and the card** show those numbers until a real charge starts |

```yaml
action: ems_home.set_last_session
data:
  energy_kwh: 12.4
  energy_grid_kwh: 5.1
  energy_pv_kwh: 7.3
  duration_min: 195
  cost: 1.78
```

```yaml
action: ems_home.test_notification
data:
  kind: finish      # or: start
  send: true        # false = only fire the event, for testing your own automation
```

It fires the same event your automation listens to – with `test: true` in the data,
so you can filter it out if you want – and, when a notify service is configured,
sends the message as well. Nothing is written to the wallbox and the sensors are
left untouched. Without a finished session it falls back to sample values
(12,4 kWh, 5,1 kWh grid, 7,3 kWh PV, 48 min, 1,78 €).

## Entities

Everything the card shows is also available as entities, so a push message can
report the result of a charge. First set the tariffs once under
**Settings → Devices & Services → ABL eMS Home → Configure** (`grid_price`,
`pv_price`). The default is **0,35 €/kWh**, so the cost sensors work without any
configuration; set `0` to disable them.

Entity ids are prefixed with the device name (`sensor.<device>_…`), so yours
will differ – look them up under *Developer tools → States*. The table names the
translated name suffixes used for newly created entities (existing IDs stay unchanged):

| Entity (English) | German | Unit |
|---|---|---|
| `sensor.<device>_last_charge_energy` | `sensor.<device>_ladeenergie_letzter_ladevorgang` | kWh |
| `sensor.<device>_last_charge_energy_grid` | `sensor.<device>_ladeenergie_netz_letzter_ladevorgang` | kWh |
| `sensor.<device>_last_charge_energy_solar` | `sensor.<device>_ladeenergie_pv_letzter_ladevorgang` | kWh |
| `sensor.<device>_last_charge_cost` | `sensor.<device>_ladekosten_letzter_ladevorgang` | EUR |
| `sensor.<device>_last_charge_savings` | `sensor.<device>_ersparnis_letzter_ladevorgang` | EUR |

**Short top-ups are ignored.** The wallbox reports single samples of 0,11–0,27 kW
every few minutes while a car is plugged in, which is not charging. A session
therefore only counts when the car draws at least **1,0 kW for one minute** –
shorter or weaker impulses neither start a cycle nor reset the figures. All three
values are adjustable under *Configure → Charging detection* (collapsed by default,
1,0 kW / 60 s / 0,35 kW).

The duration sensor reports the time the car **actually charged**, not the time it
stayed plugged in – and it stops when the charge stops.

The values describe the cycle that is running – or the last one that finished.
They update with every poll, **keep their value when the car is unplugged** and
only start over when a new charging session actually begins; a Home Assistant
restart does not reset them either. The finished cycle is additionally kept as `last_*` attributes on the session
energy sensor (`last_energy_kwh`, `last_cost`, `last_duration_min`,
`last_ended_at`, …), so a delayed notification still has the numbers.



The session sensors still expose the finished cycle as `last_*` attributes, which
is handy for a delayed message:

Replace `sensor.example_last_charge_energy` with your actual entity ID:

```yaml
message: >-
  Last charge: {{ state_attr('sensor.example_last_charge_energy', 'last_energy_kwh') }} kWh,
  {{ state_attr('sensor.example_last_charge_energy', 'last_cost') }} €
```
