# Entities

[Documentation](README.md) · [Guide](GUIDE.md)

## Live streams (WebSocket, pushed by the device)

| Sensor | Unit | Enabled by default |
|---|---|---|
| Grid power / L1–L3 | kW | total yes, L1–L3 no |
| Grid power export | kW | no – enable it to use it for the automatic release |
| Grid apparent power | kVA | no |
| Grid voltage L1–L3 | V | no |
| Grid current L1–L3 | A | no |
| Grid frequency | Hz | no |
| Grid energy import / export | kWh | import yes, export no |
| Grid reactive power / power factor | var / – | no |
| Wallbox status | – | yes |
| Charging session duration | min | yes |
| Charging session energy | kWh – per cycle, with the grid/PV split as attributes | yes |
| Session energy from grid / solar | kWh – the split as its own sensors | yes |
| Session cost / savings | € – need a tariff in the options | yes |
| Wallbox energy total | kWh | no |
| Wallbox maximum current / current limit | A | no |
| Wallbox serial number / error code | – | no |

## Polled (HTTP)

| Entity | Type | Enabled by default |
|---|---|---|
| EV charging power / L1–L3 | sensor (kW) | total yes, L1–L3 no |
| Curtailment setpoint | sensor (kW) | no |
| EV charging state | sensor (idle / charging / locked) | yes |
| Charge mode | select + sensor | yes |
| Minimum PV power quota | number (0–100 %, slider, 10 % steps) | yes |
| Minimum charging power quota | number (0–100 %, slider) | yes |
| EV charging / EV plugged | binary_sensor | yes |
| Overload protection | binary_sensor | yes |
| Smart meter / wallbox live stream | binary_sensor (diagnostic) | yes |
| Device status | sensor (diagnostic) | yes |
| CPU, RAM, flash | sensor (diagnostic) | no |

> The live sensors are updated at most once per **live update interval** (default
> 5 s, see [Configuration](configuration.md)); plug-in, unplug and status changes go
> out at once. The two *live stream* binary sensors carry `connected`, `reconnects`,
> `undecodable_frames`, `last_error` and `last_error_at`; with verbose logging they also
> carry the frame and byte counters. Why: [Database size](troubleshooting.md#database-size).
>
> Entities marked **no** are disabled by default; enable them in the entity
> settings if you need them. *Grid power export* is the one that matters for the
> automatic release: it is positive while exporting, which is what the release
> needs, and the options dialog only suggests it once it is enabled.

## Automatic charge release

Only the runtime side is an entity; the thresholds are options. All three are on
the same device and exist only while the option is on:

| Entity (device name eMS Home) | Values | Purpose |
|---|---|---|
| Switch **Automatic** | `on` / `off` | Switch the one-shot release on or off |
| Sensor **Automatic charge state** | `off`, `arming`, `armed`, `waiting_soc`, `waiting_surplus`, `blocked_no_vehicle`, `starting`, `released`, `charging`, `finished`, `degraded_unavailable`, `conflict_external` | What it is doing, with `reason_code`, `surplus_deficit_w`, `hold_remaining_s`, `soc`, `target_mode`, `run_id` and `settings` (the rule in force; `battery: false` when no house battery sensor is set) as attributes |
| Binary sensor **Automatic charge problem** | `on` / `off` | Data missing or an external controller took over (diagnostic) |

The problem sensor only turns on for `degraded_unavailable` and
`conflict_external`, not for normal waiting.
