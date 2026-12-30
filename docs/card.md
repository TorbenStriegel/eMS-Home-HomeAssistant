# The card

[Documentation](README.md) · [Guide](GUIDE.md)

<p align="center">
  <img src="../assets/card-hybrid.png" width="300" alt="eMS Home card – hybrid mode, charging from PV and grid">
  <img src="../assets/card-pv.png" width="300" alt="eMS Home card – PV mode, light theme">
</p>

<p align="center"><em>Charging in hybrid mode (dark) and in PV mode (light): the flow
shows where the energy comes from, the figures show what it is doing right now.</em></p>

The integration ships `custom:ems-home-card` and registers it automatically –
after installing or updating there is nothing to add to your dashboard resources.

- **The flow at a glance** – roof and grid on the left, wallbox in the middle, car on the right. The dots speed up with the power and reverse when you feed into the grid.
- **Live where it matters** – grid import refreshes every 5 s so the card stays calm, charging power is live.
- **Per cycle, not per day** – energy and duration belong to the current charging session and start over with the next one.
- **Control included** – Grid / PV / Hybrid / Lock plus the PV quota slider, which appears in hybrid mode where it applies.
- **Quiet when nothing happens** – locked and finished states show no animation and no meaningless zeros.

## The four states

<table>
  <tr>
    <td align="center" valign="top" width="33%">
      <img src="../assets/card-finished.png" width="250" alt="Charging finished, car still connected"><br>
      <sub><b>Finished</b><br>The car is still plugged in but draws nothing: the
      animation gives way to the result – energy, duration, what the grid energy
      cost and what the roof saved.</sub>
    </td>
    <td align="center" valign="top" width="33%">
      <img src="../assets/card-locked.png" width="250" alt="Locked"><br>
      <sub><b>Locked</b><br>Nothing flows and nothing is worth showing, so only the
      header and the mode switch remain.</sub>
    </td>
    <td align="center" valign="top" width="33%">
      <img src="../assets/card-last-charge.png" width="250" alt="Last charge"><br>
      <sub><b>Last charge</b><br>No car connected, but a session to report: the
      result of the last charge, kept until the next one starts.</sub>
    </td>
  </tr>
</table>

<a id="card-configuration"></a>
## Configuration

```yaml
type: custom:ems-home-card
title: eMS Home
price: 0.35          # grid tariff for the cost line (default 0.35)
pv_price: 0.00       # value of your own PV energy (default 0 = free)
layout: full         # or "compact"
show_flows: true     # animated energy flow
show_controls: true  # mode buttons + PV quota slider
show_automatic: true # Automatic button above the modes (needs the option in the integration)
show_history: true   # the History button in the header
history:             # optional: how the History window opens (same keys as the history card)
  period: week       # week | month (default) | year | total
  window: calendar   # rolling (default: last 7/30 days, 12 months) | calendar
  metric: cost       # energy (default) | cost
  title: Charging history # heading of the window, default "History"/"Verlauf"
  vehicle: SEAT Leon # preset the vehicle filter, default all vehicles
  show_sessions: false # the session list, default true here
  page_size: 10        # sessions per page, default 5
  show_export: false   # the CSV download, default true
  show_savings: false  # also show_periods, show_cars, show_kpis, show_metric, default true
```

Every key of `history:` is optional and can also be set in the visual editor under
**History window**; the editor only writes what differs from the defaults. Only
these keys are accepted (`layout` or `entry_id` belong to the standalone
history card); a misspelt key is reported, e.g. `history.show_sesions: unknown`.
A blank `vehicle` or `title` counts as not set.

Entities are found automatically – first through the entity registry, then by
their names (both the English and the German spellings), so nothing has to be
configured even when the device carries a name of its own
(``sensor.<device>_ladeenergie_letzter_ladevorgang``). Automatic discovery stays on one registry device. With multiple devices or renamed
entities, use explicit mappings from *Developer tools → States*; complete mappings
are required when device registry IDs are unavailable:

```yaml
type: custom:ems-home-card
entities:
  grid_power: sensor.ems_home_grid_power
  ev_power: sensor.ems_home_ev_charging_power
  charge_mode: select.ems_home_charge_mode
  pv_quota: number.ems_home_min_pv_power_quota
  session_energy: sensor.example_last_charge_energy
```

## Cost and saving

The cost line prices grid energy and, when configured, the PV share. During each
cycle the integration records how much of the charging power came from the meter and
how much from the roof (`5,1 kWh Netz · 7,3 kWh PV`); the split is measured, not
derived from the mode. The tariff defaults to **0,35 €/kWh** and can be set in the
card or, for both card and sensors, in the integration options.

| With a grid tariff | Cost of the cycle | Shown saving |
|---|---|---|
| always | grid energy × `price` + PV energy × `pv_price` | `max(PV energy × (price − pv_price), 0)` |

Set `pv_price` if you want to value your own solar energy too, as feed-in tariff or
opportunity cost. Without it, PV energy counts as free and the saving is what the
roof avoided in grid cost.

For example, 6 kWh PV at a grid price of 0,35 €/kWh and a PV price of
0,10 €/kWh save `6 × (0,35 − 0,10) = 1,50 €` net. Savings never go below 0,
even if the PV price exceeds the grid price.

On the finished card the amount you paid stands next to what it would have cost
without PV or battery – `1,78 € statt 4,34 €` – and the green figure is the
difference. A saving that is merely printed next to a cost figure reads like a
contradiction; the reference makes the arithmetic visible.

The split is measured, not assumed: while the car charges, own generation covers
it first and whatever the meter reports as import is attributed to the car next,
capped at its own draw. It is an estimate – the house draws from the same meter –
and the session-energy sensor says so with `split_estimated: true`.

**Optional sensors make the split better, not exact.** Under
[**Configure → Solar power and home battery (optional)**](configuration.md#solar-power-and-home-battery-optional)
you can point the integration at your inverter and your battery; it then compares own
generation with the charging power for every sample instead of guessing from the
meter alone:

| Option | Meaning |
|---|---|
| `pv_power_entity` | PV production in W or kW |
| `battery_power_entity` | battery power, **positive while discharging** |
| `pv_only_savings` | *Count only direct solar power as savings*, off by default |

Battery discharge counts as own generation, exactly like PV – a car charged from
the house battery is not grid energy. Without these sensors the split falls back
to the meter alone. Even with them it stays an estimate: only the meter knows how
much really came through the grid connection.

<a id="direct-solar-only"></a>
**Not counting the house battery as savings.** Turn on *Count only direct solar power as
savings* (since 1.5.1) if energy from the battery should cost the grid price, for example
because the car empties a battery the house needs at night. Then only what the PV sensor
reports at that moment is solar energy. Everything else counts as grid energy, so the
grid figure of a charge can be higher than what the meter imported.

Clearing the battery sensor does not do the same: a discharging battery lowers the import
at the meter, and the difference still counts as own energy. With the switch on, the
battery sensor changes nothing in the split, so you can leave it set. A PV sensor is
required; while it is unavailable, the energy counts as grid. Stored charges keep the
split they were recorded with.

With two eMS Home entries in one Home Assistant the card picks the first device it
finds; set `entities:` in the card configuration to choose explicitly.

The card is fully theme-aware (light/dark), ships a GUI editor and needs no
external frontend dependency (no Mushroom, no card-mod).

> **`Custom element not found: ems-home-card`?** Home Assistant has not loaded the
> new code yet. Updating files is not enough – do a **full restart**
> (Settings → System → Restart), not just a reload of the integration. Afterwards
> the log contains `Registered eMS Home card at /ems_home_static/ems-home-card.js?v=…`.
> If it still fails, add that URL manually as a dashboard resource of type
> **module**; the integration also registers it automatically in storage mode.
