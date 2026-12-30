# Charging history

[Documentation](README.md) · [Guide](GUIDE.md)

Every finished charge is recorded in a separate store per config entry
(`ems_home.<entry_id>.history`), including start/end times, energy, grid share,
tariffs, cost, saving, mode, vehicle and restart/gap markers.

The file lives in Home Assistant's local `.storage` directory, independently of
the Recorder database: a Recorder purge does not delete this history. Back it up
with your configuration. History is enabled by default; disabling it stops new
recording without backfilling missed charges when enabled again. Test notifications
and `set_last_session` do not create history entries. Removing the integration's
config entry deletes its history store, so export first.

**Privacy:** optional vehicle names are copied from the configured vehicle sensor
while a charge runs and retained in local session records and per-vehicle
monthly totals. They are not anonymized. History is not uploaded by this integration;
Home Assistant entities, backups, exports and any automations you configure can
still expose these names. Treat them as personal data.

**Estimated, not billing-grade:** energy is integrated from sampled power, not
read from a certified session meter. The grid/PV split is also an estimate; battery
discharge counts as own generation, unless
[only direct solar power counts](card.md#direct-solar-only). Records and aggregate sensors carry
`estimated: true`. Gaps, restarts and suspicious timestamps are flagged, but energy
from periods without readings cannot be reconstructed. Prices are snapshots at
completion: changing a tariff does not recalculate old sessions.

## Period sensors

Four ordinary energy sensors show completed charges in kWh:

| Key / unique-ID suffix | Name | Period |
|---|---|---|
| `history_week` | Charging history week | Current ISO week, starting Monday |
| `history_month` | Charging history month | Current calendar month |
| `history_year` | Charging history year | Current calendar year |
| `history_total` | Charging history total | All recorded charges |

Each charge's complete energy and charging duration count toward its **local start
time**, even across midnight, month boundaries or daylight-saving changes. Running
charges are not included until they finish. Periods use Home Assistant's time zone;
`period_start` is inclusive and `period_end` exclusive. Both are local ISO timestamps,
or `null` for the unbounded total.

Attributes: `sessions`, `energy_grid_kwh`, `energy_pv_kwh`, `cost`, `saved`,
`priced_sessions`, `avg_kwh`, `max_kwh`, `min_kwh`, `duration_min`, `period_start`,
`period_end` and `estimated: true`. Energy is rounded to 3 decimals and charging time
to 1 decimal minute, after summing integer Wh and seconds. `by_vehicle` is present
only when recorded vehicle names exist and maps each name to `sessions`,
`energy_kwh` and `cost`; unnamed charges still count in the overall summary.

Costs and savings sum the stored amounts in EUR (3 decimals), not today's tariffs.
`priced_sessions` counts charges with a stored cost; unpriced charges contribute
energy and duration but not money. `cost` is `null` without priced charges; `saved`
is `null` without recorded savings (including PV-only tariffs without a grid price).
Empty periods show zero energy/counts/duration and `null` costs/savings.
`price_per_kwh` is the average paid per kWh over the **priced** charges of the period;
unpriced charges never dilute it. Monthly archives from before the priced-energy counter
existed estimate that share from their session counts, so an old month cannot halve the
average.

All four sensors use `state_class: total`, not `total_increasing`, because deleting
an entry can reduce the value. Week/month/year expose `last_reset` at the period's
start (UTC); the total has no reset. Stored history remains readable during device
outages; a history load failure makes these sensors unavailable rather than showing
a misleading zero. Existing session sensors and their attributes are unchanged.

## History in the card

Use **History** (**Verlauf** in German) in the bundled `custom:ems-home-card`.
The history module loads only when opened. The tabs (7 days, 30 days, 12 months, total)
show session count, energy/average, cost and saving; an optional vehicle filter narrows
the selection. The bars below always show the same period and the same car as the figures.
With `window: calendar` the tabs are this week, this month and this year instead
([both windows compared](#standalone-history-cards)).

**The session list** is a table, newest first, with start, duration, energy, PV share and
cost. It loads one page of five at a time (`page_size`, 1–50); the arrows below turn the
pages. Tap a row for the end, grid/PV energy, stored tariffs, mode, end reason and
estimated/gap/restart indicators. Every history card uses the same table.

Deleting a session requires confirmation and updates the period totals; it does
not change the last-session snapshot or control the wallbox. With several entries,
select the device through entity mappings or an explicit card `entry_id`.

How the window opens is set with the card's `history:` block (see
[card configuration](card.md#card-configuration)): the starting period and chart, a heading, a
preset vehicle, and whether the session list and the CSV download appear. Unlike
the standalone history card, the window shows the session list by default, because
it is the place to look at single charges. `show_history: false` removes the button.

## Standalone history cards

Three extra cards show the same data without the energy-flow card. All are registered
automatically, need no resource entry and open immediately:

![History card with the export button and the selected bar](history-card-full.png)

The compact layout is the same card as a tile:

<img src="history-card-compact.png" alt="Compact history tile" width="390">

```yaml
type: custom:ems-home-history-card   # full view: filters, KPIs, chart, session list
period: month                        # week | month | year | total (start value)
window: rolling                      # rolling (last 7/30 days, 12 months) | calendar
layout: full                         # full | compact (see below)
metric: energy                       # energy = kWh, cost = paid and avoided money
vehicle: "Polestar 2"                # optional, preset for the vehicle filter
title: Charging history             # optional, replaces the heading
show_sessions: false                 # the session table, default false here
page_size: 5                         # sessions per page, 1–50
show_export: true                    # download symbol, default true
```

```yaml
type: custom:ems-home-history-chart  # KPIs and the bars only
period: month
window: rolling                      # or calendar
metric: energy                       # energy = kWh, cost = paid and avoided money
title: Ladeauswertung                # optional
show_export: true                    # download symbol, default true
```

```yaml
type: custom:ems-home-vehicle-card   # cost and energy per car, see below
period: month
window: rolling                      # or calendar
metric: cost                         # what the bars show first: cost | energy
vehicles: [Tesla Model Y, VW ID.3]   # optional, preselected cars; without it all
title: Ladekosten pro Auto           # optional
show_sessions: true                  # tap a car to list its sessions, default true here
page_size: 5                         # sessions per page, 1–50
```

All three cards and the `history:` block of the main card share the same switches, all on
by default:

```yaml
show_periods: true                   # the period buttons
show_cars: true                      # the car buttons or the vehicle filter
show_kpis: true                      # the figures at the top
show_savings: true                   # savings as figure, text and hatched bar
show_metric: true                    # the kWh / € switch
```

A hidden control keeps its configured value: without period buttons the card stays on
`period`. The chart card has neither period buttons nor a vehicle filter, so those two
switches change nothing there; the compact tile knows `show_kpis` and `show_savings`.

The figures above the chart and the bars below it always cover the same time and the
same car. Which time is set by `window`:

| `window` | Week | Month | Year | Total |
|---|---|---|---|---|
| `rolling` (default) | last 7 days | last 30 days | last 12 months | since the first charge |
| `calendar` | Monday to Sunday | 1st to last day | January to December | since the first charge |

**Rolling** always shows a full chart with today as the right-most bar, so on the 2nd of
a month you still see thirty days of history, not two bars and twenty-nine empty days.
The tabs then read *7 Tage / 30 Tage / 12 Monate / Gesamt*. **Calendar** matches the period
sensors (`history_week`, `history_month`, `history_year`), which is handy if you compare
the card with a monthly bill; days after today stay empty and get no baseline mark.

Week and month draw one bar per day, year and total one bar per month. Today is
preselected and stays in view. With a vehicle filter the figures, the bars, the list and
the CSV export show only that car. The period sensors themselves are always calendar
periods, whatever the card shows. The chart switches between **energy** and **money** with the `kWh` / `€`
control, and `metric` sets the starting view.

Up to 1.4.0 the bars always rolled while the figures were calendar periods, and the
bars ignored the vehicle filter. 1.4.1 made both follow the calendar; since 1.4.2 both
follow the same window, rolling by default. The `months` option of the chart card still
loads but has no effect.

In money mode every period gets **one bar with two segments**: the amount actually
**paid** sits at the bottom (solid), the **saved** amount above it (hatched). A note
under the chart says what the height means ("Der Balken zeigt Kosten und Ersparnis
zusammen"), because the two figures are not both expenses: the paid amount already
includes the PV share at its own tariff, and the saving is a cost that never occurred.
The sum is a reading aid, never a stored value, and it is deliberately not called
"without PV" — that counterfactual would only hold while the PV tariff is below the grid
tariff. Months without a recorded saving show only the paid segment and say "unknown".

**`layout: compact` is a tile, not a second full view.** It keeps the title with the
period range, two figures (cost and saving, or energy and sessions for `metric: energy`)
and the bars, and it drops everything interactive: no period tabs, no kWh/€ switch, no
day arrows, no selection line, no legend, no session list. The only exception is a retry
button when loading fails, because a tile that cannot recover is worse than one extra
control. At 390 px with a week of data it is 177 px tall against 665 px for the full view,
so three of them fit where one used to be. Days without
a charge keep a faint stub on the baseline, so the timeline stays readable. Choose
`period` and `metric` in the config; for the full controls use `layout: full`. Each
bar's value is available in its tooltip and accessible label.

All three cards ship a **visual editor** (add the card, then configure it in the UI):
title, initial period, time window and metric in all of them, `layout` and a vehicle preset
in the history card, the preselected cars in the card per car. The switches and
`page_size` sit in one group, *Shown in the card*. The chart card has no vehicle filter.
In the history and the chart card, **`show_sessions: true`** adds the session table as a
closed "Ladevorgänge (n)" disclosure; without it there is no list at all, so the first
screen stays with the numbers. Its rows are only built when it is opened.
**`show_export`** (on by default) keeps or hides the `CSV` button and its fallback line,
for dashboards that should only show numbers; the compact tile has no export, so the
editor drops the switch there. The editor ends with one line that points at the export,
so nobody has to read this file to find it.
The vehicle field is a list of the vehicles already stored in the history (a new name
can still be typed). `entities` stays YAML-only. All cards accept `entities` to map the period
sensors when discovery is ambiguous, using
the roles `history_week`, `history_month`, `history_year`, `history_total`, and
`entry_id` to bind the card to one config entry. With several devices the entry is
required, so two devices' histories are never merged; with a single device it is
resolved automatically. The chart
card is meant for a narrow column: it keeps the KPI row and the bars, hides the
vehicle filter, the period tabs and the session list (unless `show_sessions: true`).

Everything is built for fingers: tabs, toggles, the close button and the day arrows are
at least 44 px high (48 px for the arrows), tapping a bar opens a detail line with the
exact values, `Enter`/`Space` do the same from the keyboard, and the arrows step day by
day instead of asking the user to hit a 12 px column. The selected bar carries a 2 px ring
in the text colour, drawn as an overlay above the stacked segments so nothing paints over
it, hugging the bar and ending on the baseline. A day without a charge has no bar to ring,
so the selection shows in two smaller ways: the tick above the number takes the text colour
and the faint stub on the baseline steps forward. Hovering a day does the same in the
secondary colour, so a desktop pointer already shows where it is. On a card narrower than 400 px the
KPI strip wraps to 2×2, and the light theme draws the bars in a darker tone than the
theme's primary colour (#0277bd, 4.8:1 on white instead of 2.63:1). All cards reuse the same
view, services and translations as the history inside `custom:ems-home-card`.

### Cost per car

<img src="history-card-cars.png" alt="Cost and energy per car for the last 30 days" width="420">

`custom:ems-home-vehicle-card` (since 1.5.0) answers "what did each car cost?" at a
glance. Every car has a row with its cost, its energy, the number of sessions, the
average price and its share. Tap a car's button to take it out of the comparison or bring
it back; the figures at the top always add up the cars that are switched on. The `kWh` /
`€` control switches the bars between grid/PV energy and cost/savings.

- `vehicles` sets which cars are on when the card opens. The others stay available as
  buttons. The choice made in the card itself lasts until the dashboard is reloaded.
- **Tap a car's row to see its sessions** in the chosen period: the same table as in the
  history, one page at a time, with details and deletion per row. One car is open at a
  time. `show_sessions: false` turns this off. Sessions of archived months exist as
  monthly totals only; a line below the table says how many are missing from it.
- **Less on the card:** the `show_…` switches above, also in the visual editor under
  *Shown in the card*. Without car buttons the card stays on `vehicles`. The heading of the
  list always names the period.
- Every car that ever charged is listed, also with nothing in the chosen period, so the
  comparison does not change its members. Charges without a car name appear as
  **Ohne Fahrzeug** / *No vehicle*: all rows together are always the full total.
- A car needs a name to show up. Names come from the vehicle sensor
  ([**Configure → Vehicle identification (optional) → Vehicle name sensor**](configuration.md#vehicle-identification-optional)); correct a wrong one with `ems_home.update_session`.

## History services

All five services can be called from **Developer tools → Actions** and return
response data. The first four take `entry_id` to target a specific loaded config entry;
`cleanup_exports` works on the shared export folder.

| Service | Fields and result |
|---|---|
| `ems_home.get_history` | Optional `entry_id`, `start`, `end`, exact `vehicle` (empty = sessions without a car name); `limit` 1–200 (default 20), `offset` ≥ 0 (default 0); `period: week\|month\|year\|total` with `window: calendar\|rolling` (default `calendar`) for chart buckets that cover exactly that period and follow `vehicle` (what the card uses; each bucket also carries `current` and `future`), plus `totals` (the figures summed over the same window), `range` (`start`/`end`, end exclusive), `vehicles` and `vehicle_totals` (one row per car over the same window, independent of `vehicle`; `vehicle: null` holds charges without a name); without `start`/`end` the session list then covers the same window; without `period`, `months` 6–24 (default 12) for the monthly chart and `resolution: month\|day` with `days` 1–92 (default 30) for a rolling window. Returns `sessions`, filtered `count`, pagination fields, unfiltered `months` plus `buckets`; every bucket carries `energy_grid_kwh` and `energy_pv_kwh` where the month is still detailed. Without `entry_id`, combines loaded entries. |
| `ems_home.delete_session` | Required `session_id` (the session's `id`) and `confirm: true`; optional `entry_id`. Permanently deletes one matching individual record and returns `deleted`. Without `entry_id`, finds the first match across loaded entries. |
| `ems_home.update_session` | Required `session_id`; optional `vehicle` (empty clears it), `grid_price`, `pv_price`, `note` (max 200 characters) and `entry_id`. Correcting a price recalculates `cost` and `saved` from the stored energy; archived months are immutable and return `updated: false`. Correcting the most recent charge also updates the last-charge values of the sensors and the card. Returns the corrected record. |
| `ems_home.export_history` | Required `format: csv` or `json`; optional `entry_id`, `start`, `end`, `vehicle` (as in `get_history`). Exports matching individual sessions without pagination. Returns `path` (private file), `url` (signed link, five minutes), `expires_at`, `rows`, `skipped` and `warnings`. Without `entry_id`, combines loaded entries. |

`warnings` is independent of `rows`: `archived_details_unavailable` appears whenever the
range touches months that only exist as totals, even if other months exported fine;
`no_sessions_in_range` means the filter matched nothing; `incomplete_records_skipped`
means the store held records a row cannot describe (missing duration or energy). Those
are counted in `skipped` instead of aborting the export with an error. A broken record
is reported, not silently dropped.

Date filters apply to each session's start. `start` is inclusive; an ISO end date
includes that whole local day, while an ISO end datetime is exclusive. Datetimes
without an offset use Home Assistant's time zone.

```yaml
action: ems_home.get_history
data:
  start: "2026-11-01"
  end: "2026-11-30"
  limit: 20
  offset: 0
response_variable: charging_history
```

Exports are written to `<config>/ems_home/history-YYYYMMDD-HHMMSS.csv` (or `.json`),
**never `www`**. The file stays private; the returned `url` is a path Home Assistant
signs for you (`authSig`), so it works without a token and dies after five minutes or
four fetches. Expired tickets are dropped at the next hourly sweep; files that were never
fetched are deleted after a day. The folder also has a hard budget of 20 files and 64 MiB:
beyond that the oldest files go first, and a new export is refused while the folder is
full, so a loop of exports fills no disk. A file younger than ten minutes is spared
during a sweep, it may belong to a download that is still running; the refusal is what
keeps a burst of young files inside the budget. A restart
invalidates every outstanding link.

**Cleaning up by hand, or watching the folder.** `ems_home.cleanup_exports` runs the same
sweep on demand and answers with numbers instead of silence: `path`, `applied`,
`keep_hours`, `removed`, `files`, `bytes`. Without `apply` it is a dry run that only counts, with `apply: true` it deletes,
and `keep_hours` moves the age threshold (24 by default, 0 removes everything except files
younger than ten minutes, which a download may still need). It runs while an entry is
loaded; after the last entry unloads, the service is gone with the other history
services. For setups whose tooling cannot see the folder, a service response is the only
honest proof: the export directory lies outside the file sandboxes of Home Assistant AI
tooling.

**One click in the card.** The history card has a `CSV` button with a download symbol next
to the unit switch: it exports the window the chart and the figures show (for example
the last 30 days, or everything for the total), only the filtered car if a filter is
set, and the browser starts the download right away. Under the chart the card keeps a fallback link for five minutes, which names
the exported range and turns into "Link abgelaufen" when the signature expires.
`show_export: false` hides the button and the line. This is the shortest way to a file.

**One click on the device, from anywhere.** Every config entry gets a button entity
**„Ladehistorie exportieren"** (`Ladehistorie exportieren` / *Export charging history*).
A button entity runs on the server, so it cannot start a download in your browser: it
writes the stored sessions as CSV and puts a notification with the download link under
the bell icon, replacing the previous one. Tap the link within five minutes and the file
saves. For JSON or a specific range use the service.

**Columns of the CSV file:** `started_at`, `ended_at`, `duration_min`, `energy_kwh`,
`energy_grid_kwh`, `energy_pv_kwh`, `grid_price`, `pv_price`, `cost`, `saved`, `mode`,
`vehicle`, `end_reason`, `flags`, `session_id`. `grid_price` and `pv_price` (since 1.5.0)
are the tariffs in €/kWh the charge was priced with, so a tariff change shows up in the
file: `cost` = grid energy × `grid_price` + PV energy × `pv_price`. They are empty for a
charge without a stored price.

JSON preserves full session
records; CSV uses display units and escapes formula-like text for spreadsheet
safety. Retrieve the file through your normal private configuration-file access.
Exports contain vehicle names and are separate files, not automatically removed
by history retention or by deleting an individual session.

## Retention and monthly archive

Under **Configure → Charging history**, `history_retention_months` defaults to
**60 months** and accepts integers from **0 to 600**. **0 means unlimited** detail
retention; it does not restore already archived details. Older sessions are rolled
into monthly buckets on load and at month changes, using their local start month.
Archiving is irreversible for the detail: timestamps, modes and flags are gone, so
those sessions can no longer be listed, deleted or exported as detailed records. Their
IDs are kept (one short hash per archived session) for replay protection and for the
per-vehicle totals; they are not sessions again if you raise the retention later. Export before shortening retention if you need
individual receipts.

Monthly archives retain session counts, energy and grid energy, cost/saving,
charging duration, minimum/maximum charge energy and per-vehicle totals. Year/total
aggregates include the archive, so rolling details into it does not reduce lifetime
totals. Archive buckets are not synthetic sessions in `get_history` or detailed
CSV/JSON exports; the individual-session list can therefore contain fewer records
than the aggregate sensor count. Increasing retention later only affects details
that have not yet been archived.
