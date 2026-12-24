/** Shared charging history view for the flow card and standalone widgets. */
export const STRINGS = {
  de: {
    history: "Verlauf", analysis: "Ladeauswertung", cost: "Kosten", saved: "gespart",
    grid: "Netz", pv: "PV", mode: "Modus",
    modes: {lock: "Gesperrt", grid: "Netz", pv: "PV", hybrid: "Hybrid"},
    chart_months: "Energie je Monat · {range}",
    chart_cost: "Kosten und Ersparnis je Monat · {range}",
    chart_days: "Energie je Tag · {range}",
    chart_cost_days: "Kosten und Ersparnis je Tag · {range}",
    chart_paid: "Kosten je Monat · {range}", chart_paid_days: "Kosten je Tag · {range}",
    since: "seit {month}",
    paid: "Kosten", avoided: "Ersparnis", unknown: "unbekannt",
    no_sessions: "keine Ladevorgänge",
    stack_note: "Der Balken zeigt Kosten und Ersparnis zusammen.",
    stack_total: "zusammen",
    compact_summary: "{period}: Kosten {cost}, Ersparnis {saved}",
    compact_summary_energy: "{period}: {energy} kWh, {sessions} Vorgänge",
    compact_summary_paid: "{period}: Kosten {cost}",
    sessions_title: "Ladevorgänge ({count})",
    selection_hint: "Tippe auf einen Balken für die genauen Werte.",
    selected: "ausgewählt", previous_day: "Vorheriger Tag", next_day: "Nächster Tag",
    unit_energy: "Energie in kWh", unit_cost: "Kosten und Ersparnis in Euro",
    chart_unit: "Diagrammeinheit",
    cost_partial: "Einzelne Monate enthalten keine Kostendaten.",
    cost_partial_days: "Einzelne Tage enthalten keine Kostendaten.",
    split_partial: "Einzelne Monate enthalten keine Netz/PV-Aufteilung.",
    no_money: "Keine gespeicherten Preisdaten in diesem Zeitraum.",
    export_csv: "Als CSV exportieren", export_running: "Export läuft …",
    export_ready: "CSV mit {rows} Vorgängen, {range}. Link bis {until}.",
    export_expired: "Link abgelaufen. Bitte erneut exportieren.",
    export_archived: "Archivierte Monate liegen nur als Summe vor.",
    export_skipped: "Unvollständige Datensätze wurden übersprungen.",
    export_empty: "Im Zeitraum liegt kein Vorgang.",
    export_link: "Falls kein Download startet: Datei laden",
    export_failed: "Export fehlgeschlagen:",
    editor_export_hint: "Export: das Download-Symbol über dem Diagramm speichert den angezeigten Zeitraum als CSV.",
    history_description: "Ladehistorie mit Filtern, Details und Löschen.",
    chart_description: "Kennzahlen und Ladeenergie des Zeitraums ohne Verlaufsliste.",
    week: "Woche", month: "Monat", year: "Jahr", total: "Gesamt", close: "Schließen",
    roll_week: "7 Tage", roll_month: "30 Tage", roll_year: "12 Monate",
    last_week: "letzte 7 Tage", last_month: "letzte 30 Tage", last_year: "letzte 12 Monate",
    sessions: "Vorgänge", average: "Ø {value} kWh je Vorgang", vehicle: "Fahrzeug", all: "Alle",
    kpi_energy: "Energie (kWh)", kpi_cost: "Kosten (€)", kpi_saved: "Ersparnis (€)",
    empty: "Noch keine abgeschlossenen Ladevorgänge in dieser Auswahl.",
    loading: "Lade Verlauf …", error: "Verlauf konnte nicht geladen werden.", retry: "Erneut versuchen",
    load_error: "Der Historienspeicher konnte nicht geladen werden. Die Datei bleibt unverändert.",
    page: "{from}–{to} von {count}", page_previous: "Neuere Ladevorgänge", page_next: "Ältere Ladevorgänge",
    page_error: "Die Ladevorgänge konnten nicht geladen werden.", duration: "Dauer",
    archived_rows: "{count} ältere Vorgänge liegen nur noch als Monatssumme vor.",
    start: "Start", end: "Ende", prices: "Preise", reason: "Endegrund",
    unplugged: "Fahrzeug getrennt", idle: "Keine Ladeleistung", estimated: "geschätzt",
    gap: "Datenlücke", restarted: "Neustart während des Ladens", mode_changed: "Modus geändert",
    clock_suspect: "Zeitangaben möglicherweise unzuverlässig", remove: "Vorgang löschen",
    confirm: "Diesen Ladevorgang dauerhaft löschen?", cancel: "Abbrechen", confirm_remove: "Ja, löschen",
    delete_error: "Löschen fehlgeschlagen. Der Vorgang wurde nicht entfernt.",
    total_only: "Gesamtenergie: Die Monatsdaten enthalten keine Netz/PV-Aufteilung.",
    vehicle_saved: "Ersparnis pro Fahrzeug nicht verfügbar.", partial: "Kosten nur für Vorgänge mit gespeichertem Preis.",
    unavailable_history: "Historie ist derzeit nicht verfügbar.",
    target_error: "Historie nicht eindeutig zuordenbar. Zeitraum-Sensoren oder entry_id konfigurieren.",
    cars: "Ladekosten pro Auto", cars_description: "Kosten und Energie je Auto, mit Auswahl der Autos und des Zeitraums.",
    cars_energy: "Energie je Auto · {range}", cars_cost: "Kosten und Ersparnis je Auto · {range}", cars_paid: "Kosten je Auto · {range}",
    cars_choose: "Autos auswählen", cars_none: "Kein Auto ausgewählt.", car_unnamed: "Ohne Fahrzeug",
    car_session: "1 Vorgang", car_sessions: "{count} Vorgänge", car_price: "Ø {value} €/kWh",
    car_saved: "{value} gespart", car_share_cost: "{value} % der Kosten", car_share_energy: "{value} % der Energie",
  },
  en: {
    history: "History", analysis: "Charging summary", cost: "Cost", saved: "saved",
    grid: "Grid", pv: "PV", mode: "Mode",
    modes: {lock: "Locked", grid: "Grid", pv: "PV", hybrid: "Hybrid"},
    chart_months: "Energy per month · {range}",
    chart_cost: "Cost and savings per month · {range}",
    chart_days: "Energy per day · {range}",
    chart_cost_days: "Cost and savings per day · {range}",
    chart_paid: "Cost per month · {range}", chart_paid_days: "Cost per day · {range}",
    since: "since {month}",
    paid: "Cost", avoided: "Savings", unknown: "unknown",
    no_sessions: "no charging sessions",
    stack_note: "The bar shows cost and savings together.",
    stack_total: "together",
    compact_summary: "{period}: cost {cost}, savings {saved}",
    compact_summary_energy: "{period}: {energy} kWh, {sessions} charges",
    compact_summary_paid: "{period}: cost {cost}",
    sessions_title: "Charging sessions ({count})",
    selection_hint: "Tap a bar for the exact values.",
    selected: "selected", previous_day: "Previous day", next_day: "Next day",
    unit_energy: "Energy in kWh", unit_cost: "Cost and savings in euro",
    chart_unit: "Chart unit",
    cost_partial: "Some months carry no cost data.",
    cost_partial_days: "Some days carry no cost data.",
    split_partial: "Some months carry no grid/PV split.",
    no_money: "No stored price data in this period.",
    export_csv: "Export as CSV", export_running: "Exporting …",
    export_ready: "CSV with {rows} sessions, {range}. Link until {until}.",
    export_expired: "Link expired. Please export again.",
    export_archived: "Archived months exist as totals only.",
    export_skipped: "Incomplete records were skipped.",
    export_empty: "No session in this range.",
    export_link: "If no download starts: load the file",
    export_failed: "Export failed:",
    editor_export_hint: "Export: the download symbol above the chart saves the visible range as CSV.",
    history_description: "Charging history with filters, details and deletion.",
    chart_description: "Key figures and charging energy of the period without a session list.",
    week: "Week", month: "Month", year: "Year", total: "Total", close: "Close",
    roll_week: "7 days", roll_month: "30 days", roll_year: "12 months",
    last_week: "last 7 days", last_month: "last 30 days", last_year: "last 12 months",
    sessions: "Sessions", average: "Ø {value} kWh per session", vehicle: "Vehicle", all: "All",
    kpi_energy: "Energy (kWh)", kpi_cost: "Cost (€)", kpi_saved: "Savings (€)",
    empty: "No completed charging sessions in this selection yet.",
    loading: "Loading history …", error: "Could not load history.", retry: "Try again",
    load_error: "The history store could not be loaded. The file is left unchanged.",
    page: "{from}–{to} of {count}", page_previous: "Newer sessions", page_next: "Older sessions",
    page_error: "The sessions could not be loaded.", duration: "Duration",
    archived_rows: "{count} older sessions are kept as monthly totals only.",
    start: "Start", end: "End", prices: "Prices", reason: "End reason",
    unplugged: "Vehicle unplugged", idle: "No charging power", estimated: "estimated",
    gap: "Data gap", restarted: "Restart during charging", mode_changed: "Mode changed",
    clock_suspect: "Timestamps may be unreliable", remove: "Delete session",
    confirm: "Permanently delete this charging session?", cancel: "Cancel", confirm_remove: "Yes, delete",
    delete_error: "Deletion failed. The session was not removed.",
    total_only: "Total energy: monthly data does not include the grid/PV split.",
    vehicle_saved: "Savings per vehicle are unavailable.", partial: "Costs only include sessions with a stored price.",
    unavailable_history: "History is currently unavailable.",
    target_error: "Cannot identify history unambiguously. Configure period sensors or entry_id.",
    cars: "Charging cost per car", cars_description: "Cost and energy per car, with a choice of cars and period.",
    cars_energy: "Energy per car · {range}", cars_cost: "Cost and savings per car · {range}", cars_paid: "Cost per car · {range}",
    cars_choose: "Choose cars", cars_none: "No car selected.", car_unnamed: "No vehicle",
    car_session: "1 session", car_sessions: "{count} sessions", car_price: "Ø {value} €/kWh",
    car_saved: "{value} saved", car_share_cost: "{value} % of the cost", car_share_energy: "{value} % of the energy",
  },
};

// Service data and vehicle names are untrusted, including in HTML attributes.
export const esc = value => String(value ?? "").replace(/[&<>"']/g, c => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
}[c]));
export const numeric = value => typeof value === "number" && Number.isFinite(value);
const PERIODS = ["week", "month", "year", "total"];
/** Charges per page, in every list of every card. */
export const PAGE_SIZE = 5;
/** Parts every card can switch off (all on by default), and what they hide. */
export const PARTS = {
  show_periods: ".history-periods",
  show_cars: ".history-filter",
  show_kpis: ".history-kpis, [data-kpi-note]",
  show_savings: "",
  show_metric: ".history-metrics",
};
export const CHEVRON = `<svg class="history-chevron" viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="m7 10 5 5 5-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
export const VIEW_STYLES = `
  .history-view {
    container-type: inline-size; padding: 16px; color: var(--primary-text-color);
    /* #03a9f4 only reaches 2,63:1 on white; the darker tone reaches 4,8:1. */
    --history-bar: var(--primary-color);
    --history-pressed: color-mix(in srgb, var(--primary-color) 62%, var(--primary-text-color));
  }
  .history-view[data-dark="0"] { --history-bar: #0277bd; }
  .history-view [hidden] { display: none !important; }
  .history-view .history-head { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
  .history-view h2 { margin: 0 auto 0 0; font-size: 1rem; }
  .history-view button, .history-view select {
    font: inherit; font-size: .8rem; color: var(--primary-text-color);
    background: var(--ha-card-background, var(--card-background-color));
    border: 1px solid var(--divider-color); border-radius: 8px;
    /* Fingers need a target, not a hint of one. */
    min-height: 44px; padding: 10px 14px; cursor: pointer;
  }
  .history-view [data-close] { min-width: 44px; min-height: 44px; font-size: 1.25rem; line-height: 1; }
  .history-view .history-filter select { min-height: 44px; width: 100%; }
  .history-view button:disabled { opacity: .5; cursor: default; }
  .history-view button[aria-pressed="true"] { border-color: var(--primary-color); color: var(--history-pressed); }
  .history-view .history-periods { display: flex; flex-wrap: wrap; gap: 4px; flex-basis: 100%; }
  /* the close button never moves: same row as the title, whatever the language */
  .history-view .history-head h2 { flex: 1 1 0; min-width: 0; overflow-wrap: anywhere; }
  .history-view .history-filter { display: block; margin-top: 12px; font-size: .8rem; }
  .history-view .history-kpis { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); margin: 10px 0 12px; }
  .history-view .history-kpi { min-width: 0; padding: 1px 10px; border-left: 1px solid var(--divider-color); }
  .history-view .history-kpi:first-child { border-left: 0; padding-left: 0; }
  .history-view .history-kpi > small:first-child {
    display: block; font-size: .66rem; line-height: 1.25; text-transform: uppercase;
    letter-spacing: .02em; color: var(--secondary-text-color); overflow-wrap: anywhere;
  }
  .history-view .history-kpi b {
    display: block; font-size: 1.08rem; font-weight: 600; line-height: 1.25;
    white-space: nowrap; font-variant-numeric: tabular-nums;
  }
  .history-view .history-kpi > small:last-child {
    display: block; font-size: .68rem; line-height: 1.3; white-space: nowrap;
    overflow: hidden; text-overflow: ellipsis;
  }
  .history-view small, .history-view .history-note { font-size: .74rem; color: var(--secondary-text-color); }
  .history-view figure { margin: 14px 0; }
  .history-view .history-figure-head { display: flex; flex-wrap: wrap; align-items: baseline; gap: 6px 10px; margin-bottom: 8px; }
  .history-view figcaption { font-size: .8rem; flex: 1 1 0; min-width: 0; }
  .history-view .history-metrics { display: flex; gap: 4px; }
  .history-view .history-metrics button { min-width: 52px; min-height: 44px; padding: 8px 12px; font-size: .8rem; }
  .history-view .history-step { display: flex; align-items: center; justify-content: center; gap: 10px; margin-top: 8px; }
  .history-view .history-step button { min-width: 48px; min-height: 48px; font-size: 1.15rem; line-height: 1; padding: 0; }
  .history-view .history-step [data-step-label] { font-size: .8rem; color: var(--secondary-text-color); min-width: 0; text-align: center; }
  .history-view .history-legend { display: flex; flex-wrap: wrap; gap: 4px 12px; margin-top: 6px; font-size: .72rem; color: var(--secondary-text-color); }
  .history-view .history-legend span { display: inline-flex; align-items: center; gap: 4px; }
  .history-view .history-legend i { width: 9px; height: 9px; border-radius: 2px; display: inline-block; }
  .history-view .history-legend .grid, .history-view .history-legend .paid { background: var(--history-bar); }
  .history-view .history-legend .pv { background: var(--success-color, var(--accent-color)); }
  .history-view .history-legend .avoided { background: repeating-linear-gradient(45deg, var(--success-color, var(--accent-color)) 0 2px, transparent 2px 4px); border: 1px solid var(--success-color, var(--accent-color)); }
  .history-view .history-legend .total { background: var(--secondary-text-color); }
  /* The selected column draws a 2 px ring around its track. A scrolling chart clips at
     its padding edge, so the ring needs room above and beside the track. */
  .history-view .history-chart { display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); gap: 3px; padding: 3px 3px 0; }
  .history-view .history-chart[data-money="1"] { gap: 4px; overflow-x: auto; padding: 3px 3px 2px; }
  .history-view .history-chart[data-daily="1"] { overflow-x: auto; }
  .history-view .history-chart[data-daily="1"] .history-column { font-size: .58rem; }
  .history-view .history-column { min-width: 0; text-align: center; font-size: .62rem; cursor: pointer; }
  .history-view [data-export] { display: inline-flex; align-items: center; justify-content: center;
    gap: 5px; min-width: 0; min-height: 44px; padding: 0 10px; flex: none; align-self: center;
    font-size: .78rem; }
  .history-view [data-export][disabled] { opacity: .55; }
  .history-view .history-export-note { margin: 0 0 6px; font-size: .78rem; color: var(--secondary-text-color); }
  .history-view .history-export-note a { color: var(--history-bar); text-decoration: underline; }
  .history-view .history-column:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; border-radius: 4px; }
  /* The ring hugs the bar, not the empty track above it, and it has to be painted
     above the stacked segments: an inset shadow sits behind them and disappears. */
  .history-view .history-column[data-selected] .history-bar {
    position: relative; border-radius: 4px 4px 0 0; }
  .history-view .history-column[data-selected] .history-bar::after {
    content: ""; position: absolute; inset: 0;
    border: 2px solid var(--primary-text-color, currentColor);
    border-radius: 4px 4px 0 0; pointer-events: none; }
  .history-view .history-column[data-selected] > span { color: var(--primary-text-color); font-weight: 700; }
  /* A day without a charge has no bar to ring, so the column answers in two smaller ways:
     the tick above the number takes the text colour, and the stub steps forward. */
  .history-view .history-column[data-selected] .history-track {
    border-bottom-color: var(--primary-text-color, currentColor); }
  .history-view .history-column[data-idle][data-selected] .history-bar::after { content: none; }
  .history-view .history-column[data-idle][data-selected] .history-track::before {
    left: 20%; right: 20%; height: 3px; opacity: 1;
    background: var(--primary-text-color, currentColor); }
  @media (hover: hover) {
    .history-view .history-column:hover .history-track {
      border-bottom-color: var(--secondary-text-color); }
    .history-view .history-column[data-idle]:hover .history-track::before { opacity: .75; }
  }
  .history-view .history-column > span { display: block; overflow: visible; white-space: nowrap; }
  /* Compact tile: numbers and a shape, nothing to click. */
  .history-view.history-compact { padding: 10px 12px 12px; }
  .history-view.history-compact .history-head { margin-bottom: 6px; align-items: baseline; }
  .history-view.history-compact .history-head h2 { font-size: .95rem; }
  .history-view.history-compact .hc-range { font-size: .72rem; color: var(--secondary-text-color); }
  .history-view.history-compact .history-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 6px; padding: 0; }
  .history-view.history-compact .history-kpi { padding: 4px 8px 6px; }
  .history-view.history-compact .history-kpi small { font-size: .64rem; }
  .history-view.history-compact .history-kpi b { font-size: 1.02rem; }
  .history-view.history-compact figure { margin: 8px 0 0; }
  .history-view.history-compact .history-figure-head { margin-bottom: 4px; }
  .history-view.history-compact figcaption { font-size: .68rem; }
  .history-view.history-compact .history-track { height: 56px; }
  /* A day without a charge still belongs to the timeline: a faint stub instead of a
     hole, so seven days do not look like four and thirty not like a blank field. */
  .history-view .history-track { position: relative; }
  .history-view .history-column[data-idle] .history-track::before {
    content: ""; position: absolute; bottom: 3px; left: 28%; right: 28%; height: 2px;
    border-radius: 1px; background: var(--secondary-text-color); opacity: .35;
  }
  .history-view.history-compact .history-column { cursor: default; }
  .history-view.history-compact [data-export],
  .history-view.history-compact .history-export-note { display: none; }
  .history-view.history-compact .history-column > span { display: none; }
  .history-view.history-compact .history-chart { padding-bottom: 0; overflow-x: hidden; }
  .history-view .history-track { height: 130px; display: flex; align-items: flex-end; border-bottom: 1px solid var(--divider-color); border-radius: 4px 4px 0 0; overflow: hidden; }
  .history-view .history-column[data-current] span { color: var(--primary-text-color); font-weight: 600; }
  /* Days after today have not happened: no stub (that would read "no charge"),
     a quieter label, so the week and the month still show their full length. */
  .history-view .history-column[data-future] .history-track::before { content: none; }
  .history-view .history-column[data-future] > span { opacity: .45; }
  .history-view .history-bar { width: 100%; display: flex; flex-direction: column-reverse; }
  .history-view .history-grid { background: var(--history-bar); }
  .history-view .history-pv { background: var(--success-color, var(--accent-color)); }
  .history-view .history-total { background: var(--secondary-text-color); }
  /* One bar per period: the paid part sits at the bottom, the avoided part on top.
     The full height is what the charge would have cost without the own PV. */
  .history-view .history-stack { display: flex; flex-direction: column-reverse; width: 100%; height: 100%; border-radius: 3px 3px 0 0; overflow: hidden; }
  .history-view .history-stack > div { width: 100%; min-height: 0; }
  .history-view .history-bar > div { box-shadow: inset 0 0 0 1px rgba(0, 0, 0, .18); }
  .history-view .history-slot { visibility: hidden; }
  .history-view .history-paid { background: var(--history-bar); }
  .history-view .history-avoided {
    background: repeating-linear-gradient(45deg, var(--success-color, var(--accent-color)) 0 2px, transparent 2px 4px);
    border: 1px solid var(--success-color, var(--accent-color)); border-bottom: 0;
  }
  .history-view .history-selection { min-height: 1.3em; margin-top: 8px; font-size: .8rem; color: var(--secondary-text-color); overflow-wrap: anywhere; }
  .history-view .history-selection b { color: var(--primary-text-color); font-weight: 600; font-variant-numeric: tabular-nums; }
  .history-view .history-list-wrap > summary {
    display: flex; align-items: center; gap: 8px; min-height: 44px; padding: 6px 0;
    border-top: 1px solid var(--divider-color); font-size: .82rem; cursor: pointer;
  }
  .history-view .history-list-wrap > summary::marker { color: var(--secondary-text-color); }
  .history-view .history-table { width: 100%; border-collapse: collapse; font-size: .84rem; font-variant-numeric: tabular-nums; }
  .history-view .history-table th {
    padding: 4px 5px; text-align: start; font-size: .66rem; font-weight: 500; letter-spacing: .02em;
    text-transform: uppercase; color: var(--secondary-text-color); border-bottom: 1px solid var(--divider-color);
  }
  .history-view .history-table td { padding: 0 5px; border-bottom: 1px solid var(--divider-color); }
  .history-view .history-table :is(th, td):first-child { padding-inline-start: 0; }
  .history-view .history-table :is(th, td):last-child { padding-inline-end: 0; }
  .history-view .history-table .num { text-align: end; white-space: nowrap; }
  .history-view .history-table [data-row] { cursor: pointer; }
  .history-view .history-table tr[data-open] td { border-bottom: 0; }
  /* Nothing follows the table: whatever comes next in the card draws its own line. */
  .history-view .history-table:last-child tbody tr:last-child td { border-bottom: 0; }
  .history-view .history-when {
    display: flex; align-items: center; gap: 4px; width: 100%; min-height: 48px; padding: 4px 0;
    border: 0; background: none; font-size: inherit; text-align: start;
  }
  .history-view .history-when small { display: block; line-height: 1.3; overflow-wrap: anywhere; }
  .history-view .history-chevron { flex: none; color: var(--secondary-text-color); transition: transform .15s; }
  .history-view [aria-expanded="true"] .history-chevron { transform: rotate(180deg); }
  .history-view .history-detail td { padding: 0 0 12px; }
  .history-view .history-table[aria-busy="true"] tbody { opacity: .5; }
  .history-view .history-pager { display: flex; align-items: center; justify-content: center; gap: 14px; margin-top: 8px;
    font-size: .8rem; color: var(--secondary-text-color); font-variant-numeric: tabular-nums; }
  .history-view .history-pager button { min-width: 48px; padding: 0; font-size: 1.15rem; line-height: 1; }
  .history-view button[aria-disabled="true"] { opacity: .4; cursor: default; }
  .history-view dl { display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 5px 10px; margin: 4px 0 10px; font-size: .78rem; }
  .history-view dt { color: var(--secondary-text-color); }
  .history-view dd { margin: 0; overflow-wrap: anywhere; }
  .history-view .history-flags { padding-left: 20px; font-size: .76rem; }
  .history-view .history-confirm { padding: 10px 0; font-size: .8rem; }
  .history-view .history-error { color: var(--error-color); }
  /* The card can be narrow in a wide dashboard, so measure the card, not the screen. */
  @container (max-width: 300px) {
    .history-view .history-table .wide { display: none; }
  }
  /* Without the savings three figures are left: one row, or two and a full-width one. */
  .history-view .history-kpis[data-count="3"] .history-kpi:last-child { grid-column: 1 / -1; }
  @container not (max-width: 400px) {
    .history-view .history-kpis[data-count="3"] { grid-template-columns: repeat(3, minmax(0, 1fr)); }
    .history-view .history-kpis[data-count="3"] .history-kpi:last-child { grid-column: auto; }
  }
  @container (max-width: 400px) {
    .history-view .history-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); row-gap: 10px; }
    .history-view .history-kpi:nth-child(3) { border-left: 0; padding-left: 0; }
    .history-view .history-kpi:nth-child(n+3) {
      border-top: 1px solid var(--divider-color); padding-top: 7px; margin-top: 2px;
    }
    .history-view .history-kpi { padding-right: 6px; }
    .history-view .history-track { height: 160px; }
    .history-view .history-kpi b { font-size: 1.28rem; }
    .history-view .history-metrics button { min-width: 48px; }
  }
`;

export class HistoryView {
  constructor(card, options = {}) {
    this.card = card;
    this.options = options;
    // A tile shows numbers and a shape, not a second full view: fewer elements, not
    // smaller type. Everything interactive stays in the full layout.
    this.compact = options.compact === true;
    this.period = options.period || "month";
    // "rolling" (default): the last 7 / 30 days and 12 months, a full chart on any day.
    // "calendar": this week, this month, this year, like the period sensors.
    this.window = options.window === "calendar" ? "calendar" : "rolling";
    this.vehicle = options.vehicle || "";
    // "energy" shows kWh per month, "cost" shows paid and avoided money.
    this.metric = options.metric === "cost" ? "cost" : "energy";
    this.savings = options.show_savings !== false;
    this.pageSize = options.page_size || PAGE_SIZE;
    // One page of charges: the rows on screen, where it starts and how many there are.
    this.sessions = [];
    this.openRows = new Set();
    this.confirming = null;
    this.turn = 0;
    this.months = [];
    this.exporting = false;
    this.exportResult = null;
    this.exportError = "";
    this.exportExpired = false;
    this._expiryTimer = null;
    this.offset = 0;
    this.count = 0;
    this.revision = 0;
    this.closed = false;
    this.loading = false;
  }

  t(key) {
    const language = (this.card._hass?.locale?.language || this.card._hass?.language || "en").slice(0, 2);
    return (STRINGS[language] || STRINGS.en)[key] || this.card._t(key);
  }

  fmt(value, digits = 2) { return numeric(value) ? this.card._fmt(value, digits) : "–"; }
  money(value) { return numeric(value) ? `${this.fmt(value)} €` : "–"; }

  // Reuse the card's device selection, but do history discovery only while open.
  sources() {
    const { _hass: hass, _entities: entities, _config: config } = this.card;
    const registry = hass.entities || {};
    const anchor = registry[entities.session_energy] || registry[entities.grid_power];
    const entryOf = item => item?.config_entry_id || String(item?.unique_id || "").match(/^(.*)_(?:evse_session_energy|grid_power_total|history_(?:week|month|year|total))$/)?.[1] || null;
    const anchorEntry = entryOf(anchor);
    const entryId = config.entry_id || anchorEntry || null;
    const sensors = {};
    const found = [];
    for (const period of PERIODS) {
      const role = `history_${period}`;
      const mapped = config.entities?.[role];
      const candidates = Object.values(registry).filter(item => item.platform === "ems_home" &&
        item.entity_id?.startsWith("sensor.") &&
        (item.translation_key === role || String(item.unique_id || "").endsWith(`_${role}`)) &&
        (!entryId || !entryOf(item) || entryOf(item) === entryId) &&
        (!anchor?.device_id || item.device_id === anchor.device_id));
      const id = mapped || (candidates.length === 1 ? candidates[0].entity_id : null) ||
        (!anchor?.device_id && !entryId ? Object.keys(hass.states).find(id => id.startsWith("sensor.") && id.includes("ems_home") && id.endsWith(`_${role}`)) : null);
      sensors[period] = hass.states[id];
      if (id) found.push(id);
    }
    // A single device cannot be confused with another one. With several devices the
    // mapping is only trusted when it can be proven: an explicit anchor, period
    // sensors that all sit on one entry, or a complete explicit mapping plus entry.
    const devices = new Set(Object.values(registry)
      .filter(item => item.platform === "ems_home" && item.device_id)
      .map(item => item.device_id));
    sensors.singleDevice = devices.size <= 1;
    sensors.explicit = PERIODS.every(period => Boolean(config.entities?.[`history_${period}`]));
    const oneDevice = found.length > 0 && new Set(found.map(id => registry[id]?.device_id || null)).size === 1;
    const derivedEntry = oneDevice ? entryOf(registry[found[0]]) : null;
    sensors.entryId = entryId || derivedEntry || null;
    sensors.trusted = sensors.singleDevice ||
      Boolean(anchorEntry || derivedEntry || (sensors.explicit && sensors.entryId)) ||
      // Without an anchor, a complete mapping that spans one device is still provable.
      (sensors.explicit && oneDevice);
    return sensors;
  }

  open() {
    this.normal = this.card.shadowRoot.querySelector("ha-card > .wrap");
    if (this.normal) this.normal.hidden = true;
    this.panel = document.createElement("section");
    this.panel.className = "history-view";
    this.style = document.createElement("style");
    this.style.textContent = VIEW_STYLES;
    this.card.shadowRoot.appendChild(this.style);
    (this.normal?.parentNode || this.card.shadowRoot.querySelector("ha-card")).appendChild(this.panel);
    this.panel.innerHTML = `
      <div class="history-head"><h2>${esc(this.t("history"))}</h2>
        <button data-close aria-label="${esc(this.t("close"))}">×</button>
        <div class="history-periods" role="group" aria-label="${esc(this.t("history"))}">
          ${PERIODS.map(p => `<button data-period="${p}" aria-pressed="${p === this.period}">${esc(this.t(p))}</button>`).join("")}
        </div></div>

      <label class="history-filter" hidden><span></span> <select data-vehicle></select></label>
      <div class="history-kpis"></div><div class="history-note" data-kpi-note></div>
      <figure>
        <div class="history-figure-head"><figcaption></figcaption>
          ${this.options.show_export === false ? "" : `<button data-export aria-label="${esc(this.t("export_csv"))}" title="${esc(this.t("export_csv"))}"><svg viewBox="0 0 24 24" width="17" height="17"
            aria-hidden="true"><path d="M12 3v10m0 0 4-4m-4 4-4-4M5 19h14" fill="none"
            stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg><span aria-hidden="true">CSV</span></button>`}
          <div class="history-metrics" role="group" aria-label="${esc(this.t("chart_unit"))}">
            <button data-metric="energy" aria-pressed="${this.metric === "energy"}" aria-label="${esc(this.t("unit_energy"))}">kWh</button>
            <button data-metric="cost" aria-pressed="${this.metric === "cost"}" aria-label="${esc(this.t(this.savings ? "unit_cost" : "kpi_cost"))}">€</button>
          </div></div>
        <div class="history-chart"></div>
        <div class="history-step" data-step hidden>
          <button data-dir="-1" aria-label="${esc(this.t("previous_day"))}">‹</button>
          <span data-step-label></span>
          <button data-dir="1" aria-label="${esc(this.t("next_day"))}">›</button>
        </div>
        <div class="history-legend"></div>
        <p class="history-export-note" data-export-note role="status" hidden></p>
        <div class="history-selection" data-selection aria-live="polite"></div>
        <div class="history-note" data-chart-note></div></figure>
      <p data-status role="status"></p><button data-retry hidden></button>
      <details class="history-list-wrap" data-list-wrap><summary data-list-summary></summary>
        <div class="history-list"></div></details>`;
    this.panel.querySelector("[data-list-wrap]").addEventListener("toggle", event => {
      if (event.target.open) this.renderList();
    });
    this.bindSessions(this.panel.querySelector(".history-list"));
    this.hideParts();
    const exportButton = this.panel.querySelector("[data-export]");
    if (exportButton) exportButton.onclick = () => this.exportCsv();
    const close = this.panel.querySelector("[data-close]");
    close.onclick = () => this.close();
    close.hidden = Boolean(this.options.standalone);
    if (this.options.chartOnly) this.panel.querySelector(".history-filter").remove();
    // The session list is an advanced view, not part of the first screen.
    if (this.options.show_sessions !== true) this.panel.querySelector("[data-list-wrap]").remove();
    this.panel.querySelectorAll("[data-period]").forEach(button => {
      button.onclick = () => { this.period = button.dataset.period; this.update(false); this.load(); };
    });
    this.panel.querySelectorAll("[data-metric]").forEach(button => {
      button.onclick = () => {
        if (this.metric === button.dataset.metric) return;
        this.metric = button.dataset.metric;
        this.update(false);
      };
    });
    const vehicle = this.panel.querySelector("[data-vehicle]");
    if (vehicle) vehicle.onchange = event => {
      this.vehicle = event.target.value;
      this.update(false);
      this.load();
    };
    const chart = this.panel.querySelector(".history-chart");
    if (!this.compact) {
    chart.addEventListener("pointerdown", event => {
      this.dragStart = {x: event.clientX, y: event.clientY};
    }, {passive: true});
    chart.addEventListener("pointercancel", () => { this.dragStart = null; }, {passive: true});
    // A tap selects a bucket; a drag scrolls the chart and must not select.
    chart.addEventListener("click", event => {
      const column = event.target.closest?.(".history-column");
      if (!column) return;
      const dx = this.dragStart ? event.clientX - this.dragStart.x : 0;
      const dy = this.dragStart ? event.clientY - this.dragStart.y : 0;
      this.dragStart = null;
      // A scroll gesture moves in either direction; only a still finger selects.
      if (Math.hypot(dx, dy) > 8) return;
      this.pick(Number(column.dataset.index));
    });
    chart.addEventListener("keydown", event => {
      const column = event.target.closest?.(".history-column");
      if (!column) return;
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        this.pick(Number(column.dataset.index));
        return;
      }
      const count = chart.querySelectorAll(".history-column").length;
      const at = Number(column.dataset.index);
      const target = {ArrowLeft: at - 1, ArrowRight: at + 1, Home: 0, End: count - 1}[event.key];
      if (target === undefined) return;
      event.preventDefault();
      const next = Math.min(count - 1, Math.max(0, target));
      this.selectIndex(next);
      const focus = chart.querySelector(`.history-column[data-index="${next}"]`);
      focus?.focus();
      focus?.scrollIntoView({block: "nearest", inline: "nearest"});
    });
    this.panel.querySelectorAll("[data-dir]").forEach(button => {
      button.onclick = () => this.step(Number(button.dataset.dir));
    });
    }
    this.panel.querySelector("[data-retry]").onclick = () => this.load({offset: this.offset});
    if (this.compact) this.reduce();
    this.update(false);
    this.load();
    if (typeof ResizeObserver === "function") {
      this.resizeObserver = new ResizeObserver(() => this.scrollToNewest());
      this.resizeObserver.observe(this.panel);
    }
    if (!this.options.standalone) close.focus();
  }

  hideParts() {
    for (const [part, selector] of Object.entries(PARTS)) {
      if (!selector || this.options[part] !== false) continue;
      this.panel.querySelectorAll(selector).forEach(node => { node.hidden = true; });
    }
  }

  reduce() {
    // Turn the full view into a tile: no tabs, no arrows, no selection, no list.
    this.panel.classList.add("history-compact");
    for (const selector of [
      ".history-periods", ".history-filter", "[data-close]", ".history-metrics",
      "[data-step]", "[data-chart-note]", "[data-selection]", ".history-legend",
      "[data-list-wrap]", "[data-kpi-note]",
    ]) {
      this.panel.querySelectorAll(selector).forEach(node => node.remove());
    }
    const head = this.panel.querySelector(".history-head");
    const range = document.createElement("span");
    range.className = "hc-range";
    head?.appendChild(range);
    const chart = this.panel.querySelector(".history-chart");
    if (chart) {
      chart.setAttribute("role", "img");
      // Not a control any more: no tab stops, no fake buttons.
      chart.removeAttribute("aria-label");
    }
  }

  periodLabel(period = this.period) {
    // Rolling windows say how far back they reach; the total has no window to name.
    return this.window === "rolling" && period !== "total" ? this.t(`roll_${period}`) : this.t(period);
  }

  /** The server's answer for the period and car on screen, or null while it loads. */
  windowAnswer() {
    const answer = this.windowData;
    return answer && answer.key === `${this.period}|${this.vehicle}` ? answer : null;
  }

  compactRange(attrs) {
    // "Woche · 17.–23.11." is the one line of orientation the tile keeps.
    const label = this.periodLabel();
    const bounds = this.window === "rolling" ? (this.windowAnswer()?.range || {})
      : {start: attrs.period_start, end: attrs.period_end};
    const start = bounds.start ? new Date(bounds.start) : null;
    const end = bounds.end ? new Date(bounds.end) : null;
    const locale = this.card._hass?.locale?.language || "en";
    if (!start || Number.isNaN(start.getTime())) return label;
    const day = date => date.toLocaleDateString(locale, {day: "numeric", month: "numeric"});
    // period_end is exclusive: step one millisecond back, not a day, or a DST change
    // would drop the last day (23.–29.03. would read 23.–28.03.).
    const last = end && !Number.isNaN(end.getTime()) ? new Date(end.getTime() - 1) : null;
    return last ? `${label} · ${day(start)}–${day(last)}` : label;
  }

  close() {
    this.closed = true;
    ++this.revision;
    if (this._expiryTimer) { clearTimeout(this._expiryTimer); this._expiryTimer = null; }
    this.resizeObserver?.disconnect();
    this.resizeObserver = null;
    this.panel?.remove();
    this.style?.remove();
    if (this.normal) this.normal.hidden = false;
    this.card._history = null;
    if (this.card.isConnected) {
      this.card.hass = this.card._hass;
      this.card.shadowRoot.querySelector("[data-history]")?.focus();
    }
  }

  update(refresh = true) {
    if (this.closed || !this.panel) return;
    this.source = this.sources();
    this.panel.dataset.dark = this.card._hass?.themes?.darkMode ? "1" : "0";
    const sensor = this.source[this.period];
    const attrs = sensor?.attributes || {};
    this.loadError = Boolean(attrs.load_error);
    this.unavailable = sensor?.state === "unavailable" || sensor?.state === "unknown";
    // The chart covers every month, so a change in any period sensor must invalidate
    // the view — not only a change in the currently selected KPI period.
    const sourceSignature = JSON.stringify([
      this.source.entryId, this.period, this.vehicle,
      PERIODS.map(period => [this.source[period]?.state, this.source[period]?.attributes]),
    ]);
    const changed = this.sourceSignature !== undefined && sourceSignature !== this.sourceSignature;
    this.sourceSignature = sourceSignature;
    // Rolling windows have no sensor: the figures come with the chart's own answer,
    // summed by the server over exactly the bars below them.
    const rolling = this.window === "rolling";
    const answer = rolling ? this.windowAnswer() : null;
    const waiting = rolling && !answer;
    const vehicles = rolling
      ? Object.fromEntries((this.windowData?.vehicles || []).map(name => [name, {}]))
      : attrs.by_vehicle || {};
    const select = this.panel.querySelector("[data-vehicle]");
    // Preserve an active filter even when its vehicle has no charges in this period.
    const names = [...new Set([...Object.keys(vehicles), ...(this.vehicle ? [this.vehicle] : [])])];
    const signature = JSON.stringify([names, this.t("all")]);
    if (select && this.vehicleSignature !== signature) {
      this.vehicleSignature = signature;
      select.innerHTML = `<option value="">${esc(this.t("all"))}</option>` + names.map(name => `<option value="${esc(name)}">${esc(name)}</option>`).join("");
    }
    if (select) {
      select.value = this.vehicle;
      select.parentNode.hidden = names.length === 0 || this.options.show_cars === false;
      select.previousElementSibling.textContent = this.t("vehicle");
    }
    const values = rolling ? (answer?.totals || {})
      : this.vehicle ? (vehicles[this.vehicle] || {sessions: 0, energy_kwh: 0}) : {
        ...attrs, energy_kwh: Number.parseFloat(sensor?.state),
      };
    const average = rolling ? values.avg_kwh
      : this.vehicle ? (values.sessions ? values.energy_kwh / values.sessions : 0) : attrs.avg_kwh;
    // Units live in the label, so the four values stay one line and the average
    // becomes a shared footnote instead of stretching a single tile.
    const kpis = this.compact
      ? (this.metric === "cost"
        ? [["cost", this.t("kpi_cost"), this.money(values.cost), ""],
           this.savings ? ["saved", this.t("kpi_saved"), this.money(values.saved), ""]
             : ["energy", this.t("kpi_energy"), this.fmt(values.energy_kwh, 1), ""]]
        : [["energy", this.t("kpi_energy"), this.fmt(values.energy_kwh, 1), ""],
           ["sessions", this.t("sessions"), this.fmt(values.sessions, 0), ""]])
      : [
        ["sessions", this.t("sessions"), this.fmt(values.sessions, 0), ""],
        ["energy", this.t("kpi_energy"), this.fmt(values.energy_kwh, 1), ""],
        ["cost", this.t("kpi_cost"), this.money(values.cost), ""],
        ...(this.savings ? [["saved", this.t("kpi_saved"), this.money(values.saved), ""]] : []),
      ];
    const html = kpis.map(([key, label, value, sub]) => `<div class="history-kpi" data-kpi="${key}"><small>${esc(label)}</small><b>${esc(this.loadError || this.unavailable || waiting ? "–" : value)}</b><small>${esc(this.loadError || this.unavailable || waiting ? "" : sub)}</small></div>`).join("");
    const tiles = this.panel.querySelector(".history-kpis");
    if (tiles.innerHTML !== html) tiles.innerHTML = html;
    tiles.dataset.count = kpis.length;
    const average_note = values.sessions
      ? this.t("average").replace("{value}", this.fmt(average, 1)) : "";
    // Per car the saving is only missing for the sensor figures; the window's own
    // totals are summed from the sessions and carry it.
    const priced = rolling ? values : attrs;
    const partial_note = this.vehicle && !rolling && this.savings ? this.t("vehicle_saved") :
      numeric(priced.priced_sessions) && priced.priced_sessions < priced.sessions ? this.t("partial") : "";
    // The bars cover the same calendar period and the same vehicle as these figures,
    // so the note only carries what the numbers themselves cannot say.
    const note = this.panel.querySelector("[data-kpi-note]");
    if (note) note.textContent = [average_note, partial_note].filter(Boolean).join(" · ");
    this.panel.querySelector("h2").textContent = this.options.title ?? this.t(this.options.chartOnly ? "analysis" : "history");
    this.panel.querySelector("[data-close]")?.setAttribute("aria-label", this.t("close"));
    if (this.compact) {
      const range = this.panel.querySelector(".hc-range");
      if (range) range.textContent = this.compactRange(attrs);
      const chart = this.panel.querySelector(".history-chart");
      if (chart) {
        chart.setAttribute("aria-label", (this.metric === "cost"
          ? this.t(this.savings ? "compact_summary" : "compact_summary_paid")
            .replace("{period}", this.periodLabel())
            .replace("{cost}", this.money(values.cost))
            .replace("{saved}", this.money(values.saved))
          : this.t("compact_summary_energy")
            .replace("{period}", this.periodLabel())
            .replace("{energy}", this.fmt(values.energy_kwh, 1))
            .replace("{sessions}", this.fmt(values.sessions, 0))));
      }
    }
    this.panel.querySelectorAll("[data-period]").forEach(button => {
      button.textContent = this.periodLabel(button.dataset.period);
      button.setAttribute("aria-pressed", String(button.dataset.period === this.period));
    });
    this.panel.querySelectorAll("[data-metric]").forEach(button => {
      button.setAttribute("aria-pressed", String(button.dataset.metric === this.metric));
    });
    this.panel.querySelector("[data-retry]").textContent = this.t("retry");
    this.renderChart();
    this.status();
    if (refresh && changed && !this.deleting) this.load({offset: this.offset, keep: true});
  }

  exportRange() {
    // The file covers what the chart and the figures show, with the bounds the server
    // computed in its own time zone: the rolling window it answered, or the calendar
    // period of the period sensor.
    if (this.period === "total") return null;  // everything the store still holds
    if (this.window === "rolling") {
      const range = this.windowAnswer()?.range;
      return range?.start && range?.end ? {start: range.start, end: range.end} : null;
    }
    const attrs = this.source?.[this.period]?.attributes || {};
    if (!attrs.period_start || !attrs.period_end) return null;
    return {start: attrs.period_start, end: attrs.period_end};
  }

  rangeLabel(range) {
    if (!range) return this.t("total");
    const locale = this.card._hass?.locale?.language || "en";
    const day = date => date.toLocaleDateString(locale, {day: "numeric", month: "numeric"});
    const start = new Date(range.start);
    // The end is exclusive: step back a millisecond, not a day, or a DST week loses a day.
    const last = new Date(new Date(range.end).getTime() - 1);
    if (Number.isNaN(start.getTime()) || Number.isNaN(last.getTime())) return this.t(this.period);
    return `${day(start)}–${day(last)}`;
  }

  warningLabel(warnings) {
    if (!Array.isArray(warnings) || !warnings.length) return "";
    if (warnings.includes("archived_details_unavailable")) return this.t("export_archived");
    if (warnings.includes("incomplete_records_skipped")) return this.t("export_skipped");
    if (warnings.includes("no_sessions_in_range")) return this.t("export_empty");
    return "";
  }

  scheduleExpiry(expiresAt) {
    if (this._expiryTimer) clearTimeout(this._expiryTimer);
    const ms = expiresAt ? new Date(expiresAt).getTime() - Date.now() : 0;
    if (!(ms > 0)) {
      // A link that is already dead must not look clickable.
      this.exportResult = null;
      this.exportExpired = true;
      this.renderExport();
      return;
    }
    this._expiryTimer = setTimeout(() => {
      this.exportResult = null;
      this.exportExpired = true;
      this.renderExport();
    }, Math.min(ms, 2147483647));
  }

  async exportCsv() {
    // The entity button runs on the server, so it cannot start a download. Here the
    // click is ours: ask for a signed link and hand the browser an anchor.
    const button = this.panel.querySelector("[data-export]");
    if (this.exporting || !button) return;
    const range = this.exportRange();
    const data = {format: "csv"};
    if (range) { data.start = range.start; data.end = range.end; }
    if (this.vehicle) data.vehicle = this.vehicle;
    if (this.source.entryId) data.entry_id = this.source.entryId;
    const token = (this.exportToken = (this.exportToken || 0) + 1);
    this.exporting = true;
    this.exportError = "";
    this.exportExpired = false;
    this.renderExport();
    try {
      const answer = await this.card._hass.callService(
        "ems_home", "export_history", data, undefined, false, true);
      const result = answer?.response ?? answer;
      if (!result?.url) throw new Error(this.t("export_failed"));
      // The download belongs to the click, so it always starts; the note only stays if
      // the period did not move on while the file was being written.
      this.triggerDownload(result.url);
      // The card may be closed or reused by now; a late answer must not add a timer.
      if (this.closed || !this.panel?.isConnected || this.exportToken !== token) return;
      this.exportResult = {
        ...result,
        range: this.rangeLabel(range),
        warning: this.warningLabel(result.warnings),
      };
      this.scheduleExpiry(result.expires_at);
    } catch (error) {
      if (this.exportToken !== token) return;
      this.exportError = String(error?.message || error);
    } finally {
      if (this.exportToken === token) {
        this.exporting = false;
        this.renderExport();
      }
    }
  }

  triggerDownload(url) {
    // Same origin and a signed path: an anchor with download saves the file without
    // leaving the dashboard and without a popup blocker guessing.
    const link = document.createElement("a");
    link.href = url;
    link.download = "ems-home-history.csv";
    link.rel = "noopener";
    link.hidden = true;
    (this.panel || document.body).appendChild(link);
    link.click();
    link.remove();
  }

  renderExport() {
    const button = this.panel.querySelector("[data-export]");
    const note = this.panel.querySelector("[data-export-note]");
    if (!note) return;
    if (!button) { note.hidden = true; note.textContent = ""; return; }
    button.disabled = this.exporting;
    button.setAttribute("aria-busy", this.exporting ? "true" : "false");
    if (this.exporting) {
      note.textContent = this.t("export_running");
      note.hidden = false;
      return;
    }
    if (this.exportError) {
      note.textContent = `${this.t("export_failed")} ${this.exportError}`;
      note.hidden = false;
      return;
    }
    const result = this.exportResult;
    if (!result && this.exportExpired) {
      note.textContent = this.t("export_expired");
      note.hidden = false;
      return;
    }
    if (!result) {
      note.hidden = true;
      note.textContent = "";
      return;
    }
    let until = "";
    if (result.expires_at) {
      const locale = this.card._hass?.locale?.language || "en";
      until = new Date(result.expires_at).toLocaleTimeString(locale, {
        hour: "2-digit", minute: "2-digit",
      });
    }
    const text = this.t("export_ready")
      .replace("{rows}", String(result.rows ?? 0))
      .replace("{range}", result.range || "")
      .replace("{until}", until)
      + (result.warning ? ` ${result.warning}` : "");
    const link = document.createElement("a");
    link.href = result.url;
    link.download = "ems-home-history.csv";
    link.rel = "noopener";
    link.textContent = this.t("export_link");
    note.textContent = `${text} `;
    note.appendChild(link);
    note.hidden = false;
  }

  status() {
    const status = this.panel.querySelector("[data-status]");
    status.textContent = this.loadError ? this.t("load_error") : this.unavailable ? this.t("unavailable_history") : this.error ? this.t(this.error) :
      this.loading ? this.t("loading") : this.sessions.length === 0 &&
        !this.months.some(month => Number(month.sessions || 0) > 0) ? this.t("empty") : "";
    status.classList.toggle("history-error", this.loadError || this.unavailable || Boolean(this.error));
    this.panel.querySelector("[data-retry]").hidden = !this.error || this.loadError;
  }

  async service(service, data) {
    // HA's response-only services require return_response over the WebSocket API.
    const result = await this.card._hass.callWS({
      type: "call_service", domain: "ems_home", service, service_data: data, return_response: true,
    });
    return result?.response;
  }

  /** Read the window on screen. `keep` leaves the rows until the answer replaces them. */
  async load({offset = 0, keep = false} = {}) {
    if (this.closed) return;
    const revision = ++this.revision;
    this.loading = true;
    this.error = null;
    this.resetPage(keep);
    this.exportResult = null;
    this.exportError = "";
    this.exportExpired = false;
    this.exportToken = (this.exportToken || 0) + 1;  // a late answer belongs to the old period
    if (this._expiryTimer) { clearTimeout(this._expiryTimer); this._expiryTimer = null; }
    this.renderExport();
    this.renderList();
    this.status();
    if (this.loadError || this.unavailable) { this.loading = false; this.status(); return; }
    const sensor = this.source[this.period];
    const attrs = sensor?.attributes || {};
    // Without a list one row is enough: the figures and bars come from the totals.
    const data = {limit: this.options.show_sessions === true ? this.pageSize : 1, offset};
    // The bars cover the same calendar period and the same car as the figures above
    // them: a week and a month by day, a year and the total by month.
    data.period = this.period;
    if (this.window === "rolling") data.window = "rolling";
    this.resolution = this.period === "week" || this.period === "month" ? "day" : "month";
    if (this.source.entryId) data.entry_id = this.source.entryId;
    // Missing period sensors must not silently show another period's list, and with
    // several devices an unprovable mapping must not mix two histories.
    // A rolling window needs no sensor bounds: the server sets the window itself.
    const calendar = this.window !== "rolling";
    if (!this.source.trusted || !sensor ||
        (calendar && this.period !== "total" && (!attrs.period_start || !attrs.period_end))) {
      this.error = "target_error";
      this.loading = false;
      this.status();
      return;
    }
    if (calendar && this.period !== "total") { data.start = attrs.period_start; data.end = attrs.period_end; }
    if (this.vehicle) data.vehicle = this.vehicle;
    this.query = data;
    try {
      const response = await this.service("get_history", data);
      if (this.closed || revision !== this.revision) return;
      if (!Array.isArray(response?.sessions) || !Array.isArray(response?.months) || !numeric(response.count)) throw new Error("Invalid history response");
      this.takePage(response, offset);
      this.months = response.months;
      this.buckets = Array.isArray(response.buckets) ? response.buckets : response.months;
      this.windowData = {key: `${this.period}|${this.vehicle}`, totals: response.totals || null,
        range: response.range || null, vehicles: Array.isArray(response.vehicles) ? response.vehicles : []};
      // Rolling figures arrive with this answer, so paint them now, without a reload.
      if (this.window === "rolling") this.update(false);
      this.renderChart();
      this.renderList();
    } catch {
      if (!this.closed && revision === this.revision) this.error = "error";
    } finally {
      if (!this.closed && revision === this.revision) { this.loading = false; this.status(); }
    }
  }

  renderChart() {
    // "energy" splits the bar into grid and PV, where detailed months allow it.
    // "cost" draws two separate bars per month — paid and avoided — because a saving
    // is not an expense and the stored cost already contains the PV tariff.
    const money = this.metric === "cost";
    const daily = this.resolution === "day";
    const all = this.buckets || this.months;
    const months = all;
    // Paid and avoided money are two separate facts on one shared axis: `cost`
    // already contains the PV tariff, so they must never be stacked or summed.
    const paid = month => (numeric(month.cost) ? Math.max(0, month.cost) : 0);
    const avoided = month => (this.savings && numeric(month.saved) ? Math.max(0, month.saved) : 0);
    // One bar per period: paid at the bottom, the avoided part on top, so the full
    // height is what the charge would have cost without the own PV.
    const value = month => (money ? paid(month) + avoided(month) : Math.max(0, month.energy_kwh || 0));
    const max = Math.max(0, ...months.map(value));
    const keyOf = month => month.key || month.month || month.day || "";
    // The server marks the bucket holding today; an answer without the flag (a
    // response built by hand, an older service) falls back to the newest bucket.
    const flagged = months.findIndex(month => month.current === true);
    const currentIndex = flagged >= 0 ? flagged : months.length - 1;
    const html = months.map((month, index) => {
      const total = value(month);
      const height = max ? total / max * 100 : 0;
      const split = numeric(month.energy_grid_kwh) && numeric(month.energy_pv_kwh);
      let label = `${keyOf(month)}: ${this.fmt(total, 1)} ${money ? "€" : "kWh"}`;
      let bars;
      if (money) {
        const costs = paid(month), savings = avoided(month);
        // A missing amount is unknown, never zero: it draws no bar and says so.
        const idle = Number(month.sessions) === 0;
        const knownCost = numeric(month.cost) || idle, knownSaved = numeric(month.saved) || idle;
        // An idle day has a real 0 €, but no bar to draw.
        const spent = !idle && knownCost ? costs : 0;
        const avoidedPart = !idle && knownSaved ? savings : 0;
        const sum = spent + avoidedPart;
        label = `${keyOf(month)} · ${this.t("paid")}: ${knownCost ? this.money(costs) : this.t("unknown")}` +
          (this.savings ? ` · ${this.t("avoided")}: ${knownSaved ? this.money(savings) : this.t("unknown")}` : "") +
          (this.savings && knownCost && knownSaved ? ` · ${this.t("stack_total")}: ${this.money(costs + savings)}` : "") +
          (idle ? ` · ${this.t("no_sessions")}` : "");
        // The two segments fill their own bar: their shares add up to 100 %.
        bars = sum > 0
          ? `<div class="history-stack">${
            spent > 0 ? `<div class="history-paid" style="flex:0 0 ${(spent / sum * 100).toFixed(2)}%"></div>` : ""
          }${this.savings ? `<div class="history-avoided" style="flex:1 1 auto"></div>` : ""}</div>`
          : "";
      } else if (split) {
        label += ` · ${this.t("grid")}: ${this.fmt(month.energy_grid_kwh, 1)} · ${this.t("pv")}: ${this.fmt(month.energy_pv_kwh, 1)}`;
        bars = `<div class="history-grid" style="height:${total ? month.energy_grid_kwh / total * 100 : 0}%"></div><div class="history-pv" style="height:${total ? month.energy_pv_kwh / total * 100 : 0}%"></div>`;
      } else {
        bars = `<div class="history-total" style="height:100%"></div>`;
      }
      const date = new Date(`${keyOf(month).slice(0, 10)}T12:00:00`);
      const locale = this.card._hass?.locale?.language || "en";
      // Seven days fit seven labels; thirty do not, so those get every fifth and the
      // newest. Three labels in a week read as "the rest has no data".
      const every = months.length <= 10 ? 1 : 5;
      // A week reads by weekday (Mo, Di …); a month by date, every fifth plus today.
      const tick = Number.isNaN(date.getTime()) ? keyOf(month)
        : daily && months.length <= 7 ? date.toLocaleDateString(locale, {weekday: "short"})
        : daily ? (index % every === 0 || index === currentIndex ? String(date.getDate()) : "")
        : (months.length > 12 || this.window === "rolling") && index > 0 && date.getMonth() === 0
          ? date.toLocaleDateString(locale, {month: "short", year: "2-digit"})
          : date.toLocaleDateString(locale, {month: "short"});
      const pressed = index === this.selectedIndex;
      const controls = this.compact ? "" : ` role="button" tabindex="-1" aria-pressed="${pressed}"${pressed ? " data-selected" : ""} aria-label="${esc(label)}"`;
      // An empty day is a fact, not a gap: mark it in every layout, not only the tile.
      const idleAttr = Number(month.sessions || 0) === 0 ? " data-idle" : "";
      const futureAttr = month.future === true ? " data-future" : "";
      return `<div class="history-column"${controls} data-index="${index}" title="${esc(label)}"${index === currentIndex ? " data-current" : ""}${idleAttr}${futureAttr}>
        <div class="history-track"><div class="history-bar" style="height:${height}%">${bars}</div></div><span>${esc(tick)}</span></div>`;
    }).join("");
    this.selectionLabels = months.map(month => this.describeBucket(month));
    const chart = this.panel.querySelector(".history-chart");
    // Rebuild only when the data changed. Comparing innerHTML rebuilt the columns on
    // every selection change (the toggled attributes differ from the template) and
    // dropped keyboard focus with them.
    const signature = JSON.stringify([this.metric, this.resolution, months.map(month => [
      keyOf(month), value(month), month.sessions, month.energy_grid_kwh,
      month.energy_pv_kwh, month.cost, month.saved,
    ])]);
    const focused = chart.querySelector(".history-column:focus")?.dataset.index;
    if (this.chartSignature !== signature) {
      this.chartSignature = signature;
      chart.innerHTML = html;
      if (focused !== undefined) {
        chart.querySelector(`.history-column[data-index="${focused}"]`)?.focus();
      }
    }
    chart.dataset.money = money ? "1" : "0";
    chart.dataset.daily = daily ? "1" : "0";
    // A new period (or a new set of days) starts on today, not on the last column: in
    // a calendar week or month the last column usually lies in the future.
    const keys = months.map(keyOf).join("|");
    if (this.chartKeys !== keys) {
      this.chartKeys = keys;
      this.selectedIndex = currentIndex;
    }
    if (!Number.isInteger(this.selectedIndex) || this.selectedIndex >= months.length) {
      this.selectedIndex = currentIndex;
    }
    this.currentIndex = currentIndex;
    this.chartMonths = months;
    this.selectIndex(this.selectedIndex);
    // Two bars per month need a readable minimum; below that the chart scrolls.
    // A day is narrow too: without a minimum its two-digit label is cut off.
    // A tile fits all bars: 30 days at 320 px must not need a scrollbar.
    const minimum = this.compact ? 3 : (money ? 30 : (daily ? 12 : 0));
    chart.style.gridTemplateColumns = `repeat(${Math.max(1, months.length)}, minmax(${minimum}px, 1fr))`;
    const caption = this.t(daily
      ? (!money ? "chart_days" : this.savings ? "chart_cost_days" : "chart_paid_days")
      : (!money ? "chart_months" : this.savings ? "chart_cost" : "chart_paid")).replace("{range}", this.chartRange(months));
    // The bars follow the vehicle filter, so the caption names the car.
    this.panel.querySelector("figcaption").textContent =
      this.vehicle ? `${caption} · ${this.vehicle}` : caption;
    const legend = this.panel.querySelector(".history-legend");
    const items = money
      // One solid colour that the caption already names needs no legend.
      ? (this.savings ? [[this.t("paid"), "paid"], [this.t("avoided"), "avoided"]] : [])
      : (months.some(month => numeric(month.energy_grid_kwh)) ? [[this.t("grid"), "grid"], [this.t("pv"), "pv"]] : []);
    if (legend) legend.innerHTML = items.map(([name, key]) => `<span><i class="${key}"></i>${esc(name)}</span>`).join("") +
      (money && this.savings ? `<span class="history-stack-note">${esc(this.t("stack_note"))}</span>` : "");
    this.scrollToNewest();
    const anyMoney = months.some(month => numeric(month.cost) || numeric(month.saved));
    // A day without a charge has no cost either; that is not missing data. Only warn
    // when a day charged and still has no money.
    const chargedWithoutCost = months.some(
      month => Number(month.sessions || 0) > 0 && !numeric(month.cost),
    );
    const anySessions = months.some(month => Number(month.sessions || 0) > 0);
    const chartNote = this.panel.querySelector("[data-chart-note]");
    if (chartNote) chartNote.textContent = money
      ? (!anySessions ? ""
        : !anyMoney ? this.t("no_money")
        : chargedWithoutCost
          ? this.t(daily ? "cost_partial_days" : "cost_partial")
          : "")
      : (all.every(month => !numeric(month.energy_grid_kwh))
        ? this.t("total_only")
        : all.some(month => !numeric(month.energy_grid_kwh)) ? this.t("split_partial") : "");
  }

  step(direction) {
    const count = this.selectionLabels?.length || 0;
    if (count === 0) return;
    const from = Number.isInteger(this.selectedIndex) ? this.selectedIndex : count - 1;
    const next = Math.min(count - 1, Math.max(0, from + direction));
    this.selectIndex(next);
    this.panel.querySelector(".history-column[data-selected]")
      ?.scrollIntoView({block: "nearest", inline: "nearest"});
  }

  pick(index) {
    this.selectIndex(this.selectedIndex === index ? null : index);
  }

  refreshStep() {
    const box = this.panel?.querySelector("[data-step]");
    if (!box) return;
    const months = this.chartMonths || [];
    const daily = this.resolution === "day";
    box.hidden = !daily || months.length === 0;
    const label = this.panel.querySelector("[data-step-label]");
    const selected = months[this.selectedIndex];
    if (label) label.textContent = selected ? this.bucketTitle(selected) : "";
    this.panel.querySelectorAll("[data-dir]").forEach(button => {
      button.disabled = !daily || months.length === 0 ||
        (Number(button.dataset.dir) < 0 ? this.selectedIndex <= 0 : this.selectedIndex >= months.length - 1);
    });
  }

  selectIndex(index) {
    if (this.compact) return;  // a tile has nothing to select and nothing to announce

    const chart = this.panel?.querySelector(".history-chart");
    if (!chart) return;
    this.selectedIndex = Number.isInteger(index) && index >= 0 ? index : null;
    const columns = [...chart.querySelectorAll(".history-column")];
    // Roving tab stop: the selected bar (or the newest) is the only one in the tab order.
    const stop = this.selectedIndex ?? columns.length - 1;
    columns.forEach(column => {
      const on = this.selectedIndex !== null && Number(column.dataset.index) === this.selectedIndex;
      if (on) column.setAttribute("data-selected", "");
      else column.removeAttribute("data-selected");
      column.setAttribute("aria-pressed", String(on));
      if (column.hasAttribute("role")) column.tabIndex = Number(column.dataset.index) === stop ? 0 : -1;
    });
    const box = this.panel.querySelector("[data-selection]");
    if (!box) return;
    // The newest bucket is preselected, so a phone user reads exact values without
    // hunting for a hover that does not exist on touch.
    const anything = (this.chartMonths || []).some(month => Number(month.sessions || 0) > 0);
    box.innerHTML = !anything ? ""
      : this.selectedIndex === null
      ? esc(this.t("selection_hint"))
      : (this.selectionLabels?.[this.selectedIndex] || esc(this.t("selection_hint")));
    this.refreshStep();
  }

  bucketTitle(month) {
    const key = month.key || month.month || month.day || "";
    const date = new Date(`${String(key).slice(0, 10)}T12:00:00`);
    const locale = this.card._hass?.locale?.language || this.card._hass?.language || "en";
    if (Number.isNaN(date.getTime())) return String(key);
    return this.resolution === "day"
      ? date.toLocaleDateString(locale, {weekday: "short", day: "2-digit", month: "2-digit"})
      : date.toLocaleDateString(locale, {month: "long", year: "numeric"});
  }

  describeBucket(month) {
    const key = month.key || month.month || month.day || "";
    const date = new Date(`${String(key).slice(0, 10)}T12:00:00`);
    const locale = this.card._hass?.locale?.language || this.card._hass?.language || "en";
    const when = Number.isNaN(date.getTime()) ? key : date.toLocaleDateString(locale,
      this.resolution === "day"
        ? {weekday: "short", day: "2-digit", month: "2-digit"}
        : {month: "long", year: "numeric"});
    if (Number(month.sessions) === 0) return `${esc(when)} · ${esc(this.t("no_sessions"))}`;
    const parts = [];
    if (this.metric === "cost") {
      const knownCost = numeric(month.cost), knownSaved = numeric(month.saved);
      parts.push(`${esc(this.t("paid"))} <b>${esc(knownCost ? this.money(month.cost) : this.t("unknown"))}</b>`);
      if (this.savings) parts.push(`${esc(this.t("avoided"))} <b>${esc(knownSaved ? this.money(month.saved) : this.t("unknown"))}</b>`);
      if (this.savings && knownCost && knownSaved) {
        parts.push(`${esc(this.t("stack_total"))} <b>${esc(this.money(month.cost + month.saved))}</b>`);
      }
    } else {
      parts.push(`<b>${esc(this.fmt(month.energy_kwh, 1))} kWh</b>`);
      if (numeric(month.energy_grid_kwh) && numeric(month.energy_pv_kwh)) {
        parts.push(`${esc(this.t("grid"))} ${esc(this.fmt(month.energy_grid_kwh, 1))} kWh`);
        parts.push(`${esc(this.t("pv"))} ${esc(this.fmt(month.energy_pv_kwh, 1))} kWh`);
      }
    }
    return `<span>${esc(when)}</span> · ${parts.join(" · ")}`;
  }

  chartRange(buckets) {
    // "30.11.–6.12.", "Dezember 2026", "2026", "seit November 2025": the same calendar
    // period the figures above the chart describe.
    const locale = this.card._hass?.locale?.language || this.card._hass?.language || "en";
    const keyOf = bucket => String(bucket.key || bucket.month || bucket.day || "");
    if (this.window === "rolling" && this.period !== "total") return this.t(`last_${this.period}`);
    if (!buckets.length) return this.t(this.period);
    const first = keyOf(buckets[0]), last = keyOf(buckets[buckets.length - 1]);
    const at = key => new Date(`${key.length === 7 ? `${key}-01` : key.slice(0, 10)}T12:00:00`);
    const start = at(first), end = at(last);
    if (Number.isNaN(start.getTime()) || Number.isNaN(end.getTime())) return this.t(this.period);
    if (this.period === "week") {
      const day = date => date.toLocaleDateString(locale, {day: "numeric", month: "numeric"});
      return `${day(start)}–${day(end)}`;
    }
    if (this.period === "month") return start.toLocaleDateString(locale, {month: "long", year: "numeric"});
    if (this.period === "year") return String(start.getFullYear());
    return this.t("since").replace("{month}", start.toLocaleDateString(locale, {month: "long", year: "numeric"}));
  }

  scrollToNewest() {
    // Keep today in view: in a calendar month the right edge is the end of the month.
    const chart = this.panel?.querySelector(".history-chart");
    if (!chart || chart.scrollWidth <= chart.clientWidth + 1) return;
    const today = chart.querySelector(".history-column[data-current]");
    if (!today) { chart.scrollLeft = chart.scrollWidth; return; }
    // Geometry from the boxes, so it does not matter which ancestor is positioned.
    const right = today.getBoundingClientRect().right - chart.getBoundingClientRect().left + chart.scrollLeft;
    chart.scrollLeft = Math.max(0, right - chart.clientWidth + 8);
  }

  /** Forget the page on screen; `keep` holds the rows until new ones arrive. */
  resetPage(keep = false) {
    ++this.turn;  // a page still on its way belongs to the old window
    this.turning = false;
    this.pageError = false;
    if (keep) return;
    this.sessions = [];
    this.offset = 0;
    this.count = 0;
    this.confirming = null;
    this.openRows.clear();
  }

  takePage(response, offset) {
    this.sessions = response.sessions;
    this.count = response.count;
    this.offset = offset;
    // The last row of the last page was deleted: step back to the page that is left.
    if (!response.sessions.length && response.count > 0 && offset > 0) {
      this.turnPage(Math.floor((response.count - 1) / this.pageSize) * this.pageSize);
    }
  }

  /** Read one page of the current query. Figures and bars stay as they are. */
  async turnPage(offset) {
    if (this.closed || this.deleting || !this.query) return;
    const turn = ++this.turn;
    const current = () => !this.closed && turn === this.turn;
    this.turning = true;
    this.pageError = false;
    this.renderList();
    try {
      const response = await this.service("get_history", {...this.query, limit: this.pageSize, offset});
      if (!current()) return;
      if (!Array.isArray(response?.sessions) || !numeric(response.count)) throw new Error("Invalid history response");
      this.turning = false;
      this.confirming = null;
      this.openRows.clear();
      this.takePage(response, offset);
    } catch {
      if (current()) { this.turning = false; this.pageError = true; this.wanted = offset; }
    }
    if (!this.closed) this.renderList();
  }

  /** Whether the rows name their car: not when all of them belong to one. */
  namesCar() { return !this.vehicle; }

  /** One page of charges as a table with a pager: the same in every card. */
  sessionsHtml(label) {
    if (this.pageError) {
      return `<p class="history-note history-error" role="alert">${esc(this.t("page_error"))}</p>
        <button data-page="${this.wanted || 0}" data-focus="page">${esc(this.t("retry"))}</button>`;
    }
    if (!this.sessions.length) {
      return this.turning ? `<p class="history-note" role="status">${esc(this.t("loading"))}</p>` : "";
    }
    const locale = this.card._hass?.locale?.language || "en";
    const rows = this.sessions.map(session => {
      const id = String(session.id), open = this.openRows.has(id);
      const start = new Date(session.started_at || "");
      const known = !Number.isNaN(start.getTime());
      const day = known ? start.toLocaleDateString(locale, {day: "2-digit", month: "2-digit", year: "numeric"}) : "–";
      const under = [known ? start.toLocaleTimeString(locale, {hour: "2-digit", minute: "2-digit"}) : "",
        this.namesCar() ? session.vehicle || "" : ""].filter(Boolean).join(" · ");
      const time = numeric(session.duration_s)
        ? `${Math.floor(session.duration_s / 3600)}:${String(Math.floor(session.duration_s / 60) % 60).padStart(2, "0")} h` : "–";
      return `<tr data-row="${esc(id)}"${open ? " data-open" : ""}>
        <td><button class="history-when" data-focus="row-${esc(id)}" aria-expanded="${open}"><span>${esc(day)}<small>${esc(under)}</small></span>${CHEVRON}</button></td>
        <td class="num">${esc(time)}</td><td class="num">${esc(this.fmt(session.energy_wh / 1000, 1))}</td>
        <td class="num wide">${esc(this.fmt((session.energy_wh - session.grid_wh) / 1000, 1))}</td>
        <td class="num">${esc(this.money(session.cost))}</td></tr>${open ? this.detailHtml(session, id) : ""}`;
    }).join("");
    const last = this.offset + this.sessions.length;
    const turn = (offset, symbol, name, off) => `<button data-page="${offset}" data-focus="${name}" aria-label="${
      esc(this.t(name))}" aria-disabled="${off || Boolean(this.deleting)}">${symbol}</button>`;
    return `<table class="history-table"${label ? ` aria-label="${esc(label)}"` : ""} aria-busy="${Boolean(this.turning)}">
      <thead><tr><th scope="col">${esc(this.t("start"))}</th><th scope="col" class="num">${esc(this.t("duration"))}</th>
        <th scope="col" class="num" style="text-transform:none">kWh</th><th scope="col" class="num wide">${esc(this.t("pv"))}</th>
        <th scope="col" class="num">${esc(this.t("cost"))}</th></tr></thead><tbody>${rows}</tbody></table>
      ${this.count > this.pageSize ? `<div class="history-pager">${
        turn(Math.max(0, this.offset - this.pageSize), "‹", "page_previous", this.offset === 0)
      }<span role="status">${esc(this.t("page").replace("{from}", this.offset + 1).replace("{to}", last).replace("{count}", this.count))}</span>${
        turn(last, "›", "page_next", last >= this.count)}</div>` : ""}`;
  }

  detailHtml(session, id) {
    const mode = value => this.card._modeLabel(value);
    const fields = [
      [this.t("end"), this.card._whenLabel(session.ended_at) || "–"],
      [this.t("grid"), `${this.fmt(session.grid_wh / 1000, 1)} kWh`],
      [this.t("pv"), `${this.fmt((session.energy_wh - session.grid_wh) / 1000, 1)} kWh`],
      [this.t("prices"), `${this.t("grid")}: ${this.money(session.grid_price)} / kWh · ${this.t("pv")}: ${this.money(session.pv_price)} / kWh`],
      ...(this.savings ? [[this.t("avoided"), this.money(session.saved)]] : []),
      [this.t("mode"), `${mode(session.mode_start)} → ${mode(session.mode_end)}`],
      [this.t("reason"), ["unplugged", "idle"].includes(session.end_reason) ? this.t(session.end_reason) : "–"],
    ];
    const flags = (session.flags || []).filter(flag => ["gap", "restarted", "mode_changed", "clock_suspect"].includes(flag));
    const off = this.deleting ? " disabled" : "";
    return `<tr class="history-detail"><td colspan="5">
      <dl>${fields.map(([key, value]) => `<dt>${esc(key)}</dt><dd>${esc(value)}</dd>`).join("")}</dl>
      ${flags.length ? `<ul class="history-flags">${flags.map(flag => `<li>${esc(this.t(flag))}${flag === "gap" ? ` (${esc(this.fmt(session.gap_s, 0))} s)` : flag === "restarted" ? ` (${esc(this.fmt(session.restarts, 0))})` : ""}</li>`).join("")}</ul>` : ""}
      ${session.estimated ? `<p class="history-note">${esc(this.t("estimated"))}</p>` : ""}
      ${this.confirming === id
        ? `<div class="history-confirm"><p>${esc(this.t("confirm"))}</p><button data-confirm="${esc(id)}"${off}>${esc(this.t("confirm_remove"))}</button> <button data-cancel data-focus="delete-${esc(id)}"${off}>${esc(this.t("cancel"))}</button></div>`
        : `<button data-delete="${esc(id)}" data-focus="delete-${esc(id)}"${off}>${esc(this.t("remove"))}</button>`}</td></tr>`;
  }

  /** One listener for rows, pages and deletion, however often the rows are redrawn. */
  bindSessions(host) {
    host.addEventListener("click", event => {
      const hit = name => event.target.closest?.(`[${name}]`);
      const page = hit("data-page"), confirm = hit("data-confirm"), row = hit("data-row");
      if (page) {
        if (page.getAttribute("aria-disabled") !== "true") this.turnPage(Number(page.dataset.page));
        return;
      }
      if (confirm) { this.remove(confirm.dataset.confirm); return; }
      if (hit("data-delete")) this.confirming = hit("data-delete").dataset.delete;
      else if (hit("data-cancel")) this.confirming = null;
      else if (row) {
        const id = row.dataset.row;
        if (!this.openRows.delete(id)) this.openRows.add(id);
        this.confirming = null;
      } else return;
      this.renderList();
    });
  }

  /** Replace markup only when it changed, and keep the keyboard on the control in use. */
  fill(node, html) {
    if (node.filled === html) return;
    const focus = this.card.shadowRoot.activeElement?.dataset?.focus;
    node.filled = html;
    node.innerHTML = html;
    if (focus && !this.card.shadowRoot.activeElement) {
      node.querySelector(`[data-focus="${CSS.escape(focus)}"]`)?.focus({preventScroll: true});
    }
  }

  renderList() {
    const list = this.panel.querySelector(".history-list");
    if (!list) return;
    const wrap = this.panel.querySelector("[data-list-wrap]");
    wrap.querySelector("[data-list-summary]").textContent = this.t("sessions_title").replace("{count}", String(this.count));
    wrap.hidden = !this.count;
    // A closed disclosure needs no rows: build them when it opens.
    this.fill(list, wrap.open ? this.sessionsHtml(this.t("history")) : "");
  }

  /** Controls that would change the window while a deletion is running. */
  lock(on) {
    this.panel.querySelectorAll("[data-period], [data-vehicle], [data-car], [data-open-car]").forEach(control => { control.disabled = on; });
  }

  async reload() {
    this.update(false);
    await this.load({offset: this.offset, keep: true});
  }

  async remove(id) {
    if (this.deleting || this.closed || this.loadError || this.unavailable) return;
    this.deleting = true;
    this.renderList();
    this.lock(true);
    this.status();
    const revision = this.revision;
    const data = {session_id: id, confirm: true};
    if (this.source.entryId) data.entry_id = this.source.entryId;
    try {
      const response = await this.service("delete_session", data);
      if (!response?.deleted) throw new Error("Session not deleted");
      this.openRows.delete(id);
      this.confirming = null;
      this.deleting = false;  // the page may have to step back
      if (!this.closed) await this.reload();
    } catch {
      if (!this.closed && revision === this.revision) this.error = "delete_error";
    } finally {
      this.deleting = false;
      if (!this.closed) { this.lock(false); this.renderList(); this.status(); }
    }
  }
}
