# Configuration and options

<a id="configuration"></a>

[Documentation](README.md) · [Guide](GUIDE.md)

[![Add Integration][add-integration-badge]][add-integration] or **Settings → Devices & Services → Add Integration → ABL eMS Home**.

| Option | Description | Default |
|---|---|---|
| **Host** | IP address or hostname (e.g. `ems-home-12345678`) | - |
| **Password** | Password from the rating plate (user is always `admin`) | - |
| **Port** | HTTP port | `80` |
| **Poll interval** | Seconds between HTTP polls | `20` |
| **Request timeout** | Seconds per HTTP request | `10` |

After setup, **Configure** holds the options below. **Reconfigure** changes host,
port and password; use it after a device address or password change.

## Options

Check **Electricity prices and costs** first. The other eight sections are
collapsed. Charging detection works with the defaults and history is on by
default. You do not need to set up notifications or automatic charging.

- **Ready for the next car?** Under [After charging](#after-charging), enable
  automatic locking and select the mode to use after unplugging, such as **Grid**.
- **Wait for solar power before charging?** Set up [automatic charge release](#automatic-charge-release-optional).
  You can use both features together. One controls the start, the other the end.

### Electricity prices and costs

| Option | Meaning | Default |
|---|---|---|
| Grid price (€/kWh) | Price of grid energy. Clear the field to turn off grid-based cost and savings calculation | `0.35` |
| Value of your own solar power (€/kWh) | Feed-in tariff or opportunity cost of your solar energy; `0` means free | `0` |

### Solar power and home battery (optional)

| Option | Meaning | Default |
|---|---|---|
| PV production | Solar production in W or kW, e.g. `sensor.solar_power_total_w`; improves the grid/PV split | none |
| Home battery discharge | Battery power in W or kW, positive while discharging; negative values are ignored. Counts as own generation like PV unless the next switch is on | none |
| Count only direct solar power as savings | Counts only the PV sensor's power as solar; everything else, including battery discharge, is priced like grid energy. Needs a PV sensor. Stored charges stay unchanged ([details](card.md#direct-solar-only)) | off |

These are power sensors for the energy split. The optional battery **level** sensor
for automatic release is a separate setting in that feature's section.

### Vehicle identification (optional)

| Option | Meaning | Default |
|---|---|---|
| Vehicle name sensor | A sensor whose state is the car's name, e.g. `sensor.current_charging_vehicle`. Used by the card, notifications and history | none |

Each completed charge is assigned to the car that drew most of its energy. See
[Several cars](#several-cars) for a template example.

### Charging detection (optional settings)

| Option | Meaning | Default |
|---|---|---|
| Minimum power to start a session (kW) | A new charge must reach at least this power; brief standby samples do not qualify | `1.0` |
| Minimum time at starting power (seconds) | The minimum power must hold for this long | `60` |
| Idle time before a session ends (seconds) | No flow for this long ends a confirmed session, even while the car stays plugged in | `300` |
| Standby threshold (kW) | Power at or below this counts as no flow; neither energy nor charging time is accumulated | `0.35` |

### After charging (optional)

<a id="after-charging"></a>

| Option | Meaning | Default |
|---|---|---|
| Automatically lock the wallbox after charging (`lock_after_charge`) | Switches to `lock` when a confirmed session ends, not when it starts. Works without notifications | off |
| Charge mode after unplugging (`unlock_after_unplug`) | **Stay locked**, **Grid**, **Hybrid** or **PV**. With the switch above on, a charging mode releases only the lock set after a charge. Needs the wallbox live stream | Stay locked |

While the car stays plugged in, the end-of-charge lock stays in place. With a
charging mode selected, unplugging for about **10 seconds** releases that lock.
If you reconnect sooner, the lock stays in place.
A manual lock, an automation's lock or an automatic-release hold is not released.
This changes the charging mode, not the physical cable latch. See
[After-charging timing and checks](#after-charging-timing-and-checks).

<a id="automatic-charge-release-optional"></a>

### Automatic charge release for surplus solar (optional)

**Arming Automatic locks the wallbox and stops a running charge.** Enabling
**Set up automatic charge release** only creates its switch and two sensors; it does
not arm an order. Switching off a waiting order normally returns to `hybrid` and
does not stop a running charge.

All settings are in this **one section**, in the order shown below. Path 1 and
Path 2 are prefixes on individual thresholds, not separate groups.

| Option | Meaning | Default |
|---|---|---|
| Set up automatic charge release | Enables the feature; use the **Automatic** button or switch to arm one order | off |
| Grid export power | Positive while exporting, in W or kW. Not PV production or a signed grid sensor with negative export. The integration's *Grid power export* fits; enable that entity first so the dialog can suggest it | none |
| Home battery level (optional) | House battery state of charge in %, not the car. Empty: only Path 2, without a battery condition | none |
| External control takes priority (optional) | An optional guard: while on, unknown, unavailable or missing, it blocks automatic mode writes | none |
| Path 1: home battery at least (%) | Alternative to the export condition; releases from exactly this level without an export hold. The export sensor must still report a value. Range 20-100; `100` waits for a full battery | `90` |
| Path 2: export at least (W) | This value or more, always in watts, even if the sensor reports kW | `4000` |
| Path 2: continuous export (seconds) | Continuous export hold; `0` releases on the first qualifying reading | `120` |
| Path 2: home battery above (%) | Strict minimum during the armed wait: at or below it, the export timer resets. No effect without a battery sensor; not checked after release | `50` |
| Use solar power only after release | On selects `pv`; off selects `hybrid` | off |
| Allow release without a car connected | Allows the order to be consumed before a car arrives | off |

One path is enough. The Path 1 level must be higher than the Path 2 minimum, so
the minimum cannot limit Path 1. Release happens **once**; the wallbox then
regulates the current, and the automatic does not re-arm itself or lock again
when export falls. **After charging** is independent and can set a new lock when
the session ends. See [Using the automatic release](#using-the-automatic-release)
or the [guide](GUIDE.md#4-the-automatic-release) for the walkthrough.

### Notifications (optional)

| Option | Meaning | Default |
|---|---|---|
| Send notifications | Master switch; use this or your own event automation, not both | off |
| Notification service | Dropdown of available services, e.g. `notify.mobile_app_pixel` | first available suggestion |
| Notify when charging starts | Short message with mode and price | off |
| Notify when charging ends | Cost, energy, duration and grid/PV share | on |
| Category or channel (Android) | Channel name, e.g. `Car` or `Solar`; can be muted separately on the phone | `eMS Home` |
| Importance (Android) | `min`, `low`, `default`, `high`, `max` | `default` |
| Icon | `notification_icon` | `mdi:ev-station` |
| Group (tag) | Messages with the same tag replace each other | `ems_home_charge` |
| Send a test notification on save | Uses the last session or sample values. Also fires the finish event with `test: true`. Your event automations can react | off |

Vehicle identification and after-charging controls have their own sections above.
See [Notifications and automations](notifications.md).

### Charging history

| Option | Meaning | Default |
|---|---|---|
| Enable charging history (`history_enabled`) | Records completed charges locally; disabled periods are not backfilled | on |
| Keep individual sessions (months) (`history_retention_months`) | Integer 0-600; `0` is unlimited. Older details become monthly totals and cannot be restored | `60` |

See [Charging history](history.md) before changing retention or exporting old data.

### Connection and diagnostics (advanced)

| Option | Meaning | Default |
|---|---|---|
| Poll interval (seconds) | Time between HTTP polls; live streams update independently. Range 3-600 | `20` |
| Request timeout (seconds) | Time limit per HTTP request. Range 3-60 | `10` |
| Live update interval (seconds) | Time between live-value updates to Home Assistant. Range 1-60. Plug, unplug and status changes go out immediately | `5` |
| Smart meter live stream | Supplies stream-dependent meter entities; disabling it makes those unavailable | on |
| Wallbox live stream | Supplies wallbox status and plug readings; required for mode changes after unplugging | on |
| Wallbox | Selects the box followed by entities and session detection when several are connected. Also shown for an existing explicit choice. *Automatic* chooses the first reporting a serial number ([details](troubleshooting.md#more-than-one-wallbox)) | Automatic |
| Verbose logging (debug) | DEBUG detail, stream summaries and extra diagnostic attributes. Turn off again after troubleshooting | off |

Every changed live value or attribute can add a recorder row. A 1 s live update
interval can write about five times as often as the 5 s default. Verbose logging
adds changing stream counters and the device's session time; it also logs a stream
summary on every third poll that succeeds (about once a minute by default). See
[Database size](troubleshooting.md#database-size) and [Diagnostics](troubleshooting.md#diagnostics).

## Examples and checks

### After-charging timing and checks

- A plugged-in car can stop drawing power while the raw wallbox status remains
  `paused` (12). By default the session ends after five minutes at or below the
  noise floor, plus up to one poll. The derived charging state can then be
  `locked` and the confirmed mode `lock` without a contradictory wallbox status.
- If you unplug during charging, the integration normally confirms the end after
  three polls with no power and no car (about a minute by default). If automatic
  locking is enabled and you chose Grid, Hybrid or PV, it switches to that mode
  without locking first.
- The after-charge lock and its ownership survive a Home Assistant restart.
  If the wallbox does not confirm the requested mode, the integration retries about once a minute while the lock is still active.
- Test with a real charge, not by manually selecting Locked: only the integration's
  own after-charge lock is eligible. The [first-check procedure](GUIDE.md#three-things-to-check-before-you-trust-the-card)
  covers the steps; [lock diagnostics](troubleshooting.md#after-charging-lock-and-unplugging)
  explain `connection.locked_after_charge` and how to confirm the mode.

### Several cars

Use the [card per car](history.md#cost-per-car) to compare cost and energy. The
vehicle sensor is yours to build, typically a template. Its name is read while
energy accumulates; a wrong name for a few seconds at plug-in or unplug need not
mislabel the whole charge. Car data often lags the wallbox by 10-30 s.

If only one car reports data, identify the other by elimination. Include the
reporting car's location so a charge elsewhere does not count:

```yaml
template:
  - sensor:
      - name: Current charging vehicle
        state: >
          {% set plugged = is_state('binary_sensor.example_ev_plugged', 'on') %}
          {% set car_a = states('sensor.car_a_charging_status') %}
          {% if not plugged or car_a in ['unknown', 'unavailable'] %}
            {{ this.state }}
          {% elif car_a != 'unplugged' and is_state('device_tracker.car_a', 'home') %}
            Car A
          {% else %}
            Car B
          {% endif %}
```

Replace `'unplugged'` with your car integration's no-cable value and
`binary_sensor.example_ev_plugged` with your actual *EV plugged* entity. Keeping
`this.state` while nothing is plugged in leaves the last name visible.

### Using the automatic release

1. Arm **Automatic** in the card or with its switch. Wait for the wallbox to confirm
   `lock`; the current readings count immediately, without a new threshold crossing.
2. With valid inputs, Path 1 or Path 2 releases to `hybrid` or `pv` once. The switch
   goes off because the order is consumed, not because the user cancelled it.
3. The state progresses through `released` and, if power flows, `charging`. After the
   session ends it shows `finished`. It never starts another order by itself.

A dip below the export threshold, missing input data or a battery reading at or
below the Path 2 minimum resets the export hold. Threshold changes apply live
without reloading the integration. A missing configured battery or export reading
shows `Data missing`, including on Path 1; an empty battery setting deliberately
means export-only operation. A missing wallbox reading also prevents the default
vehicle-required release.

If a previously plugged car reads not plugged for less than 60 s, the automatic
keeps the export timer but will not release until it reads plugged again. After
60 s it treats the car as absent and resets the timer. A car never seen plugged
since startup counts as absent immediately. This is separate from the 10 s
confirmation used to release an after-charge lock.

For interpreting raw statuses, see [Wallbox status values](troubleshooting.md#wallbox-status-values):
only raw 1 proves no vehicle. The automatic currently treats every status outside
the plugged set as not plugged (after the debounce above), including error and
unknown codes. Do not use its `No vehicle` state as proof that the cable is out.
The after-charging unlock requires raw 1 specifically.

<img src="auto-card.png" width="420" alt="The Automatic button above the mode bar">

Off, the card's text shows the rule; armed, it shows the wait reason and countdown.
While holding the lock, the header says **Automatic** and the Locked segment is
violet. After release, a green status chip replaces the button. An unreadable
state disables the button rather than showing off. `show_automatic: false` hides
it; the older `show_auto_charge` and `show_auto` aliases still work and are replaced
when saved in the editor.

A confirmed external mode change cancels a waiting order without writing back.
For migration, first disable the old automation (`automation.turn_off` with
`stop_actions: true`), then set up and observe one armed cycle before deleting
helpers. Keep the guard for another controller that should take priority while
active, not the automation you are replacing. Never let both write the mode.

[add-integration]: https://my.home-assistant.io/redirect/config_flow_start?domain=ems_home
[add-integration-badge]: https://my.home-assistant.io/badges/config_flow_start.svg
