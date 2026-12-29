# Configuration

[Documentation](README.md) · [Guide](GUIDE.md)

[![Add Integration][add-integration-badge]][add-integration] or **Settings → Devices & Services → Add Integration → ABL eMS Home**.

| Option | Description | Default |
|---|---|---|
| **Host** | IP address or hostname (e.g. `ems-home-12345678`) | – |
| **Password** | Password from the rating plate (user is always `admin`) | – |
| **Port** | HTTP port | `80` |
| **Poll interval** | Seconds between HTTP polls | `20` |
| **Request timeout** | Seconds per HTTP request | `10` |

After setup, **Configure** covers the sensors, tariffs, automatic release and history.
**Reconfigure** covers host, port and password; it is the dialog to use after a device
address change or a password change.

## Options

All of these live under **Configure**. The collapsed sections (*Charging
detection*, *Notifications*, *After charging*, *Charging history*) keep the dialog short.

**Connection**

| Option | Meaning | Default |
|---|---|---|
| Poll interval | Seconds between HTTP polls (the streams carry the live values), 3–600 | `20` |
| Request timeout | Seconds per HTTP request, 3–60 | `10` |
| Live update interval | Seconds between updates of the live values (grid power, meter reading, wallbox), 1–60. Every change is a row in the recorder database: `1` makes the card react faster and the database grow five times as fast. Plug-in, unplug and status changes always go out at once | `5` |
| Smart-meter stream | Live push from the meter – off leaves only the poll | on |
| Wallbox stream | Live push from the wallbox – off leaves only the poll | on |
| Wallbox | Only shown when several wallboxes are connected to the eMS Home: the box the wallbox entities and the charge detection follow. *Automatic* takes the first box that reports a serial number. See [More than one wallbox](troubleshooting.md#more-than-one-wallbox) | Automatic |
| Verbose logging (debug) | DEBUG level plus a stream summary on every third poll that succeeds (about once a minute at the default 20 s interval) (up/down, frames, reconnects, age of the last frame). Also stores the stream counters on the two live stream sensors and the wallbox's own session time on the charging energy sensor, which writes to the database every few seconds. Switch it off again after troubleshooting. | off |

**Tariffs**

| Option | Meaning | Default |
|---|---|---|
| Grid price | €/kWh for grid energy. **Empty the field to switch the cost calculation off** | `0,35` |
| Value of own PV | €/kWh for your own solar energy (feed-in tariff or opportunity cost). `0` = free | `0` |

**Optional sensors** – all of them are optional; without them the integration still works

| Option | What it is used for |
|---|---|
| PV production | `sensor.solar_power_total_w` – makes the grid/PV split of a charge more accurate |
| Battery discharge | `sensor.battery_discharge_power_w` (positive while discharging) – counts as own generation, like PV, unless the switch below is on |
| Count only direct solar power as savings | A switch, off by default. On: only what the PV sensor reports counts as solar energy, the house battery is priced like grid energy. Needs the PV sensor ([details](card.md#direct-solar-only)) |
| Vehicle | `sensor.aktuelles_ladefahrzeug` – the car's name appears on the card (finished banner) and in notifications, and each charge is filed under it in the history |

**Several cars.** With a name per charge, the [card per car](history.md#cost-per-car)
compares their cost and energy. The vehicle sensor is yours to build, typically a template. A finished
charge is filed under the car that drew most of its energy, read sample by sample while
it charged. A sensor that names the wrong car for a few seconds at plug-in or unplug
does no harm. Car data usually lags the wallbox by 10–30 s, so this happens.

If only one car reports data, name the other by elimination. Use the reporting car's
location, so that it does not count while it charges somewhere else:

```yaml
template:
  - sensor:
      - name: Current charging vehicle
        state: >
          {% set plugged = is_state('binary_sensor.ems_home_ev_plugged', 'on') %}
          {% set car_a = states('sensor.car_a_charging_status') %}
          {% if not plugged or car_a in ['unknown', 'unavailable'] %}
            {{ this.state }}
          {% elif car_a != 'unplugged' and is_state('device_tracker.car_a', 'home') %}
            Car A
          {% else %}
            Car B
          {% endif %}
```

Replace `'unplugged'` with whatever your car integration reports for "no cable", and
`binary_sensor.ems_home_ev_plugged` with your *EV plugged* entity. Keeping `this.state`
while nothing is plugged in leaves the last name on the card.

**Charging detection** (collapsed) – what counts as a charge and when it is over

| Option | Meaning | Default |
|---|---|---|
| Minimum power | The wallbox reports brief 0,1–0,3 kW samples while plugged; a new charge only starts above this | `1,0 kW` |
| Minimum duration | … and it must hold for this long, so a short impulse is not a charge | `60 s` |
| End of a charge | No flow for this long ends the session – also when the car stays plugged in (full battery) | `300 s` |
| Noise floor | Below this nothing is counted, neither energy nor cost | `0,35 kW` |

**Notifications** (collapsed, see [Notifications and automations](notifications.md))

| Option | Meaning | Default |
|---|---|---|
| Send a notification | Master switch – use either this or your own automation, not both | off |
| Notify service | **dropdown** of every notify service the instance offers (e.g. `notify.mobile_app_pixel`) | first one |
| Category / channel (Android) | `channel` – e.g. `Auto` or `Solar`. Afterwards that channel can be muted on the phone on its own | `eMS Home` |
| Importance (Android) | `importance` – `min`, `low`, `default`, `high`, `max` | `default` |
| Icon | `notification_icon`, e.g. `mdi:ev-station` | `mdi:ev-station` |
| Group (tag) | `tag` – messages with the same tag replace each other instead of stacking | `ems_home_charge` |
| **Send a test notification now** | tick it and save: a sample message with the last session's values goes to that service immediately. Nothing is written to the device. | off |
| … when a charge starts | short message with mode and price | off |
| … when a charge ends | cost, energy, duration, grid/PV share | on |

<a id="after-charging"></a>
**After charging** (collapsed) – lock the wallbox, and unlock it when the car leaves

| Option | Meaning | Default |
|---|---|---|
| Lock the wallbox when a charge ends (`lock_after_charge`) | Switches the mode to *Locked* when a confirmed charge ends, never at the start. Works without notifications | off |
| Unlock it again when the car is unplugged (`unlock_after_unplug`) | *No, stay locked*, or the mode the wallbox switches to: *Hybrid*, *PV* or *Grid*. Needs the wallbox stream | No, stay locked |

With both set, a full car cannot start drawing power again, and the next car finds the
wallbox ready:

- The wallbox is unlocked about ten seconds after the cable is out of the car. The wait
  filters single wrong readings; a car that is plugged in again within that time finds the
  wallbox still locked.
- Only the lock that was set after a charge is lifted. If you, an automation or the
  automatic release locked the wallbox, it stays locked.
- If the car is unplugged while it is still charging, the wallbox is not locked. It
  switches to the chosen mode about a minute later, once the charge counts as finished.
- A restart of Home Assistant in between does not matter. If the wallbox does not accept
  the change, it is tried again every minute.

**Charging history** (collapsed, see [Charging history](history.md))

| Option | Meaning | Default |
|---|---|---|
| Enable charging history (`history_enabled`) | Record completed charges locally; disabled periods are not backfilled | on |
| Keep individual charging sessions (`history_retention_months`) | Integer months, 0–600; `0` = unlimited. Older details become monthly archive totals | `60` |

## Automatic charge release (optional)

The integration can hold the wallbox in `lock` until the house battery no longer
needs the surplus, then release the charge **once**. It does not regulate the
current afterwards: the wallbox keeps doing that, the integration only watches.

Everything is configured under **Configure → Automatic charge release**, next to
the other options. It stays off until you enable it; nothing is created and
nothing changes for an existing installation.

The release has two paths, and one of them is enough:

- **Path 1, house battery charged:** the battery is at least at the path-1 level.
- **Path 2, enough export:** the export is at least the threshold for the required
  duration, without interruption, **and** the battery is above the path-2 minimum.

The minimum belongs to path 2 only. The path-1 level always has to be higher, so a
battery at the path-1 level is above the minimum anyway. Without a house battery,
leave the battery sensor empty: then path 1 does not exist and path 2 has no battery
condition.

The dialog follows that structure: the sensors, then **Path 1: house battery charged – only with a battery sensor**,
**Path 2: enough export** and **Release behaviour**.

| Option | Meaning | Default |
|---|---|---|
| Set up the automatic release | Adds the switch, the state sensor and the problem sensor. Enables the feature; nothing happens until you switch the automatic on. | off |
| Grid export power (sensor) | What flows into the grid, positive while exporting, `W` or `kW` as the sensor reports it. This integration's own *Grid power export* sensor fits; it ships disabled, so enable it under the device's entities first, then the dialog suggests it. A grid sensor that reports export as a negative value never releases. | – |
| House battery level (sensor, optional) | State of charge in `%`, the house battery, not the car. Empty = no house battery, only path 2 without its battery condition | – |
| External control takes priority | While this entity is on, unknown, unavailable or missing, nothing is written | – |
| **Path 1:** release when the house battery is at least | From exactly this value on, without waiting for export. The export sensor must still report a value. `100` waits for a completely full battery | `90 %` |
| **Path 2:** export at least | This value or more, always in W | `4000 W` |
| **Path 2:** … without interruption for | A dip, a missing value or a car unplugged for more than a minute restarts the wait. `0 s` releases on the first reading | `120 s` |
| **Path 2:** … while the house battery is above | Strictly above: at or below this the export does not count and the wait restarts. Not checked after the release | `50 %` |
| Charge with solar power only | On writes `pv` after the release, off writes `hybrid` | off (`hybrid`) |
| Release even without a vehicle | On uses the order up without a car | off (`wait`) |

How it behaves:

1. **Switch it on** (the **Automatic** button in the card, or the switch): the
   wallbox goes to `lock`, and the conditions are checked
   from that moment on (the current readings count, no need to wait for the next
   threshold crossing).
2. The release happens as soon as one path holds: the battery reached the path-1
   level, or the export stayed at or above the threshold for the required duration
   while the battery was above the path-2 minimum.
3. The order is used up: the switch goes off, the card shows `released`, then
   `charging`. After the charge ends it stays off; it never switches itself on
   again.
4. **Switching it off** gives normal charging back (`hybrid`) and never stops a
   running charge. Switching it on while a charge runs does stop it, because it
   locks the wallbox.

Unknown data never releases: a missing battery level (when a battery sensor is
configured), a missing export value or a missing plug state shows `Data missing`
instead of guessing. This holds for both paths, so a charged house battery does not
release while the export sensor is down.

A raw wallbox status that the protocol reports as "no car" (0, 20, 21, 99) counts as
unplugged and shows `No vehicle`, not as unknown. An unplugged car keeps the
automatic on (`No vehicle`) unless **Release even without a vehicle** is on.

A car that was plugged in and then reads unplugged for less than a minute still counts
as plugged for the wait: one bad frame neither shows `No vehicle` nor restarts the
export wait. Nothing is released in that minute, though; if the rule holds then, the
state shows `No vehicle` until the car reads plugged again. After a minute the car
counts as gone, and the export wait starts again once it is back, because a dip in
between would have gone unseen. A car that was never seen plugged in since Home
Assistant started counts as absent at once.

Changing a threshold in the options applies immediately, without reloading the
integration; the switch and the sensors keep running. `0 s` as duration releases
on the first sample. The path-1 level accepts 20 to 100. Both path 1 and the export
threshold count from exactly their value; a stored 98 or 99 releases at exactly that
value.

<img src="auto-card.png" width="420" alt="The Automatic button above the mode bar">

In the card the automatic is a button on top of the mode bar, right above
**Locked**, because switching it on is what locks the wallbox. Off, the text
beside it says what it would do in short (`House battery at least 90 % or export at
least 4,000 W (for 120 s + battery > 50 %)`, or only the export part without a battery
sensor; the tooltip has the full sentence); on, it says what it waits for (`Waiting for surplus ·
320 W to go`, then a countdown). While it holds the lock, the header reads
**Automatic** instead of a bare **Locked**, and the Locked segment takes the
button's violet. Once it has released, a green status chip replaces the button:
the order is used up, so there is nothing left to switch.

Switching it on while the car is charging would stop that charge, so the first tap
only warns (`Tap again: this stops the running charge`) and a second tap within a
few seconds does it. A state the card cannot read is shown as unknown and the
button is disabled, never as "off".

`show_automatic: false` hides the button. The older names `show_auto_charge` and
`show_auto` still work and are replaced by `show_automatic` the next time the
card is saved in the editor.

Migration from an automation of your own: disable the old automation first
(`automation.turn_off` with `stop_actions`), because a guard that is on makes the
automatic refuse to arm. Then switch the automatic on once and watch the states for a
day before you remove the old helpers. Keep the guard entity for the opposite case,
another controller that should win while it is active. Do not let
both write the mode.

[add-integration]: https://my.home-assistant.io/redirect/config_flow_start?domain=ems_home
[add-integration-badge]: https://my.home-assistant.io/badges/config_flow_start.svg
