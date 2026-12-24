/** Bundled, dependency-free eMS Home energy-flow card (plain web component). */

const VERSION = "1.5.0-beta.4";

const DEFAULTS = {
  title: "eMS Home",
  layout: "full",
  show_controls: true,
  show_flows: true,
  price: null,      // null = use the integration option, then DEFAULT_PRICE
  pv_price: null,
};

//: Falls back to this when neither the card nor the integration sets a tariff.
const DEFAULT_PRICE = 0.35;

const STRINGS = {
  de: {
    auto: "Automatik",
    // Short on the card, the full sentence in the tooltip.
    auto_rule: "Einspeisung mindestens {w}\u00a0W (für {s}\u00a0s)",
    auto_rule_battery: "Hausakku mindestens bei {full}\u00a0% oder Einspeisung mindestens {w}\u00a0W (für {s}\u00a0s\u00a0+\u00a0Akku\u00a0>\u00a0{min}\u00a0%)",
    auto_rule_long: "Gibt frei bei mindestens {w}\u00a0W Einspeisung für {s}\u00a0s",
    auto_rule_battery_long: "Gibt frei, sobald der Hausakku mindestens {full}\u00a0% hat – oder bei mindestens {w}\u00a0W Einspeisung für {s}\u00a0s, solange der Hausakku über {min}\u00a0% liegt",
    auto_hold: "Überschuss reicht · Freigabe in {s}\u00a0s",
    auto_requested: "Wartet auf Bestätigung der Wallbox",
    auto_confirm: "Nochmal tippen: das stoppt die laufende Ladung",
    auto_unknown: "Status der Automatik unbekannt",
    auto_wait_battery: "Wartet auf den Hausakku",
    auto_reason_soc: "Ladestand des Hausakkus fehlt",
    auto_reason_surplus: "Einspeisung fehlt",
    auto_reason_plugged: "Fahrzeugstatus unklar",
    auto_reason_device: "Wallbox nicht erreichbar",
    auto_reason_confirm: "Freigabe wurde nicht bestätigt",
    auto_hint: "Hält die Wallbox gesperrt, bis die eingestellte Freigaberegel erfüllt ist, und gibt dann einmal frei. Ausschalten gibt normales Laden frei und stoppt keine Ladung.",
    auto_off: "Aus",
    auto_sub: "Wartet auf Freigabe",
    auto_armed: "Aktiv · beobachtet den Überschuss",
    auto_arming: "Wird aktiviert",
    auto_wait_surplus: "Wartet auf Überschuss · noch {w}\u00a0W",
    auto_wait_soc: "Wartet auf Hausakku\u00a0>\u00a0{soc}\u00a0%",
    auto_no_vehicle: "Kein Fahrzeug angeschlossen",
    auto_released: "Freigegeben · wartet auf Ladestrom",
    auto_charging: "Freigegeben · lädt",
    auto_finished: "Ladevorgang beendet · Automatik aus",
    auto_degraded: "Kann gerade nicht entscheiden · Daten fehlen",
    auto_conflict: "Andere Steuerung hat übernommen · Automatik beendet",
    history: "Verlauf",
    history_error: "Verlauf konnte nicht geladen werden. Erneut versuchen.",
    grid: "Netz",
    pv_grid: "PV + Netz",
    cost_grid: "Kosten",
    instead_of: "statt",
    pv: "PV",
    saved: "gespart",
    finished: "Ladevorgang beendet",
    last_charge: "Letzter Ladevorgang",
    plugged: "Fahrzeug angeschlossen",
    ended_today: "heute um {t}",
    ended_yesterday: "gestern um {t}",
    ended_date: "{d} um {t}",
    hub: "eMS",
    car: "Auto",
    grid_import: "Netzbezug",
    export: "Einspeisung",
    idle: "Bereit",
    charging: "Lädt",
    locked: "Gesperrt",
    session: "Ladevorgang",
    energy: "Geladen",
    duration: "Dauer",
    power: "Ladeleistung",
    mode: "Modus",
    pv_quota: "PV-Quote",
    modes: { lock: "Gesperrt", grid: "Netz", pv: "PV", hybrid: "Hybrid" },
    unavailable: "nicht verfügbar",
    cost: "Kosten",
    house: "Hausverbrauch",
    no_stream: "Keine Live-Daten",
    editor: {
      hint: "Benachrichtigungen und die Schwellen der Automatik werden in der Integration eingestellt, eine Stelle für Backend und Karte.",
      settings: "Zu den Einstellungen",
      title: "Titel",
      layout: "Layout",
      full: "Vollständig",
      compact: "Kompakt",
      show_flows: "Energiefluss anzeigen",
      show_controls: "Steuerung anzeigen",
      show_automatic: "Automatik-Taste anzeigen",
      show_automatic_helper: "Erscheint über der Modusleiste, sobald die automatische Freigabe in der Integration eingerichtet ist.",
      price: "Strompreis (€/kWh)",
      pv_price: "Wert PV-Strom (€/kWh)",
      show_history: "Verlauf-Taste anzeigen",
      history: "Verlauf-Fenster (Taste „Verlauf“)",
      history_period_helper: "Womit das Fenster beim Öffnen startet. Standard Monat.",
      history_metric_helper: "Standard Energie (kWh).",
      history_show_sessions_helper: "Standard an. In der eigenständigen Verlaufskarte ist die Liste standardmäßig aus.",
      history_show_export_helper: "Standard an. Das Download-Symbol über dem Diagramm.",
      history_title: "Überschrift im Verlauf",
      history_title_helper: "Leer lassen für „Verlauf“.",
      history_period: "Startzeitraum",
      history_window: "Zeitfenster",
      history_window_helper: "Standard rollierend: immer ein volles Diagramm. Kalender passt zu den Zeitraum-Sensoren.",
      history_window_rolling: "Rollierend (letzte 7/30 Tage, 12 Monate)",
      history_window_calendar: "Kalender (diese Woche, dieser Monat, dieses Jahr)",
      history_metric: "Diagramm zeigt",
      history_vehicle: "Fahrzeug (Vorauswahl)",
      history_vehicle_helper: "Wirkt auf Liste, Kennzahlen und Balken.",
      history_show_periods: "Zeitraum-Tasten zeigen",
      history_show_cars: "Autoauswahl zeigen",
      history_show_kpis: "Kennzahlen zeigen",
      history_show_savings: "Ersparnis zeigen",
      history_show_metric: "Umschalter kWh/€ zeigen",
      history_page_size: "Ladevorgänge je Seite",
      history_page_size_helper: "So viele werden auf einmal geladen, der Rest per Blättern (1–50).",
      history_show_sessions: "Ladevorgänge auflisten",
      history_show_export: "CSV-Export anzeigen",
      history_energy: "Energie (kWh)",
      history_cost: "Kosten (€)",
      history_all: "Alle Fahrzeuge",
      period_week: "Woche", period_month: "Monat", period_year: "Jahr", period_total: "Gesamt",
      entities: "Entitäten (optional)",
      grid_power: "Netzleistung",
      ev_power: "Ladeleistung",
      charge_mode: "Lademodus",
      pv_quota: "PV-Quote",
      wallbox_status: "Wallbox-Status",
      session_duration: "Ladedauer",
      session_energy: "Geladene Energie",
      pv_power: "PV-Leistung (extern)",
      description:
        "Animierter Energiefluss für die ABL eMS Home Wallbox-Steuerung (Netz, Ladung, Modus, PV-Quote).",
    },
  },
  en: {
    auto: "Automatic",
    auto_rule: "Export at least {w}\u00a0W (for {s}\u00a0s)",
    auto_rule_battery: "House battery at least {full}\u00a0% or export at least {w}\u00a0W (for {s}\u00a0s\u00a0+\u00a0battery\u00a0>\u00a0{min}\u00a0%)",
    auto_rule_long: "Releases at {w}\u00a0W export or more for {s}\u00a0s",
    auto_rule_battery_long: "Releases once the house battery reaches {full}\u00a0% – or at {w}\u00a0W export or more for {s}\u00a0s while the house battery is above {min}\u00a0%",
    auto_hold: "Surplus is enough · releasing in {s}\u00a0s",
    auto_requested: "Waiting for the wallbox to confirm",
    auto_confirm: "Tap again: this stops the running charge",
    auto_unknown: "Automatic state unknown",
    auto_wait_battery: "Waiting for the house battery",
    auto_reason_soc: "House battery level missing",
    auto_reason_surplus: "Grid export missing",
    auto_reason_plugged: "Vehicle state unknown",
    auto_reason_device: "Wallbox unreachable",
    auto_reason_confirm: "Release was not confirmed",
    auto_hint: "Keeps the wallbox locked until the configured release rule holds, then releases once. Switching it off gives normal charging back and never stops a charge.",
    auto_off: "Off",
    auto_sub: "Waiting for release",
    auto_armed: "On · watching the surplus",
    auto_arming: "Switching on",
    auto_wait_surplus: "Waiting for surplus · {w}\u00a0W to go",
    auto_wait_soc: "Waiting for house battery\u00a0>\u00a0{soc}\u00a0%",
    auto_no_vehicle: "No vehicle plugged in",
    auto_released: "Released · waiting for current",
    auto_charging: "Released · charging",
    auto_finished: "Charge finished · automatic off",
    auto_degraded: "Cannot decide right now · data missing",
    auto_conflict: "Another control took over · automatic ended",
    history: "History",
    history_error: "Could not load history. Try again.",
    grid: "Grid",
    pv_grid: "PV + Grid",
    cost_grid: "Cost",
    instead_of: "instead of",
    pv: "PV",
    saved: "saved",
    finished: "Charging finished",
    last_charge: "Last charge",
    plugged: "Car still connected",
    ended_today: "today at {t}",
    ended_yesterday: "yesterday at {t}",
    ended_date: "{d} at {t}",
    hub: "eMS",
    car: "Car",
    grid_import: "Grid import",
    export: "Export",
    idle: "Idle",
    charging: "Charging",
    locked: "Locked",
    session: "Session",
    energy: "Charged",
    duration: "Duration",
    power: "Charging power",
    mode: "Mode",
    pv_quota: "PV quota",
    modes: { lock: "Locked", grid: "Grid", pv: "PV", hybrid: "Hybrid" },
    unavailable: "unavailable",
    cost: "Cost",
    house: "House load",
    no_stream: "No live data",
    editor: {
      hint: "Notifications and the automatic's thresholds are configured in the integration, one place for backend and card.",
      settings: "Open the settings",
      title: "Title",
      layout: "Layout",
      full: "Full",
      compact: "Compact",
      show_flows: "Show the energy flow",
      show_controls: "Show the controls",
      show_automatic: "Show the automatic button",
      show_automatic_helper: "Appears above the mode bar once the automatic release is set up in the integration.",
      price: "Electricity price (€/kWh)",
      pv_price: "Value of PV energy (€/kWh)",
      show_history: "Show the history button",
      history: "History window (“History” button)",
      history_period_helper: "What the window starts with. Default month.",
      history_metric_helper: "Default energy (kWh).",
      history_show_sessions_helper: "On by default. The standalone history card keeps the list off by default.",
      history_show_export_helper: "On by default. The download symbol above the chart.",
      history_title: "Title of the history",
      history_title_helper: "Leave empty for “History”.",
      history_period: "Initial period",
      history_window: "Time window",
      history_window_helper: "Rolling by default: always a full chart. Calendar matches the period sensors.",
      history_window_rolling: "Rolling (last 7/30 days, 12 months)",
      history_window_calendar: "Calendar (this week, this month, this year)",
      history_metric: "Chart shows",
      history_vehicle: "Vehicle (preset)",
      history_vehicle_helper: "Affects the list, the figures and the bars.",
      history_show_periods: "Show the period buttons",
      history_show_cars: "Show the choice of cars",
      history_show_kpis: "Show the key figures",
      history_show_savings: "Show the savings",
      history_show_metric: "Show the kWh/€ switch",
      history_page_size: "Sessions per page",
      history_page_size_helper: "This many are loaded at a time, the rest by paging (1–50).",
      history_show_sessions: "List charging sessions",
      history_show_export: "Show the CSV export",
      history_energy: "Energy (kWh)",
      history_cost: "Cost (€)",
      history_all: "All vehicles",
      period_week: "Week", period_month: "Month", period_year: "Year", period_total: "Total",
      entities: "Entities (optional)",
      grid_power: "Grid power",
      ev_power: "Charging power",
      charge_mode: "Charge mode",
      pv_quota: "PV quota",
      wallbox_status: "Wallbox status",
      session_duration: "Session duration",
      session_energy: "Session energy",
      pv_power: "PV power (external)",
      description:
        "Animated energy flow for ABL eMS Home wallbox control (grid, charging, mode, PV quota).",
    },
  },
};

const ICONS = {
  flash: "M11,15H6L13,1V9H18L11,23V15Z",
  home: "M10,20V14H14V20H19V12H22L12,3L2,12H5V20H10Z",
  car:
    "M18.92,6.01C18.72,5.42 18.16,5 17.5,5H6.5C5.84,5 5.28,5.42 5.08,6.01L3,12V20C3,20.55 3.45,21 4,21H5C5.55,21 6,20.55 6,20V19H18V20C18,20.55 18.45,21 19,21H20C20.55,21 21,20.55 21,20V12L18.92,6.01M6.85,7H17.14L18.43,11H5.57L6.85,7M6.5,16C5.67,16 5,15.33 5,14.5C5,13.67 5.67,13 6.5,13C7.33,13 8,13.67 8,14.5C8,15.33 7.33,16 6.5,16M17.5,16C16.67,16 16,15.33 16,14.5C16,13.67 16.67,13 17.5,13C18.33,13 19,13.67 19,14.5C19,15.33 18.33,16 17.5,16Z",
  lock:
    "M12,17A2,2 0 0,0 14,15C14,13.89 13.1,13 12,13A2,2 0 0,0 10,15A2,2 0 0,0 12,17M18,8A2,2 0 0,1 20,10V20A2,2 0 0,1 18,22H6A2,2 0 0,1 4,20V10C4,8.89 4.9,8 6,8H7V6A5,5 0 0,1 12,1A5,5 0 0,1 17,6V8H18M12,3A3,3 0 0,0 9,6V8H15V6A3,3 0 0,0 12,3Z",
  plug:
    "M16,7V3H14V7H10V3H8V7H8C7.45,7 7,7.45 7,8V14.5L11,18.5V22H13V18.5L17,14.5V8C17,7.45 16.55,7 16,7Z",
  sun:
    "M12,7A5,5 0 0,1 17,12A5,5 0 0,1 12,17A5,5 0 0,1 7,12A5,5 0 0,1 12,7M12,9A3,3 0 0,0 9,12A3,3 0 0,0 12,15A3,3 0 0,0 15,12A3,3 0 0,0 12,9M12,2L14.39,5.42C13.65,5.15 12.84,5 12,5C11.16,5 10.35,5.15 9.61,5.42L12,2M3.34,7L7.5,6.65C6.9,7.16 6.36,7.78 5.94,8.5C5.5,9.24 5.25,10 5.11,10.79L3.34,7M3.36,17L5.12,13.23C5.26,14 5.53,14.78 5.95,15.5C6.37,16.24 6.91,16.86 7.5,17.37L3.36,17M20.65,7L18.88,10.79C18.74,10 18.47,9.23 18.05,8.5C17.63,7.78 17.1,7.15 16.5,6.64L20.65,7M20.64,17L16.5,17.36C17.09,16.85 17.62,16.22 18.04,15.5C18.46,14.77 18.73,14 18.87,13.21L20.64,17M12,22L9.59,18.56C10.33,18.83 11.14,19 12,19C12.82,19 13.63,18.83 14.37,18.56L12,22Z",
  meter:
    "M12,2A10,10 0 0,1 22,12A10,10 0 0,1 12,22A10,10 0 0,1 2,12A10,10 0 0,1 12,2M12,4A8,8 0 0,0 4,12A8,8 0 0,0 12,20A8,8 0 0,0 20,12A8,8 0 0,0 12,4M12,6A6,6 0 0,1 18,12A6,6 0 0,1 12,18A6,6 0 0,1 6,12A6,6 0 0,1 12,6M12,8A4,4 0 0,0 8,12A4,4 0 0,0 12,16A4,4 0 0,0 16,12A4,4 0 0,0 12,8Z",
  timer:
    "M12,20A8,8 0 0,1 4,12A8,8 0 0,1 12,4A8,8 0 0,1 20,12A8,8 0 0,1 12,20M12,2A10,10 0 0,0 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12A10,10 0 0,0 12,2M12.5,7H11V13L15.25,15.5L16,14.25L12.5,12.25V7Z",
  // MDI flash-auto: the charge bolt with an "A"
  auto: "M16.85,7.65L18,4L19.15,7.65M17,2L13.8,11H15.7L16.4,9H19.6L20.3,11H22.2L19,2M3,2V14H6V23L13,11H9L13,2H3Z",
  check: "M21,7L9,19L3.5,13.5L4.91,12.09L9,16.17L19.59,5.59L21,7Z",
  euro:
    "M15,18.5C12.5,18.5 10.5,16.5 10.5,14H15V12H10.5C10.5,9.5 12.5,7.5 15,7.5C15.9,7.5 16.7,7.7 17.5,8.1L18.5,6.4C17.4,5.8 16.2,5.5 15,5.5C11.4,5.5 8.5,8.4 8.5,12H6V14H8.5C8.5,17.6 11.4,20.5 15,20.5C16.2,20.5 17.4,20.2 18.5,19.6L17.5,17.9C16.7,18.3 15.9,18.5 15,18.5Z",
};

// stroke-based glyphs (used where a filled MDI path would be too busy at small size)
const GLYPHS = {
  pylon: '<path d="M12 3.2 6.3 20.8M12 3.2 17.7 20.8M8.6 13.4h6.8M9.6 9.4h4.8" stroke="currentColor" stroke-width="1.9" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
};

// Not a mode colour: the automatic must not read as a fifth charge mode.
const AUTO_COLOUR = "#8b5cf6";
//: Window for the second tap that confirms stopping a running charge.
const AUTO_CONFIRM_MS = 6000;

const MODE_COLORS = {
  lock: "#94a3b8",
  grid: "#f59e0b",
  pv: "#22c55e",
  hybrid: "#38bdf8",
};

/* ------------------------------------------------------------------ */
/* Helpers                                                             */
/* ------------------------------------------------------------------ */

const HISTORY_PERIODS = ["week", "month", "year", "total"];
const HISTORY_METRICS = ["energy", "cost"];
// What the window opened by "Verlauf" starts with. Same keys as the history card;
// the list stays on here because the window is the place to look at it.
const HISTORY_SWITCHES = ["show_periods", "show_cars", "show_kpis", "show_savings", "show_metric", "show_sessions", "show_export"];
const HISTORY_DEFAULTS = { period: "month", window: "rolling", metric: "energy",
  ...Object.fromEntries(HISTORY_SWITCHES.map((key) => [key, true])), page_size: 5 };
const HISTORY_KEYS = ["period", "window", "metric", "title", "vehicle", ...HISTORY_SWITCHES, "page_size"];
const HISTORY_WINDOWS = ["rolling", "calendar"];

/** Validate the optional `history:` block; the same messages as the history card. */
const historyConfig = (raw) => {
  if (raw === undefined || raw === null) return { ...HISTORY_DEFAULTS };
  if (typeof raw !== "object" || Array.isArray(raw)) throw new Error("history: a block with period, metric, …");
  const unknown = Object.keys(raw).filter((key) => !HISTORY_KEYS.includes(key));
  if (unknown.length) throw new Error(`history.${unknown[0]}: unknown, use ${HISTORY_KEYS.join(", ")}`);
  const next = { ...HISTORY_DEFAULTS, ...raw };
  if (!HISTORY_PERIODS.includes(next.period)) throw new Error("history.period: week | month | year | total");
  if (!HISTORY_METRICS.includes(next.metric)) throw new Error("history.metric: energy | cost");
  if (!HISTORY_WINDOWS.includes(next.window)) throw new Error("history.window: rolling | calendar");
  for (const key of ["title", "vehicle"]) {
    if (next[key] !== undefined && typeof next[key] !== "string") throw new Error(`history.${key}: string`);
  }
  for (const key of HISTORY_SWITCHES) {
    if (typeof next[key] !== "boolean") throw new Error(`history.${key}: true | false`);
  }
  if (!Number.isInteger(next.page_size) || next.page_size < 1 || next.page_size > 50) {
    throw new Error("history.page_size: integer 1–50");
  }
  // Blank text is "not set": a filter named "   " would hide every charge.
  for (const key of ["title", "vehicle"]) {
    if (typeof next[key] === "string" && !next[key].trim()) delete next[key];
  }
  return next;
};

/** show_automatic, with the older names show_auto_charge and show_auto as aliases. */
const showAutomatic = (config = {}) => {
  for (const key of ["show_automatic", "show_auto_charge", "show_auto"]) {
    if (config[key] !== undefined) return config[key] !== false;
  }
  return true;
};

const num = (stateObj, fallback = 0) => {
  if (!stateObj) return fallback;
  const value = Number.parseFloat(stateObj.state);
  return Number.isFinite(value) ? value : fallback;
};

const clamp = (value, min, max) => Math.min(max, Math.max(min, value));

/** Strings for a Home Assistant language, with German as the fallback. */
const strings = (hass) => {
  const locale = (hass?.locale?.language || hass?.language || "en").slice(0, 2);
  return STRINGS[locale] || STRINGS.en;
};

//: Below this the wallbox is not charging – it reports 0,11–0,27 kW samples while
//: plugged in. The integration uses the same gate for its counters.
const NOISE_FLOOR_KW = 0.35;

//: Wallbox states in which a car is physically connected.
// The names the integration reports (they follow the ABL e-mobility app).
const PLUGGED_STATES = [
  "finished", "probing", "charging", "paused", "paused_manual", "paused_external",
];

//: Grid power is refreshed at most every 5 s – faster feels restless on a wall.
const GRID_REFRESH_MS = 5000;
const IMPORT_COLOUR = "#f59e0b";
const EXPORT_COLOUR = "#22c55e";
const CAR_COLOUR = "#38bdf8";

/* ------------------------------------------------------------------ */
/* Card                                                                */
/* ------------------------------------------------------------------ */

class EmsHomeCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = { ...DEFAULTS };
    this._hass = null;
    this._signature = "";
    this._entities = {};
    this._quotaTimer = null;
    this._built = false;
  }

  /* -- Lovelace API -------------------------------------------------- */

  static async getConfigElement() {
    return document.createElement("ems-home-card-editor");
  }

  static getStubConfig(hass) {
    return {
      type: "custom:ems-home-card",
      title: "eMS Home",
      layout: "full",
      show_controls: true,
    };
  }

  setConfig(config) {
    if (!config) throw new Error("Invalid configuration");
    clearTimeout(this._quotaTimer);
    // Validate before tearing anything down: a typo must not close an open window.
    this._historyOptions = historyConfig(config.history);
    this._historyGeneration = (this._historyGeneration || 0) + 1;
    this._history?.close();
    // Drop unconfirmed requests on reconfiguration.
    clearTimeout(this._modeTimer);
    this._modeTimer = null;
    this._pendingMode = null;
    this._dragging = false;
    this._config = { ...DEFAULTS, ...config };
    if (!this._hass) {
      this._entities = {};
      this._built = false;
      this._signature = "";
      return;
    }
    this._entities = this._resolveEntities();
    const structure = this._structureSignature();
    // Compare rendered structure, not the optimistic click signature.
    if (!this._built || structure !== this._renderedSignature) {
      this._render();
    } else {
      this._signature = structure;
      this._gridTs = undefined;
      this._paintMode(this._currentMode(this._hass.states || {}));
      this._updateValues();
    }
  }

  getCardSize() {
    return this._config.layout === "compact" ? 3 : 6;
  }

  getGridOptions() {
    return {
      columns: this._config.layout === "compact" ? 6 : 12,
      min_columns: 4,
      rows: "auto",
    };
  }

  set hass(hass) {
    this._hass = hass;
    if (this._history) {
      this._history.update();
      return;
    }
    if (!this._built) {
      this._render();
      return;
    }
    // Recover late entities; otherwise patch values to preserve animations and clicks.
    if (this._entitiesIncomplete()) {
      const fresh = this._resolveEntities();
      if (Object.keys(fresh).some((key) => fresh[key] && fresh[key] !== this._entities[key])) {
        this._entities = fresh;
        this._render();
        return;
      }
    }

    const structure = this._structureSignature();
    if (structure !== this._signature) {
      this._signature = structure;
      this._render();
      return;
    }
    this._updateValues();
  }

  /* -- entity discovery ---------------------------------------------- */

  _resolveEntities() {
    const configured = this._config.entities || {};
    const states = this._hass?.states || {};
    const registry = this._hass?.entities || {};

    // `domain` matters: there is both a sensor and a select called charge_mode,
    // and picking the sensor made the mode buttons call the wrong service.
    const roles = {
      grid_power: { domain: "sensor", unique: "_grid_power_total", key: "grid_power", names: ["grid_power", "netzleistung"] },
      grid_export: { domain: "sensor", unique: "_grid_power_export", key: "grid_power_export", names: ["grid_power_export", "einspeiseleistung"] },
      ev_power: { domain: "sensor", unique: "_ev_charging_power_total", key: "ev_charging_power", names: ["ev_charging_power", "ladeleistung"] },
      ev_state: { domain: "sensor", unique: "_ev_charging_state", key: "ev_charging_state", names: ["ev_charging_state", "ladezustand"] },
      charge_mode: { domain: "select", unique: "_charge_mode_select", key: "charge_mode", names: ["charge_mode", "lademodus"] },
      pv_quota: { domain: "number", unique: "_pv_quota_number", key: "pv_quota", names: ["pv_power_quota", "pv_quote"] },
      wallbox_status: { domain: "sensor", unique: "_evse_status", key: "evse_status", names: ["wallbox_status"] },
      session_duration: { domain: "sensor", unique: "_evse_session_duration", key: "evse_session_duration", names: ["charging_session_duration", "ladedauer"] },
      session_energy: { domain: "sensor", unique: "_evse_session_energy", key: "evse_session_energy", names: ["session_energy", "ladeenergie"] },
      energy_import: { domain: "sensor", unique: "_grid_energy_import", names: ["grid_energy_import", "energiebezug"] },
      energy_export: { domain: "sensor", unique: "_grid_energy_export", names: ["grid_energy_export", "energieeinspeisung"] },
      auto_armed: { domain: "switch", unique: "_auto_charge_armed", names: ["automatik", "automatic charge"] },
      auto_state: { domain: "sensor", unique: "_auto_charge_state", names: ["automatikstatus"] },
    };

    // Explicit role mappings are authoritative (including intentional mixing).
    // Auto-discovery must stay on their device, or on the first discovered one.
    let deviceId = Object.entries(configured)
      .filter(([role, id]) => roles[role] && registry[id]?.platform === "ems_home")
      .map(([, id]) => registry[id]?.device_id).find(Boolean) || null;
    const onDevice = entry => !deviceId || entry?.device_id === deviceId;
    const resolved = {};
    for (const [role, spec] of Object.entries(roles)) {
      if (configured[role]) {
        resolved[role] = configured[role];
        continue;
      }
      resolved[role] = null;

      // 1. entity registry of our integration – independent of the device name
      //    and of the UI language, which makes this the reliable path.
      const fromRegistry = Object.values(registry).filter(
        (entry) =>
          entry &&
          entry.platform === "ems_home" &&
          onDevice(entry) &&
          entry.entity_id?.startsWith(`${spec.domain}.`) &&
          String(entry.unique_id || "").endsWith(spec.unique) &&
          states[entry.entity_id]
      );
      if (fromRegistry.length) {
        resolved[role] = fromRegistry[0].entity_id;
        deviceId ||= fromRegistry[0].device_id || null;
        continue;
      }

      // 1b. same thing via the translation key: recent Home Assistant versions
      //     hand the frontend a display entry without unique_id.
      if (spec.key) {
        const byKey = Object.values(registry).filter(
          (entry) =>
            entry &&
            entry.platform === "ems_home" &&
            onDevice(entry) &&
            entry.entity_id?.startsWith(`${spec.domain}.`) &&
            entry.translation_key === spec.key &&
            states[entry.entity_id]
        );
        if (byKey.length) {
          resolved[role] = byKey[0].entity_id;
          deviceId ||= byKey[0].device_id || null;
          continue;
        }
      }

      // 2. fall back to names, but never across domains
      const candidates = Object.keys(states).filter((id) => {
        const [domain, objectId] = id.split(".");
        if (domain !== spec.domain) return false;
        if (deviceId && !onDevice(registry[id])) return false;
        if (!objectId.includes("ems_home")) return false;
        return spec.names.some((needle) => objectId.endsWith(needle) || objectId.includes(`_${needle}`));
      });
      candidates.sort((a, b) => {
        const score = (id) => (spec.names.some((n) => id.endsWith(n)) ? 0 : 1) + id.length / 1000;
        return score(a) - score(b);
      });
      resolved[role] = candidates[0] || null;
    }

    // never let the EV or grid power point at a single phase
    if (resolved.ev_power && /_l[123]$/.test(resolved.ev_power)) resolved.ev_power = null;
    if (resolved.grid_power && /_l[123]$/.test(resolved.grid_power)) resolved.grid_power = null;

    resolved.pv_power = configured.pv_power || null;
    return resolved;
  }

  /** True while a role the card needs has no entity yet. */
  _entitiesIncomplete() {
    const e = this._entities || {};
    // pv_power/pv_price are optional (not every install has PV), so they must not
    // count – otherwise the card would re-resolve on every single update.
    const required = [
      "grid_power", "ev_power", "ev_state", "session_energy",
      "session_duration", "charge_mode", "wallbox_status",
    ];
    if (required.some((key) => !e[key])) return true;
    // Hybrid needs the quota slider; the entity can register later than the rest.
    const mode = this._currentMode(this._hass?.states || {});
    return (mode === "hybrid" || mode === "pv") && !e.pv_quota;
  }

  _structureSignature() {
    const e = this._entities;
    const st = this._hass?.states || {};
    const mode = this._currentMode(st);
    return [
      Object.keys(e).sort().map((k) => `${k}=${e[k] || ""}`).join(","),
      mode,
      this._phase(mode),
      mode === "hybrid" && Number.isFinite(num(st[e.pv_quota], NaN)) ? "quota" : "noquota",
      this._config.layout,
      this._config.title,
      this._config.show_flows === false ? "0" : "1",
      this._config.show_controls === false ? "0" : "1",
      this._config.show_history === false ? "0" : "1",
      this._showAuto() ? "1" : "0",
      // button vs status chip, and the check icon of "done": both are markup, not values
      ["pending", "done"].includes(this._autoLook()) ? `auto-${this._autoLook()}` : "auto-switch",
      Number.isFinite(Number.parseFloat(this._config.price)) ? "price" : "noprice",
      String(this._hass?.locale?.language || this._config.language || ""),
      String(
        this._hass?.states?.[e.session_energy]?.attributes?.price_per_kwh ?? "-"
      ),
    ].join("|");
  }

  /* -- rendering ----------------------------------------------------- */

  _t(key) {
    const table = strings(this._hass);
    return table[key] ?? STRINGS.en[key] ?? key;
  }

  _fmt(value, digits = 2) {
    if (!Number.isFinite(value)) return "–";
    const locale = this._hass?.locale?.language || "de-DE";
    try {
      return new Intl.NumberFormat(locale, {
        minimumFractionDigits: digits,
        maximumFractionDigits: digits,
      }).format(value);
    } catch {
      return value.toFixed(digits);
    }
  }

  _render() {
    if (!this._hass) return;
    if (this._history) { this._history.update(); return; }
    this._dragging = false;
    this._entities = this._resolveEntities();
    this._signature = this._structureSignature();
    this._renderedSignature = this._signature;
    this._built = true;
    this._gridTs = undefined; // repaint the throttled grid value immediately

    const e = this._entities;
    const st = this._hass.states;

    const mode = this._currentMode(st);
    const locked = mode === "lock" || mode === "locked";
    const phase = this._phase(mode);
    this._lastPhase = phase;
    const finished = this._isSummary(phase);
    const modeColour = MODE_COLORS[mode] || "#94a3b8";
    const compact = this._config.layout === "compact";

    // No flow animation when locked or showing a finished session.
    const flow = this._config.show_flows !== false && !locked && !finished;
    const controls = this._config.show_controls !== false;
    const price = this._price();
    const showCost = price > 0 && !locked;

    if (compact) {
      this.shadowRoot.innerHTML = `
        <style>${this._styles()}</style>
        <ha-card class="compact${locked ? " locked" : ""}">
          <div class="wrap">${this._compactTemplate({ mode, modeColour, phase, price, showCost: showCost && !locked, controls })}</div>
        </ha-card>`;
      this._attachHandlers();
      this._updateValues();
      return;
    }

    this.shadowRoot.innerHTML = `
      <style>${this._styles()}</style>
      <ha-card class="${compact ? "compact" : ""}${locked ? " locked" : ""}">
        <div class="wrap">
          <header>
            <div class="brand">
              <span class="logo" style="--accent:${modeColour}">${this._icon(ICONS.flash)}</span>
              <div class="titles">
                <h1>${this._config.title}</h1>
                <span class="sub" data-bind="sub"></span>
              </div>
            </div>
            <div class="badges">
              ${this._config.show_history === false ? "" : `<button data-history>${this._t("history")}</button>`}
              <span class="pill" style="--accent:${modeColour}">${this._modeLabel(mode)}</span>
              <span class="status" data-bind="status"></span>
            </div>
          </header>

          ${flow ? this._flowTemplate({ mode, modeColour }) : ""}
          ${finished ? this._finishedTemplate(mode) : ""}

          ${
            locked
              ? ""
              : finished
              ? `<div class="stats">
            ${this._statTile({
              icon: ICONS.home,
              label: this._t("energy"),
              unit: "kWh",
              valueBind: "tile-energy",
            })}
            ${this._statTile({
              icon: ICONS.timer,
              label: this._t("duration"),
              unit: "min",
              valueBind: "tile-duration",
            })}
          </div>
          ${showCost ? this._resultTemplate(price) : ""}`
              : `<div class="stats">
            ${this._statTile({
              icon: ICONS.meter,
              label: this._t("grid_import"),
              unit: "kW",
              colour: IMPORT_COLOUR,
              labelBind: "tile-grid-label",
              valueBind: "tile-grid",
              iconBind: "tile-grid-icon",
            })}
            ${this._statTile({
              icon: ICONS.car,
              label: this._t("power"),
              unit: "kW",
              colour: CAR_COLOUR,
              valueBind: "tile-power",
              iconBind: "tile-power-icon",
            })}
            ${this._statTile({
              icon: ICONS.home,
              label: this._t("energy"),
              unit: "kWh",
              valueBind: "tile-energy",
            })}
            ${this._statTile({
              icon: ICONS.timer,
              label: this._t("duration"),
              unit: "min",
              valueBind: "tile-duration",
            })}
          </div>
          ${
            showCost
              ? `<div class="caption"><span data-bind="cost-label">${this._t("cost")}</span><b data-bind="cost">–</b><span class="muted">· <span data-bind="unit-price">${this._fmt(price, 2)}</span> €/kWh</span></div>
                 <div class="split"><span data-bind="split"></span><span class="saved" data-bind="saved"></span></div>`
              : ""
          }`
          }

          ${controls ? this._controlsTemplate(mode, e, st) : this._autoTemplate(e, st)}
        </div>
      </ha-card>
    `;

    this._attachHandlers();
    this._updateValues();
  }

  _modeLabel(mode) {
    const locale = (this._hass?.locale?.language || "de").slice(0, 2);
    const table = STRINGS[locale] || STRINGS.de;
    // Missing/unknown HA states are not mode labels (including the EV-state fallback).
    return table.modes?.[mode] || "–";
  }

  _icon(path, cls = "") {
    return `<svg class="icon ${cls}" viewBox="0 0 24 24" aria-hidden="true"><path d="${path}"/></svg>`;
  }

  /**
   * Compact layout for narrow columns.
   *
   * No flow (there is no room for it) and no 2x2 tile grid – a hero figure, one
   * row of three small values and icon-only mode buttons. The hero and the row
   * are filled by phase in _updateValues, so the same markup serves every state.
   */
  _compactTemplate({ mode, modeColour, price, showCost, controls }) {
    return `
      <header class="cmp-head">
        <div class="cmp-titles">
          <span class="cmp-title">${this._config.title}</span>
          <span class="sub" data-bind="sub"></span>
        </div>
        <div class="cmp-badges">
          ${this._config.show_history === false ? "" : `<button data-history>${this._t("history")}</button>`}
          <span class="pill" style="--accent:${modeColour}">${this._modeLabel(mode)}</span>
          <span class="status" data-bind="status"></span>
        </div>
      </header>

      <div class="cmp-hero">
        <span class="cmp-hero-value"><span data-bind="hero-value">–</span><small data-bind="hero-unit">kW</small></span>
        <span class="cmp-hero-label" data-bind="hero-label"></span>
      </div>

      <div class="cmp-grid">
        ${[1, 2, 3]
          .map(
            (i) => `<div class="cmp-cell" data-cell="${i}">
          <span class="cmp-label" data-bind="g${i}-label"></span>
          <b class="cmp-value" data-bind="g${i}-value"></b>
        </div>`
          )
          .join("")}
      </div>

      ${
        showCost
          ? `<div class="cmp-cost"><span data-bind="cost-label">${this._t("cost")}</span> <b data-bind="cost">–</b><span class="muted">· <span data-bind="unit-price">${this._fmt(price, 2)}</span> €/kWh</span></div>
             <div class="cmp-saved" data-bind="saved-line"></div>`
          : ""
      }

      ${controls
        ? this._controlsTemplate(mode, this._entities, this._hass.states, true)
        : this._autoTemplate(this._entities, this._hass.states, true)}`;
  }

  /** Calendar-day labels shared by the live card and history. */
  _whenLabel(iso) {
    if (!iso) return "";
    const when = new Date(iso);
    if (Number.isNaN(when.getTime())) return "";
    const pad = (value) => String(value).padStart(2, "0");
    const time = `${pad(when.getHours())}:${pad(when.getMinutes())}`;
    // Calendar days, not elapsed hours (DST).
    const midnight = new Date();
    midnight.setHours(0, 0, 0, 0);
    const thatDay = new Date(when.getFullYear(), when.getMonth(), when.getDate());
    const days = Math.round((midnight.getTime() - thatDay.getTime()) / 86400000);
    if (days === 0) return this._t("ended_today").replace("{t}", time);
    if (days === 1) return this._t("ended_yesterday").replace("{t}", time);
    const sameYear = when.getFullYear() === new Date().getFullYear();
    const date = sameYear
      ? `${pad(when.getDate())}.${pad(when.getMonth() + 1)}.`
      : `${pad(when.getDate())}.${pad(when.getMonth() + 1)}.${when.getFullYear()}`;
    return this._t("ended_date").replace("{d}", date).replace("{t}", time);
  }

  _finishedTemplate(mode) {
    const plugged = this._phase(mode) === "summary_plugged";
    return `
      <div class="ended">
        <span class="ended-icon">${this._icon(ICONS.car)}</span>
        <div class="ended-body">
          <b data-bind="ended-title">${plugged ? this._t("finished") : this._t("last_charge")}</b>
          <span>${plugged ? this._t("plugged") : ""}<em data-bind="ended">&nbsp;</em></span>
        </div>
      </div>`;
  }

  _resultTemplate(price) {
    return `
      <div class="result">
        <div class="result-row">
          <div class="result-main">
            <span class="result-label" data-bind="res-label">${this._t("cost")}</span>
            <b data-bind="res-cost">–</b>
            <span class="result-ref" data-bind="res-ref"></span>
          </div>
          <span class="result-saved" data-bind="res-saved"></span>
        </div>
        <div class="result-split" data-bind="res-split"></div>
      </div>`;
  }

  _statTile({ icon, label, value = "–", unit, colour = "var(--primary-text-color)", labelBind, valueBind, iconBind }) {
    // A raw accent as text fails AA on a light card (amber 1.9:1, blue 1.8:1).
    const ink = colour && colour !== "var(--primary-text-color)"
      ? `color-mix(in srgb, ${colour} 50%, var(--primary-text-color))`
      : colour;
    return `
      <div class="tile">
        <span class="tile-icon"${iconBind ? ` data-bind="${iconBind}"` : ""} style="color:${ink}">${this._icon(icon)}</span>
        <div class="tile-body">
          <span class="tile-label"${labelBind ? ` data-bind="${labelBind}"` : ""}>${label}</span>
          <span class="tile-value" style="color:${ink}"><span${valueBind ? ` data-bind="${valueBind}"` : ""}>${value}</span><small>${unit}</small></span>
        </div>
      </div>`;
  }

  _flowTemplate({ mode, modeColour }) {
    // Grid: the meter is the source. PV: only surplus, so the roof alone.
    // Hybrid: both – that is the only mode where the grid joins in.
    const hybrid = mode === "hybrid";
    const solar = hybrid || mode === "pv";
    const sourceColour = solar ? "#22c55e" : IMPORT_COLOUR;
    const sourceLabel = hybrid ? this._t("pv_grid") : mode === "pv" ? this._t("pv") : this._t("grid");
    const sourceIcon = solar ? ICONS.sun : ICONS.plug;

    return `
      <div class="flow">
        <svg viewBox="0 0 420 148" class="flow-svg" preserveAspectRatio="xMidYMid meet">
          <defs>
            <linearGradient id="glow-${this._uid()}" gradientUnits="userSpaceOnUse" x1="92" y1="58" x2="172" y2="58">
              <stop data-bind="stop-grid" offset="0%" stop-color="${sourceColour}" stop-opacity="0.9"/>
              <stop offset="100%" stop-color="${modeColour}" stop-opacity="0.55"/>
            </linearGradient>
            <linearGradient id="glow2-${this._uid()}" gradientUnits="userSpaceOnUse" x1="248" y1="58" x2="328" y2="58">
              <stop offset="0%" stop-color="${modeColour}" stop-opacity="0.55"/>
              <stop offset="100%" stop-color="${CAR_COLOUR}" stop-opacity="0.95"/>
            </linearGradient>
          </defs>

          <path class="rail" d="M92 58 H172"/>
          <path class="rail" d="M248 58 H328"/>

          <path data-bind="stream-grid" class="stream" d="M92 58 H172"
                style="--stroke:url(#glow-${this._uid()});--dur:3.2s"/>

          <path data-bind="stream-car" class="stream" d="M248 58 H328"
                style="--stroke:url(#glow2-${this._uid()});--dur:3.2s"/>

          <g class="node">
            <circle data-bind="source-ring" cx="62" cy="58" r="30" class="ring" style="stroke:${sourceColour}"/>
            <g data-bind="source-icon" transform="translate(48,45) scale(1.17)" fill="${sourceColour}"><path d="${sourceIcon}"/></g>
            <text x="62" y="110" class="label${solar ? " narrow" : ""}">${sourceLabel}</text>
            <text x="62" y="132" class="value"><tspan data-bind="grid-value">–</tspan><tspan class="unit"> kW</tspan></text>
          </g>

          <g class="node hub" data-bind="hub">
            <circle cx="210" cy="58" r="38" class="ring hub-ring" style="stroke:${modeColour}"/>
            <g transform="translate(194,42) scale(1.33)" fill="${modeColour}"><path d="${ICONS.flash}"/></g>
            <text x="210" y="110" class="label">${this._t("hub")}</text>
            <text x="210" y="132" class="value small" data-bind="hub-status">–</text>
          </g>

          <g class="node">
            <circle data-bind="car-ring" cx="358" cy="58" r="30" class="ring" style="stroke:var(--divider-color)"/>
            <g data-bind="car-icon" transform="translate(344,45) scale(1.17)" fill="var(--secondary-text-color)"><path d="${ICONS.car}"/></g>
            <foreignObject x="300" y="94" width="116" height="26">
              <div xmlns="http://www.w3.org/1999/xhtml" class="label car-label" data-bind="car-label">${this._t("car")}</div>
            </foreignObject>
            <text x="358" y="132" class="value"><tspan data-bind="car-value">–</tspan><tspan class="unit"> kW</tspan></text>
          </g>
        </svg>
      </div>`;
  }

  /* -- live values (no re-render) ------------------------------------- */

  /* -- automatic charge release --------------------------------------- */

  _tf(key, vars) {
    let text = this._t(key);
    for (const [name, value] of Object.entries(vars || {})) {
      text = text.replace(`{${name}}`, value);
    }
    return text;
  }

  _autoStateColour(state) {
    // Mixed toward the text colour: pure #43a047 on white is 3.6:1, too little for 13 px.
    if (this._autoLook() === "confirm") return "var(--auto-warn)";
    if (state === "charging" || state === "released") return "var(--auto-ok)";
    if (state === "degraded_unavailable" || state === "conflict_external") return "var(--auto-bad)";
    return "var(--secondary-text-color)";
  }

  /** The rule in force, from the server's settings; never a default of our own. */
  _autoRule(long = false) {
    const settings = this._hass?.states?.[this._entities.auto_state]?.attributes?.settings || {};
    if (!Number.isFinite(Number(settings.surplus_start_w))) return "";
    const values = {
      w: this._fmt(Number(settings.surplus_start_w), 0),
      s: this._fmt(Number(settings.surplus_hold_s), 0),
    };
    // Two paths: the full house battery, or the export with the minimum battery level.
    // The minimum belongs to the export path (the full level is always above it), and
    // without a battery sensor (`battery: false`) only the export path exists.
    const full = Number(settings.soc_full_pct);
    const min = Number(settings.soc_min_pct);
    if (settings.battery !== false && Number.isFinite(full) && Number.isFinite(min)
        && settings.soc_full_pct !== null && settings.soc_min_pct !== null) {
      return this._tf(long ? "auto_rule_battery_long" : "auto_rule_battery",
        { ...values, full: this._fmt(full, 0), min: this._fmt(min, 0) });
    }
    return this._tf(long ? "auto_rule_long" : "auto_rule", values);
  }

  /**
   * unknown | off | confirm | armed | problem | pending | done – drives the chip.
   * An unknown or unavailable entity is never shown as "off": that would be a claim.
   */
  _autoLook() {
    const st = this._hass?.states || {};
    const entity = st[this._entities.auto_state];
    const toggle = st[this._entities.auto_armed];
    const state = entity?.state;
    const missing = (value) => value === undefined || value === "unknown" || value === "unavailable";
    if (missing(state) || missing(toggle?.state)) return "unknown";
    if (state === "starting") return "pending";
    if (["released", "charging"].includes(state)) return "done";
    const armed = toggle.state === "on" || !!entity.attributes?.armed;
    if (!armed) return this._autoConfirmUntil > Date.now() ? "confirm" : "off";
    return ["degraded_unavailable", "conflict_external"].includes(state) ? "problem" : "armed";
  }

  /** A charge is running right now: switching on would lock and stop it. */
  _autoWouldStopCharge() {
    const st = this._hass?.states || {};
    const power = num(st[this._entities.ev_power], NaN);
    return Number.isFinite(power) && power >= this._noiseFloor();
  }

  _autoStatus() {
    const st = this._hass?.states || {};
    const entity = st[this._entities.auto_state];
    if (!entity) return "";
    const attrs = entity.attributes || {};
    const settings = attrs.settings || {};
    const look = this._autoLook();
    if (look === "unknown") return this._t("auto_unknown");
    if (look === "confirm") return this._t("auto_confirm");
    // Off: say what switching it on would do. The rule is the useful sentence here.
    // Only a plain "off" gets the rule; finished or taken over keep their own sentence.
    if (look === "off" && !["finished", "conflict_external"].includes(entity.state)) {
      return this._autoRule() || this._t("auto_off");
    }
    switch (entity.state) {
      case "waiting_surplus": {
        const hold = Number(attrs.hold_remaining_s);
        if (Number.isFinite(hold) && hold > 0) {
          return this._tf("auto_hold", { s: this._fmt(hold, 0) });
        }
        const deficit = Number(attrs.surplus_deficit_w);
        return Number.isFinite(deficit) && deficit > 0
          ? this._tf("auto_wait_surplus", { w: this._fmt(deficit, 0) })
          : this._t("auto_armed");
      }
      case "waiting_soc":
        // No invented 0 %: without the setting, say what it waits for, not a number.
        return Number.isFinite(Number(settings.soc_min_pct)) && settings.soc_min_pct !== null
          ? this._tf("auto_wait_soc", { soc: this._fmt(Number(settings.soc_min_pct), 0) })
          : this._t("auto_wait_battery");
      case "blocked_no_vehicle":
        return this._t("auto_no_vehicle");
      case "arming":
        return this._t("auto_arming");
      case "armed":
        return this._t("auto_armed");
      case "starting":
        return this._t("auto_requested");
      case "released":
        return this._t("auto_released");
      case "charging":
        return this._t("auto_charging");
      case "finished":
        return this._t("auto_finished");
      case "degraded_unavailable": {
        const reasons = {
          soc_unavailable: "auto_reason_soc",
          surplus_unavailable: "auto_reason_surplus",
          plugged_unknown: "auto_reason_plugged",
          no_device_data: "auto_reason_device",
          mode_not_confirmed: "auto_reason_confirm",
        };
        return this._t(reasons[attrs.reason_code] || "auto_degraded");
      }
      case "conflict_external":
        return this._t("auto_conflict");
      default:
        return this._t("auto_off");
    }
  }

  _showAuto() {
    return showAutomatic(this._config);
  }

  _autoTemplate(e, st, compact = false) {
    if (!this._showAuto()) return "";
    const stateEntity = st[e.auto_state];
    if (!e.auto_armed || !stateEntity) return "";
    const look = this._autoLook();
    const label = `${this._icon(look === "done" ? ICONS.check : ICONS.auto)}<span>${this._t("auto")}</span>`;
    // Once the order is used up there is nothing to switch: a status chip, not a
    // button, so it can't read "off" next to "released".
    const chip = ["done", "pending"].includes(look)
      ? `<span class="auto-chip" data-auto-done>${label}</span>`
      : `<button class="auto-chip" type="button" data-auto-toggle
                 aria-pressed="${["armed", "problem"].includes(look)}" ${look === "unknown" ? "disabled" : ""}
                 title="${this._t("auto_hint")}">${label}<i class="auto-dot" aria-hidden="true"></i></button>`;
    return `
      <div class="auto${compact ? " cmp" : ""}" data-auto="${look}">
        ${chip}
        <span class="auto-state" data-bind="auto-state" role="status" aria-live="polite"
              title="${this._autoRule(true)}">${this._autoStatus()}</span>
      </div>`;
  }

  _autoToggle() {
    const st = this._hass?.states || {};
    const entity = st[this._entities.auto_armed];
    if (!entity || this._autoLook() === "unknown") return;
    const armed = entity.state === "on";
    // Switching on locks the wallbox. While a charge runs that stops it, so the first
    // tap only says so and the second one, within a few seconds, does it.
    if (!armed && this._autoWouldStopCharge() && !(this._autoConfirmUntil > Date.now())) {
      this._autoConfirmUntil = Date.now() + AUTO_CONFIRM_MS;
      clearTimeout(this._autoConfirmTimer);
      this._autoConfirmTimer = setTimeout(() => {
        this._autoConfirmUntil = 0;
        this._updateValues();
      }, AUTO_CONFIRM_MS + 50);
      this._updateValues();
      return;
    }
    this._autoConfirmUntil = 0;
    clearTimeout(this._autoConfirmTimer);
    this._hass.callService("switch", armed ? "turn_off" : "turn_on", {
      entity_id: this._entities.auto_armed,
    });
    const button = this.shadowRoot?.querySelector("[data-auto-toggle]");
    if (button) button.setAttribute("aria-pressed", String(!armed));
    const row = this.shadowRoot?.querySelector(".auto");
    if (row) row.dataset.auto = armed ? "off" : "armed";
  }

  _updateValues() {
    const root = this.shadowRoot;
    if (!root || !this._hass) return;
    const st = this._hass.states || {};
    const e = this._entities;
    const q = (bind) => root.querySelector(`[data-bind="${bind}"]`);
    const setText = (bind, text) => {
      const node = q(bind);
      if (node && node.textContent !== text) node.textContent = text;
    };
    const setFill = (bind, colour) => {
      const node = q(bind);
      if (node && node.style.fill !== colour) node.style.fill = colour;
    };
    const setColour = (bind, colour) => {
      const node = q(bind);
      if (node && node.style.color !== colour) node.style.color = colour;
    };

    const mode = this._currentMode(st);
    const evPower = num(st[e.ev_power]);
    const powerKnown = Number.isFinite(num(st[e.ev_power], NaN));
    // While the value is missing, keep what we know instead of claiming 0,00 kW
    // and "Bereit" – that reads like the charge ended.
    const charging = powerKnown ? evPower >= this._noiseFloor() : this._lastPhase === "charging";
    const powerText = powerKnown ? this._fmt(evPower, 2) : "–";

    // --- car side: every update, this is the number people watch
    setText("car-value", powerText);
    setFill("car-value", charging ? CAR_COLOUR : "var(--secondary-text-color)");
    setText("tile-power", powerText);
    setColour("tile-power", charging ? CAR_COLOUR : "var(--secondary-text-color)");
    setColour("tile-power-icon", charging ? CAR_COLOUR : "var(--secondary-text-color)");
    setText("tile-energy", this._fmt(num(st[e.session_energy], NaN), 1));
    setText("tile-duration", this._fmt(num(st[e.session_duration], NaN), 0));
    setText("hub-status", this._statusLabel(mode, charging));
    // the attributes are needed by the summary banner and by the compact status line
    const sessionAttrs = st[e.session_energy]?.attributes || {};
    const vehicle = [sessionAttrs.vehicle, sessionAttrs.last_vehicle]
      .find(name => typeof name === "string" && name.trim());
    const carLabel = vehicle ? vehicle.trim() : this._t("car");
    setText("car-label", carLabel);
    if (q("car-label")) q("car-label").title = carLabel;
    if (this._isSummary(this._phase(mode))) {
      const attrs = sessionAttrs;
      const since =
        attrs.last_ended_at ||
        st[e.ev_state]?.last_changed;
      const label = this._whenLabel(since);
      const prefix = this._phase(mode) === "summary_plugged" ? " · " : "";
      setText("ended", label ? prefix + label : "");

      // Which car was that? The vehicle sensor is optional – no name, no change.
      // A finished session keeps the car it was charged with: preferring the live
      // sensor would rename old data when the sensor switches cars.
      const vehicle = attrs.last_vehicle || attrs.vehicle || "";
      const title = this._phase(mode) === "summary_plugged"
        ? this._t("finished")
        : this._t("last_charge");
      setText("ended-title", vehicle ? `${vehicle} · ${title}` : title);
    }
    const compactVehicle = sessionAttrs.last_vehicle || sessionAttrs.vehicle || "";
    const subParts = [this._statusLabel(mode, charging)];
    if (compactVehicle && this._phase(mode) === "summary") subParts.push(compactVehicle);
    if (!this._isLive()) subParts.push(this._t("no_stream"));
    setText("sub", subParts.join(" · "));

    // quota slider: follow external changes, but not while the user drags it
    const range = root.getElementById?.("quota") || root.querySelector("#quota");
    if (range && root.activeElement !== range && !this._dragging) {
      const quota = num(st[e.pv_quota]);
      if (Math.abs(Number.parseFloat(range.value) - quota) > 0.001) {
        range.value = quota;
        range.style.setProperty("--fill", `${quota}%`);
        setText("quota-val", `${this._fmt(quota, 0)} %`);
      }
    }

    const carStream = q("stream-car");
    if (carStream) {
      carStream.classList.toggle("active", charging);
      carStream.style.setProperty("--dur", `${this._streamDuration(evPower)}s`);
    }
    const carRing = q("car-ring");
    if (carRing) carRing.style.stroke = charging ? CAR_COLOUR : "var(--divider-color)";
    const carIcon = q("car-icon");
    if (carIcon) carIcon.setAttribute("fill", charging ? CAR_COLOUR : "var(--secondary-text-color)");
    const hub = q("hub");
    if (hub) hub.classList.toggle("pulsing", charging);
    const status = q("status");
    if (status) status.classList.toggle("on", charging);

    // Cost: grid energy at the tariff, PV energy at pv_price (default 0 = own roof).
    // Tariff order: card config → integration option → DEFAULT_PRICE.
    const attrs = st[e.session_energy]?.attributes || {};
    const price = this._price();
    if (price > 0) {
      const gridKwh = Number.parseFloat(attrs.energy_from_grid_kwh);
      const pvKwh = Number.parseFloat(attrs.energy_from_pv_kwh);
      const splitKnown = Number.isFinite(gridKwh) && Number.isFinite(pvKwh);
      const pvPrice = Number.parseFloat(this._config.pv_price);
      const pvRate = Number.isFinite(pvPrice)
        ? pvPrice
        : Number(attrs.pv_price_per_kwh) || 0;
      setText("unit-price", this._fmt(price, 2));

      const total = splitKnown ? gridKwh + pvKwh : num(st[e.session_energy], NaN);
      const cost = splitKnown ? gridKwh * price + pvKwh * pvRate : total * price;
      // Derive the saving from the two amounts on screen, so subtracting them
      // really gives the green number (rounding used to be off by a cent).
      const r2 = (value) => Math.round(value * 100) / 100;
      const saved = splitKnown
        ? Math.max(r2(total * price) - r2(gridKwh * price + pvKwh * pvRate), 0)
        : 0;
      const label = this._t("cost_grid");
      const split = splitKnown
        ? `${this._fmt(gridKwh, 1)} kWh ${this._t("grid")} · ${this._fmt(pvKwh, 1)} kWh ${this._t("pv")}`
        : "";

      // The integration already knows what a cycle cost – use its figure unless
      // this card sets its own price, otherwise a stored session (or a changed
      // tariff) is silently recalculated.
      const storedCost = Number(attrs.cost);
      const storedSaved = Number(attrs.saved);
      const useStored =
        !Number.isFinite(Number.parseFloat(this._config.price)) &&
        !Number.isFinite(pvPrice) &&
        Number.isFinite(storedCost) &&
        storedCost >= 0 &&
        attrs.cost !== null;
      const shownCost = useStored ? storedCost : cost;
      const shownSaved = useStored
        ? Number.isFinite(storedSaved)
          ? storedSaved
          : 0
        : saved;

      if (q("res-cost")) {
        // finished session – costs are the headline
        const withoutPv = shownCost + shownSaved;
        setText("res-label", label);
        setText("res-cost", Number.isFinite(shownCost) ? this._fmt(shownCost, 2) + " €" : "–");
        setText(
          "res-ref",
          shownSaved >= 0.01 ? `${this._t("instead_of")} ${this._fmt(withoutPv, 2)} €` : ""
        );
        setText(
          "res-saved",
          shownSaved >= 0.01 ? `${this._fmt(shownSaved, 2)} € ${this._t("saved")}` : ""
        );
        setText("res-split", [split, `${this._fmt(price, 2)} €/kWh`].filter(Boolean).join(" · "));
      } else {
        setText("cost-label", label);
        setText("cost", Number.isFinite(shownCost) ? this._fmt(shownCost, 2) + " €" : "–");
        // "Kosten – · 0,35 €/kWh" says nothing; the row appears once there is a cost.
        const costRow = q("cost")?.closest(".caption, .cmp-cost");
        const rowDisplay = Number.isFinite(shownCost) ? "" : "none";
        if (costRow && costRow.style.display !== rowDisplay) costRow.style.display = rowDisplay;
        setText(
          "split",
          [split, shownSaved >= 0.01 ? `${this._t("instead_of")} ${this._fmt(shownCost + shownSaved, 2)} €` : ""]
            .filter(Boolean)
            .join(" · ")
        );
        setText(
          "saved",
          shownSaved >= 0.01 ? ` · ${this._fmt(shownSaved, 2)} € ${this._t("saved")}` : ""
        );
      }
    }

    // --- compact layout: hero + three values, chosen by phase
    if (q("hero-value")) {
      const phase = this._phase(mode);
    this._lastPhase = phase;
      const gridPower = num(st[e.grid_power], NaN);
      const energy = num(st[e.session_energy], NaN);
      const duration = num(st[e.session_duration], NaN);
      const attrs = st[e.session_energy]?.attributes || {};
      const gridKwh = Number.parseFloat(attrs.energy_from_grid_kwh);
      const pvKwh = Number.parseFloat(attrs.energy_from_pv_kwh);

      let hero;
      let cells;
      if (this._isSummary(phase)) {
        hero = { value: this._fmt(energy, 1), unit: "kWh", label: this._t("energy") };
        cells = [
          { label: this._t("duration"), value: `${this._fmt(duration, 0)} min` },
          Number.isFinite(gridKwh)
            ? { label: this._t("grid"), value: `${this._fmt(gridKwh, 1)} kWh` }
            : null,
          Number.isFinite(pvKwh) ? { label: this._t("pv"), value: `${this._fmt(pvKwh, 1)} kWh` } : null,
        ];
      } else if (phase === "idle") {
        hero = { value: this._fmt(Math.abs(gridPower), 2), unit: "kW", label: this._t("grid_import") };
        cells = [
          { label: this._t("energy"), value: `${this._fmt(energy, 1)} kWh` },
          { label: this._t("duration"), value: `${this._fmt(duration, 0)} min` },
          null,
        ];
      } else {
        hero = { value: powerText, unit: "kW", label: this._t("power") };
        cells = [
          {
            label: gridPower < -0.05 ? this._t("export") : this._t("grid_import"),
            value: `${this._fmt(Math.abs(gridPower), 2)} kW`,
          },
          { label: this._t("energy"), value: `${this._fmt(energy, 1)} kWh` },
          { label: this._t("duration"), value: `${this._fmt(duration, 0)} min` },
        ];
      }

      setText("hero-value", hero.value);
      setText("hero-unit", hero.unit);
      setText("hero-label", hero.label);
      cells.forEach((cell, index) => {
        const node = root.querySelector(`[data-cell="${index + 1}"]`);
        setText(`g${index + 1}-label`, cell ? cell.label : "");
        setText(`g${index + 1}-value`, cell ? cell.value : "");
        if (node) node.classList.toggle("off", !cell);
      });
      const priceCfg = this._price();
      if (priceCfg > 0 && Number.isFinite(pvKwh)) {
        const pvRateCfg = Number.parseFloat(this._config.pv_price);
        const pvRate = Number.isFinite(pvRateCfg)
          ? pvRateCfg
          : Number(attrs.pv_price_per_kwh) || 0;
        const saved = pvKwh * Math.max(priceCfg - pvRate, 0);
        setText("saved-line", saved >= 0.01 ? `${this._fmt(saved, 2)} € ${this._t("saved")}` : "");
      }
    }

    // --- grid side: throttled, otherwise the card feels restless
    const now = Date.now();
    if (this._gridTs === undefined || now - this._gridTs >= GRID_REFRESH_MS) {
      this._gridTs = now;
      const gridPower = num(st[e.grid_power], NaN);
      const exporting = gridPower < -0.05;
      const colour = exporting ? EXPORT_COLOUR : IMPORT_COLOUR;

      setText("grid-value", this._fmt(Math.abs(gridPower), 2));
      setFill("grid-value", colour);
      setText("tile-grid-label", exporting ? this._t("export") : this._t("grid_import"));
      setText("tile-grid", this._fmt(Math.abs(gridPower), 2));
      setColour("tile-grid", colour);
      setColour("tile-grid-icon", colour);
      const stop = q("stop-grid");
      if (stop) stop.setAttribute("stop-color", colour);
      const ring = q("source-ring");
      if (ring && mode !== "pv" && mode !== "hybrid") ring.style.stroke = colour;
      const icon = q("source-icon");
      if (icon && mode !== "pv" && mode !== "hybrid") icon.setAttribute("fill", colour);

      const gridStream = q("stream-grid");
      if (gridStream) {
        gridStream.classList.toggle("active", Math.abs(gridPower) > 0.05);
        gridStream.style.setProperty("--dur", `${this._streamDuration(Math.abs(gridPower))}s`);
        gridStream.style.animationDirection = exporting ? "reverse" : "normal";
      }
    }

    // Live values of the automatic row: colour, status text and the switch state,
    // without rebuilding the card (that would drop an open details panel).
    const autoText = root.querySelector('[data-bind="auto-state"]');
    if (autoText) {
      const text = this._autoStatus();
      if (autoText.textContent !== text) autoText.textContent = text;
      const colour = this._autoStateColour(st[e.auto_state]?.state);
      if (autoText.style.color !== colour) autoText.style.color = colour;
    }
    const autoRow = root.querySelector(".auto");
    if (autoRow) {
      const look = this._autoLook();
      if (autoRow.dataset.auto !== look) autoRow.dataset.auto = look;
      if (autoText && autoText.title !== this._autoRule(true)) autoText.title = this._autoRule(true);
    }
    const autoSwitch = root.querySelector("[data-auto-toggle]");
    if (autoSwitch) {
      const entity = st[e.auto_armed];
      const look = this._autoLook();
      const pressed = String(["armed", "problem"].includes(look));
      if (autoSwitch.getAttribute("aria-pressed") !== pressed) autoSwitch.setAttribute("aria-pressed", pressed);
      autoSwitch.disabled = !entity || look === "unknown";
    }

    // Header: while the automatic holds the lock, say so instead of a bare
    // "Gesperrt" three times (subtitle, pill, segment).
    const autoHolds = this._showAuto() && mode === "lock" && ["armed", "problem"].includes(this._autoLook());
    const pill = root.querySelector(".pill");
    if (pill) {
      const text = autoHolds ? this._t("auto") : this._modeLabel(mode);
      const colour = autoHolds ? AUTO_COLOUR : MODE_COLORS[mode] || "#94a3b8";
      if (pill.textContent !== text) pill.textContent = text;
      if (pill.style.getPropertyValue("--accent") !== colour) pill.style.setProperty("--accent", colour);
      root.querySelectorAll(".logo").forEach((logo) => {
        if (logo.style.getPropertyValue("--accent") !== colour) logo.style.setProperty("--accent", colour);
      });
    }
    // The lock segment takes the automatic's colour while the automatic holds it,
    // so chip and segment visibly belong together.
    const lockButton = root.querySelector('button[data-mode="lock"]');
    if (lockButton) {
      const colour = autoHolds ? AUTO_COLOUR : MODE_COLORS.lock;
      if (lockButton.style.getPropertyValue("--accent") !== colour) lockButton.style.setProperty("--accent", colour);
    }
    if (autoHolds) {
      const sub = q("sub");
      const parts = [this._t("auto_sub")];
      if (!this._isLive()) parts.push(this._t("no_stream"));
      if (sub && sub.textContent !== parts.join(" · ")) sub.textContent = parts.join(" · ");
    }
  }

  /** Card face: locked, charging, finished summary or live house consumption. */
  _phase(mode) {
    const st = this._hass?.states || {};
    const e = this._entities;
    if (mode === "lock" || mode === "locked") return "locked";
    // No fresh reading is not the same as "nothing is charging": keep the face we
    // had instead of announcing the end of a charge that may still be running.
    const powerKnown = Number.isFinite(num(st[e.ev_power], NaN));
    if (!powerKnown) {
      return this._lastPhase || "live";
    }
    let phase = "live";
    if (num(st[e.ev_power]) >= this._noiseFloor()) {
      phase = "charging";
    } else if (this._hasSession()) {
      const status = st[e.wallbox_status]?.state || "";
      phase = PLUGGED_STATES.includes(status) ? "summary_plugged" : "summary";
    }
    if (powerKnown) this._lastPhase = phase;
    return phase;
  }

  /** Power above which the car counts as charging (from the integration if known). */
  _noiseFloor() {
    const attrs = this._hass?.states?.[this._entities.session_energy]?.attributes || {};
    const value = Number(attrs.noise_floor_kw);
    return Number.isFinite(value) && value > 0 ? value : NOISE_FLOOR_KW;
  }

  /** Is there a (finished) charge worth reporting? */
  _hasSession() {
    const st = this._hass?.states || {};
    const e = this._entities;
    const attrs = st[e.session_energy]?.attributes || {};
    const lastEnergy = Number.parseFloat(attrs.last_energy_kwh);
    return (
      num(st[e.session_energy]) > 0.05 ||
      num(st[e.session_duration]) > 0.5 ||
      (Number.isFinite(lastEnergy) && lastEnergy > 0)
    );
  }

  _isSummary(phase) {
    return phase === "summary" || phase === "summary_plugged";
  }

  _isLive() {
    const st = this._hass?.states || {};
    const grid = st[this._entities.grid_power];
    return Boolean(grid) && grid.state !== "unavailable" && grid.state !== "unknown";
  }

  /** Tariff for the cost line: card config, then integration option, then default. */
  _price() {
    const configured = this._config.price;
    const numeric = Number.parseFloat(configured);
    if (Number.isFinite(numeric)) return numeric;         // explicit, 0 disables it
    const attrs = this._hass?.states?.[this._entities.session_energy]?.attributes;
    if (attrs && "price_per_kwh" in attrs) {
      // The integration reports the tariff it uses – null means "off".
      return Number(attrs.price_per_kwh) || 0;
    }
    return DEFAULT_PRICE;
  }

  /** Slower, calmer flow: ~3.2 s idle down to 1.6 s at full power. */
  _streamDuration(power) {
    return clamp(3.2 - Math.min(Math.abs(power) || 0, 11) * 0.14, 1.6, 3.2).toFixed(2);
  }

  _iconPath(path, scale = 1.17) {
    return `<path d="${path}" transform="scale(${scale})"/>`;
  }

  _statusLabel(mode, charging) {
    if (mode === "lock" || mode === "locked") return this._t("locked");
    if (charging) return this._t("charging");
    const phase = this._phase(mode);
    this._lastPhase = phase;
    if (phase === "summary_plugged") return this._t("finished");
    if (phase === "summary") return this._t("last_charge");
    return this._t("idle");
  }

  _controlsTemplate(mode, e, st, compact = false) {
    const quotaEntity = st[e.pv_quota];
    const quota = quotaEntity ? num(quotaEntity) : 0;
    const step = Number(quotaEntity?.attributes?.step) || 10;
    this._quotaStep = step;
    const quotaAvailable = Number.isFinite(num(quotaEntity, NaN));
    const modes = ["lock", "grid", "pv", "hybrid"];

    return `
      <div class="controls">
        ${this._autoTemplate(e, st, compact)}
        <div class="segmented" role="group" aria-label="${this._t("mode")}">
          ${modes
            .map(
              (m) => `
            <button data-mode="${m}" class="${mode === m ? "sel" : ""}" style="--accent:${MODE_COLORS[m]}"
                    title="${this._modeLabel(m)}" aria-label="${this._modeLabel(m)}"
                    aria-pressed="${mode === m}"
                    ${st[e.charge_mode] ? "" : "disabled"}>
              ${this._icon(MODE_ICONS[m] || ICONS.flash)}
              ${compact ? "" : `<span>${this._modeLabel(m)}</span>`}
            </button>`
            )
            .join("")}
        </div>

        ${
          // The quota only applies to hybrid charging – showing it in the other
          // modes was noise.
          quotaAvailable && mode === "hybrid"
            ? `<div class="quota">
                 <div class="quota-head">
                   <span>${this._t("pv_quota")}</span>
                   <b id="quota-val">${this._fmt(quota, 0)} %</b>
                 </div>
                 <input id="quota" type="range" min="0" max="100" step="${step}" value="${quota}"
                        aria-label="${this._t("pv_quota")}" style="--fill:${quota}%" />
               </div>`
            : ""
        }
      </div>`;
  }

  /** Prefer the optimistic mode until the device confirms it. */
  _currentMode(st) {
    const observed =
      st[this._entities.charge_mode]?.state || st[this._entities.ev_state]?.state || "unknown";
    if (this._pendingMode) {
      if (observed === this._pendingMode) {
        this._pendingMode = null;
        // The structure depends on the mode (PV slider, tiles), so rebuild on
        // the next update instead of only patching values.
        this._signature = null;
      } else {
        return this._pendingMode;
      }
    }
    return observed;
  }

  async _openHistory() {
    if (this._history || this._historyOpening) return;
    this._historyOpening = true;
    const generation = this._historyGeneration;
    const button = this.shadowRoot.querySelector("[data-history]");
    button.disabled = true;
    try {
      // Lazy: no history traffic before this click.
      // Carry the cache-busting query of this module to its dependency, so a changed
      // view file is fetched even when the version string stayed the same.
      const assetVersion = new URL(import.meta.url).searchParams.get("v");
      const { HistoryView } = await import(
        `./ems-home-history.js${assetVersion ? `?v=${encodeURIComponent(assetVersion)}` : ""}`
      );
      if (!this.isConnected || generation !== this._historyGeneration) return;
      const options = this._historyOptions || historyConfig(undefined);
      this._history = new HistoryView(this, {
        ...options,
        vehicle: options.vehicle?.trim() || "",
        // An empty title keeps the translated "Verlauf"; only a real text replaces it.
        title: options.title?.trim() ? options.title : undefined,
      });
      this._history.open();
    } catch {
      this._history?.close();
      button.title = this._t("history_error");
      button.textContent = this._t("history_error");
    } finally {
      this._historyOpening = false;
      button.disabled = false;
    }
  }

  _attachHandlers() {
    this.shadowRoot.querySelector("[data-history]")?.addEventListener("click", () => this._openHistory());
    this.shadowRoot.querySelectorAll("button[data-mode]").forEach((button) => {
      button.addEventListener("click", () => this._setMode(button.dataset.mode, button));
    });

    this.shadowRoot.querySelector("[data-auto-toggle]")?.addEventListener("click", () => this._autoToggle());

    const range = this.shadowRoot.getElementById("quota");
    if (range) {
      const label = this.shadowRoot.getElementById("quota-val");
      range.addEventListener("pointerdown", () => { this._dragging = true; });
      range.addEventListener("pointerup", () => { this._dragging = false; });
      // Cancelled drags must not block external quota updates.
      range.addEventListener("pointercancel", () => { this._dragging = false; });
      range.addEventListener("pointerleave", () => {
        if (!range.matches(":active")) this._dragging = false;
      });
      range.addEventListener("input", () => {
        const value = Number.parseFloat(range.value);
        if (label) label.textContent = `${this._fmt(value, 0)} %`;
        range.style.setProperty("--fill", `${value}%`);
      });
      range.addEventListener("change", () => {
        const value = Number.parseFloat(range.value);
        clearTimeout(this._quotaTimer);
        this._quotaTimer = setTimeout(() => this._setQuota(value), 250);
      });
    }
  }

  _paintMode(mode) {
    const colour = MODE_COLORS[mode] || "#94a3b8";
    this.shadowRoot.querySelectorAll("button[data-mode]").forEach((btn) => {
      btn.classList.toggle("sel", btn.dataset.mode === mode);
    });
    const pill = this.shadowRoot.querySelector(".pill");
    if (pill) {
      pill.style.setProperty("--accent", colour);
      pill.textContent = this._modeLabel(mode);
    }
    this.shadowRoot.querySelectorAll(".logo").forEach((logo) => {
      logo.style.setProperty("--accent", colour);
    });
  }

  _setMode(mode, button) {
    const entity = this._entities.charge_mode;
    if (!entity || !this._hass) return;
    if (this._hass.states?.[entity]?.state === mode) return;

    // The device needs a moment; show the choice right away.
    this._pendingMode = mode;
    if (button) {
      button.classList.add("pending");
      setTimeout(() => button.classList.remove("pending"), 4000);
    }
    // Paint immediately; preserve buttons until the device confirms the mode.
    this._paintMode(mode);
    this._signature = this._structureSignature();

    clearTimeout(this._modeTimer);
    this._modeTimer = setTimeout(() => {
      if (!this._pendingMode) return;
      this._pendingMode = null;
      if (this._hass) this._render();
    }, 20000);

    this._hass.callService("select", "select_option", {
      entity_id: entity,
      option: mode,
    });
  }

  disconnectedCallback() {
    this._historyGeneration = (this._historyGeneration || 0) + 1;
    this._history?.close();
    clearTimeout(this._quotaTimer);
    clearTimeout(this._modeTimer);
    clearTimeout(this._autoConfirmTimer);
    this._autoConfirmUntil = 0;
    this._pendingMode = null;
    this._dragging = false;
    this._signature = null;
  }

  _setQuota(value) {
    const entity = this._entities.pv_quota;
    if (!entity || !this._hass) return;
    // keep to the step the entity offers – the firmware drops anything between
    const step = this._quotaStep || 10;
    const rounded = Math.round(value / step) * step;
    this._hass.callService("number", "set_value", {
      entity_id: entity,
      value: rounded,
    });
  }

  _uid() {
    if (!this.__uid) this.__uid = Math.random().toString(36).slice(2, 8);
    return this.__uid;
  }

  _styles() {
    return `
      :host { display: block; color: var(--primary-text-color, inherit); }
      ha-card {
        background: var(--ha-card-background, var(--card-background-color, #1c1c1e));
        border-radius: var(--ha-card-border-radius, 20px);
        border: 1px solid var(--ha-card-border-color, var(--divider-color, rgba(255,255,255,.08)));
        overflow: hidden;
      }
      .wrap {
        padding: 18px 18px 16px;
        background:
          radial-gradient(120% 120% at 0% 0%, rgba(56,189,248,.10), transparent 55%),
          radial-gradient(100% 100% at 100% 0%, rgba(34,197,94,.08), transparent 60%);
      }
      header { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
      .brand { display: flex; align-items: center; gap: 12px; min-width: 0; }
      .logo {
        width: 38px; height: 38px; flex: 0 0 38px;
        display: grid; place-items: center; border-radius: 12px;
        background: color-mix(in srgb, var(--accent) 18%, transparent);
        border: 1px solid color-mix(in srgb, var(--accent) 35%, transparent);
      }
      .logo svg { width: 20px; height: 20px; fill: var(--accent); }
      .titles { min-width: 0; }
      h1 {
        margin: 0; font-size: 1.05rem; font-weight: 600; letter-spacing: .2px;
        color: var(--primary-text-color); white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
      }
      .sub { font-size: .78rem; color: var(--secondary-text-color); }
      .sub em { font-style: normal; color: var(--warning-color, #f59e0b); }
      [data-history] { position: relative; font: inherit; font-size: .72rem; cursor: pointer; color: var(--primary-text-color); background: transparent; border: 1px solid var(--divider-color); border-radius: 10px; padding: 5px 8px; }
      /* 44 px of hit area around the 24 px button; the visible box stays small */
      [data-history]::before { content: ""; position: absolute; inset: -10px -3px; }
      .badges { display: flex; align-items: center; gap: 10px; }
      .pill {
        font-size: .72rem; font-weight: 600; letter-spacing: .4px; text-transform: uppercase;
        padding: 5px 11px; border-radius: 999px;
        /* pure #f59e0b / #38bdf8 on a white card is 1.8:1: mix toward the text colour */
        color: color-mix(in srgb, var(--accent) 50%, var(--primary-text-color));
        background: color-mix(in srgb, var(--accent) 14%, transparent);
        border: 1px solid color-mix(in srgb, var(--accent) 35%, transparent);
      }
      .status {
        width: 9px; height: 9px; border-radius: 50%;
        background: var(--disabled-text-color, #6b7280); box-shadow: 0 0 0 0 rgba(56,189,248,.6);
      }
      .status.on { background: #38bdf8; animation: halo 1.8s ease-out infinite; }
      @keyframes halo {
        0% { box-shadow: 0 0 0 0 rgba(56,189,248,.55); }
        70% { box-shadow: 0 0 0 10px rgba(56,189,248,0); }
        100% { box-shadow: 0 0 0 0 rgba(56,189,248,0); }
      }

      .flow { margin: 8px -4px 2px; }
      .flow-svg { width: 100%; height: auto; display: block; overflow: visible; }
      .rail { fill: none; stroke: var(--divider-color, rgba(255,255,255,.12)); stroke-width: 3; stroke-linecap: round; opacity: .8; }
      .stream {
        fill: none; stroke: var(--stroke); stroke-width: 6; stroke-linecap: round;
        stroke-dasharray: 2 16; opacity: 0;
      }
      .stream.active {
        opacity: 1;
        animation: flow var(--dur, 3.2s) linear infinite;
        filter: drop-shadow(0 0 4px currentColor);
      }
      /* dash period is 18px – the offset must be a multiple of it to loop seamlessly */
      @keyframes flow { to { stroke-dashoffset: -72; } }

      .node .ring {
        fill: none;
        stroke-width: 2;
        opacity: .85;
      }
      .node .label {
        font-size: 12px; font-weight: 600; text-anchor: middle;
        fill: color-mix(in srgb, var(--primary-text-color) 68%, transparent);
      }
      .node .car-label {
        color: color-mix(in srgb, var(--primary-text-color) 68%, transparent);
        text-align: center; line-height: 13px; overflow-wrap: anywhere;
        display: -webkit-box; -webkit-box-orient: vertical;
        -webkit-line-clamp: 2; overflow: hidden;
      }
      .node .label.narrow { font-size: 10.5px; letter-spacing: -.2px; }
      .node .value { font-size: 15px; font-weight: 700; text-anchor: middle; fill: var(--primary-text-color); }
      .node .value.small { font-size: 12px; font-weight: 600; fill: var(--secondary-text-color); }
      .node .unit { font-size: 10px; font-weight: 500; opacity: .75; }
      .hub-ring { stroke-width: 3; }
      .hub.pulsing .hub-ring { animation: pulse 2.2s ease-in-out infinite; transform-origin: 210px 58px; }
      @keyframes pulse {
        0%, 100% { opacity: .55; transform: scale(1); }
        50% { opacity: 1; transform: scale(1.06); }
      }

      .stats {
        display: grid; grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 8px; margin-top: 6px;
      }
      .caption {
        display: flex; align-items: baseline; gap: 6px; justify-content: flex-end;
        margin-top: 8px; font-size: .74rem; color: var(--secondary-text-color);
      }
      .caption b { color: var(--primary-text-color); font-size: .86rem; }
      .caption .muted { opacity: .6; }
      .split {
        margin-top: 2px; text-align: right; font-size: .68rem;
        color: var(--secondary-text-color); opacity: .9;
      }
      .split .saved { color: #22c55e; font-weight: 600; }

      .result {
        margin-top: 10px; padding: 13px 15px; border-radius: 16px;
        background: color-mix(in srgb, var(--primary-text-color) 5%, transparent);
        border: 1px solid color-mix(in srgb, var(--primary-text-color) 8%, transparent);
      }
      .result-row { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; }
      .result-label {
        display: block; font-size: .64rem; text-transform: uppercase; letter-spacing: .5px;
        color: var(--secondary-text-color);
      }
      .ended-body b { display: block; }
      .result-ref { font-size: .78rem; font-weight: 550; color: var(--secondary-text-color); margin-left: .45rem; }
      .result-main b { font-size: 1.45rem; font-weight: 700; letter-spacing: -.4px; color: var(--primary-text-color); }
      .result-saved { font-size: .84rem; font-weight: 650; color: #22c55e; white-space: nowrap; }
      .result-split { margin-top: 5px; font-size: .7rem; color: var(--secondary-text-color); }
      .glyph { transform-box: fill-box; }
      .tile {
        display: flex; align-items: center; gap: 8px; min-width: 0;
        padding: 9px 9px; border-radius: 14px;
        background: color-mix(in srgb, var(--primary-text-color) 5%, transparent);
        border: 1px solid color-mix(in srgb, var(--primary-text-color) 7%, transparent);
      }
      .tile-icon svg { width: 17px; height: 17px; fill: currentColor; }
      .tile-body { display: flex; flex-direction: column; min-width: 0; }
      .tile-label {
        font-size: .62rem; text-transform: uppercase; letter-spacing: .4px;
        color: color-mix(in srgb, var(--primary-text-color) 62%, transparent);
        overflow-wrap: anywhere;  /* two short lines beat "Ladeleistu…" */
      }
      .tile-value { font-size: 1.02rem; font-weight: 650; line-height: 1.15; }
      .tile-value small { font-size: .62rem; font-weight: 500; margin-left: 3px; opacity: .65; }

      .controls { margin-top: 14px; display: flex; flex-direction: column; gap: 12px; }
      .segmented {
        display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px;
        background: color-mix(in srgb, var(--primary-text-color) 5%, transparent);
        padding: 5px; border-radius: 14px;
      }
      .segmented button {
        display: flex; align-items: center; justify-content: center; gap: 6px;
        padding: 9px 6px; min-height: 44px; border: 0; border-radius: 10px; cursor: pointer;
        background: transparent; color: var(--secondary-text-color);
        font: inherit; font-size: .78rem; font-weight: 600;
        transition: background .18s ease, color .18s ease, transform .12s ease;
      }
      .segmented button svg { width: 16px; height: 16px; fill: currentColor; }
      .segmented button:hover:not(:disabled) { color: var(--primary-text-color); }
      .segmented button:active:not(:disabled) { transform: scale(.97); }
      .segmented button.sel {
        /* mixed toward the text colour: raw amber/grey/violet on a light card is 2-4:1 */
        color: color-mix(in srgb, var(--accent) 50%, var(--primary-text-color));
        background: color-mix(in srgb, var(--accent) 16%, var(--ha-card-background, var(--card-background-color, #1c1c1e)));
        box-shadow: 0 2px 10px color-mix(in srgb, var(--accent) 22%, transparent);
      }
      .segmented button:disabled { opacity: .4; cursor: default; }
      .segmented button.pending { opacity: .65; }

      /* The automatic sits on top of the mode bar, its chip above "Gesperrt":
         switching it on locks the wallbox, so the two belong together. */
      .auto {
        --auto: #8b5cf6;
        /* text tones mixed toward the theme's text colour: readable on light and dark */
        --auto-ink: color-mix(in srgb, var(--auto) 70%, var(--primary-text-color));
        --auto-ok: color-mix(in srgb, var(--success-color, #43a047) 62%, var(--primary-text-color));
        --auto-bad: color-mix(in srgb, var(--error-color, #db4437) 70%, var(--primary-text-color));
        --auto-warn: color-mix(in srgb, var(--warning-color, #f59e0b) 50%, var(--primary-text-color));
        display: flex; align-items: center; gap: 10px;
        padding: 0 5px; min-height: 36px;
        margin-bottom: -4px;  /* 8 px to the mode bar inside the 12 px column gap */
      }
      .auto-chip {
        position: relative; flex: 0 0 auto;
        display: inline-flex; align-items: center; gap: 6px;
        height: 34px; padding: 0 12px 0 10px; border-radius: 999px;
        /* 50 %: >= 3:1 for the outline of a control that can be tapped (2.3:1 at 38 %) */
        border: 1px solid color-mix(in srgb, var(--primary-text-color) 50%, transparent);
        background: transparent; color: var(--primary-text-color);
        font: inherit; font-size: .78rem; font-weight: 600; white-space: nowrap;
        transition: background .18s ease, color .18s ease, border-color .18s ease;
      }
      button.auto-chip { cursor: pointer; }
      /* 44 px hit area around a 34 px chip */
      button.auto-chip::before { content: ""; position: absolute; inset: -5px -2px; }
      .auto-chip svg { width: 16px; height: 16px; fill: currentColor; }
      button.auto-chip:hover:not(:disabled) { color: var(--primary-text-color); }
      button.auto-chip:disabled { opacity: .45; cursor: default; border-style: dashed; }
      .auto-dot { display: none; width: 7px; height: 7px; border-radius: 50%; background: currentColor; }
      .auto[data-auto="armed"] .auto-chip,
      .auto[data-auto="problem"] .auto-chip {
        color: var(--auto-ink);
        border-color: color-mix(in srgb, var(--auto) 55%, transparent);
        background: color-mix(in srgb, var(--auto) 16%, var(--ha-card-background, var(--card-background-color, #1c1c1e)));
      }
      .auto[data-auto="armed"] .auto-dot { display: block; animation: auto-watch 1.8s ease-in-out infinite; }
      .auto[data-auto="problem"] .auto-dot { display: block; background: var(--error-color, #db4437); }
      .auto[data-auto="confirm"] .auto-chip {
        color: var(--auto-warn);
        border-color: color-mix(in srgb, var(--warning-color, #f59e0b) 60%, transparent);
        background: color-mix(in srgb, var(--warning-color, #f59e0b) 14%, transparent);
      }
      .auto[data-auto="pending"] .auto-chip {
        color: var(--secondary-text-color);
        background: color-mix(in srgb, var(--primary-text-color) 8%, transparent);
      }
      .auto[data-auto="done"] .auto-chip {
        color: var(--auto-ok);
        border-color: color-mix(in srgb, var(--success-color, #43a047) 45%, transparent);
        background: color-mix(in srgb, var(--success-color, #43a047) 14%, transparent);
      }
      @keyframes auto-watch { 0%, 100% { opacity: .35; } 50% { opacity: 1; } }
      @media (prefers-reduced-motion: reduce) { .auto-dot { animation: none !important; } }
      .auto-state {
        flex: 1; min-width: 0; font-size: .8125rem; line-height: 1.3;
        color: var(--secondary-text-color); overflow-wrap: anywhere;
      }
      .wrap > .auto { margin-top: 14px; margin-bottom: 0; }  /* controls hidden */
      .auto.cmp { gap: 8px; }
      .compact .auto + .segmented { margin-top: 0; }
      .quota { transition: opacity .2s ease; }
      .quota.dim { opacity: .55; }
      .quota-head {
        display: flex; justify-content: space-between; align-items: baseline;
        font-size: .74rem; color: var(--secondary-text-color); margin-bottom: 2px;
      }
      .quota-head b { color: var(--primary-text-color); font-size: .85rem; }
      input[type="range"] {
        -webkit-appearance: none; appearance: none; width: 100%; height: 6px; border-radius: 999px;
        background: linear-gradient(90deg, #22c55e 0%, #22c55e var(--fill, 0%), var(--divider-color, #3f3f46) var(--fill, 0%));
        outline: none; cursor: pointer;
      }
      input[type="range"]:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 6px; }
      input[type="range"]::-webkit-slider-thumb {
        -webkit-appearance: none; width: 17px; height: 17px; border-radius: 50%;
        background: #22c55e; border: 3px solid var(--ha-card-background, var(--card-background-color, #1c1c1e));
        box-shadow: 0 0 0 3px color-mix(in srgb, #22c55e 25%, transparent);
      }
      input[type="range"]::-moz-range-thumb {
        width: 14px; height: 14px; border-radius: 50%; background: #22c55e; border: 3px solid var(--ha-card-background, var(--card-background-color, #1c1c1e));
      }

      .ended {
        display: flex; align-items: center; gap: 11px;
        margin: 12px 0 10px; padding: 12px 13px; border-radius: 14px;
        background: color-mix(in srgb, #22c55e 9%, transparent);
        border: 1px solid color-mix(in srgb, #22c55e 26%, transparent);
      }
      .ended-icon svg { width: 22px; height: 22px; fill: #22c55e; }
      .ended-body { display: flex; flex-direction: column; min-width: 0; }
      .ended-body b { font-size: .84rem; font-weight: 650; color: var(--primary-text-color); }
      .ended-body span { font-size: .73rem; color: var(--secondary-text-color); }
      .ended-body em { font-style: normal; }

      .locked .stats, .locked .flow { display: none; }
      .locked .wrap { padding-bottom: 18px; }
      /* ---- compact layout: vertical, no flow, no 2x2 grid ---- */
      .compact .wrap { padding: 14px; }
      .compact .flow { display: none; }
      .cmp-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 8px; }
      .cmp-titles { min-width: 0; display: flex; flex-direction: column; }
      .cmp-title {
        font-size: .95rem; font-weight: 600; color: var(--primary-text-color);
        white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
      }
      .cmp-head .sub { font-size: .72rem; }
      .cmp-badges { display: flex; align-items: center; gap: 7px; flex: 0 0 auto; }
      .cmp-badges .pill { font-size: .64rem; padding: 4px 8px; }

      .cmp-hero { display: flex; flex-direction: column; margin: 12px 0 10px; }
      .cmp-hero-value {
        font-size: 1.85rem; font-weight: 700; line-height: 1.05; letter-spacing: -.6px;
        color: var(--primary-text-color);
      }
      .cmp-hero-value small { font-size: .78rem; font-weight: 500; margin-left: 4px; opacity: .6; }
      .cmp-hero-label {
        font-size: .64rem; text-transform: uppercase; letter-spacing: .5px;
        color: var(--secondary-text-color); margin-top: 2px;
      }

      .cmp-grid {
        display: grid; grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 8px; padding-top: 10px;
        border-top: 1px solid color-mix(in srgb, var(--primary-text-color) 8%, transparent);
      }
      .cmp-cell { display: flex; flex-direction: column; min-width: 0; }
      .cmp-cell.off { display: none; }
      .cmp-label {
        font-size: .58rem; text-transform: uppercase; letter-spacing: .4px;
        color: var(--secondary-text-color); white-space: nowrap;
        overflow: hidden; text-overflow: ellipsis;
      }
      .cmp-value { font-size: .88rem; font-weight: 650; color: var(--primary-text-color); white-space: nowrap; }

      .cmp-cost {
        margin-top: 10px; font-size: .72rem; color: var(--secondary-text-color);
        display: flex; align-items: baseline; gap: 5px; flex-wrap: wrap;
      }
      .cmp-cost b { color: var(--primary-text-color); font-size: .82rem; }
      .cmp-cost .muted { opacity: .6; }
      .cmp-saved { font-size: .7rem; font-weight: 600; color: #22c55e; }
      .cmp-saved:empty { display: none; }

      .compact .segmented { grid-template-columns: repeat(4, 1fr); gap: 5px; padding: 4px; margin-top: 12px; }
      .compact .segmented button { padding: 9px 4px; }
      .compact .segmented button span { display: none; }
      .compact .segmented button svg { width: 17px; height: 17px; }
      .compact .quota { margin-top: 10px; }
      .compact .quota-head { font-size: .68rem; }

      @media (max-width: 420px) {
        .segmented button span { display: none; }
      }
    `;
  }
}

const MODE_ICONS = {
  lock: ICONS.lock,
  grid: ICONS.plug,
  pv: ICONS.sun,
  hybrid: ICONS.flash,
};

/* ------------------------------------------------------------------ */
/* Visual editor                                                       */
/* ------------------------------------------------------------------ */

class EmsHomeCardEditor extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = {};
  }

  setConfig(config) {
    this._config = { ...config };
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    if (!this._form) return;
    this._form.hass = hass;
    // Period names and vehicle suggestions depend on hass: rebuild them when the
    // language or the stored vehicles change (also when hass arrives after setConfig).
    const key = `${hass?.locale?.language || hass?.language || ""}|${this._vehicles().join("\u0001")}`;
    if (key !== this._schemaKey) {
      this._schemaKey = key;
      this._form.schema = this._schema();
    }
  }

  _t(key) {
    return strings(this._hass).editor?.[key] ?? key;
  }

  /** Vehicles known to the stored history, as suggestions. */
  _vehicles() {
    const names = new Set();
    for (const state of Object.values(this._hass?.states || {})) {
      const stored = state.attributes?.by_vehicle;
      if (stored && typeof stored === "object") Object.keys(stored).forEach((name) => names.add(name));
    }
    return [...names].sort((a, b) => a.localeCompare(b));
  }

  _schema() {
    return [
      { name: "title", selector: { text: {} } },
      {
        name: "layout",
        selector: {
          select: {
            mode: "dropdown",
            options: [
              { value: "full", label: this._t("full") },
              { value: "compact", label: this._t("compact") },
            ],
          },
        },
      },
      { name: "show_flows", selector: { boolean: {} } },
      { name: "show_controls", selector: { boolean: {} } },
      { name: "show_automatic", selector: { boolean: {} } },
      { name: "show_history", selector: { boolean: {} } },
      {
        name: "price",
        default: DEFAULT_PRICE,
        selector: { number: { min: 0, max: 5, step: 0.01, mode: "box" } },
      },
      { name: "pv_price", selector: { number: { min: 0, max: 5, step: 0.01, mode: "box" } } },
      // Only while the button exists: settings for a window nobody can open would confuse.
      ...(this._config.show_history === false ? [] : [{
        name: "history",
        type: "expandable",
        icon: "mdi:chart-bar",
        schema: [
          { name: "period", label_key: "history_period", selector: { select: { mode: "dropdown",
            options: HISTORY_PERIODS.map((value) => ({ value, label: this._t(`period_${value}`) })) } } },
          { name: "window", label_key: "history_window", selector: { select: { mode: "dropdown",
            options: HISTORY_WINDOWS.map((value) => ({ value, label: this._t(`history_window_${value}`) })) } } },
          { name: "metric", label_key: "history_metric", selector: { select: { mode: "dropdown",
            options: HISTORY_METRICS.map((value) => ({ value, label: this._t(`history_${value}`) })) } } },
          { name: "title", label_key: "history_title", selector: { text: {} } },
          { name: "vehicle", label_key: "history_vehicle", selector: { select: { mode: "dropdown", custom_value: true,
            options: [{ value: "", label: this._t("history_all") },
                      ...this._vehicles().map((name) => ({ value: name, label: name }))] } } },
          ...HISTORY_SWITCHES.map((name) => ({ name, label_key: `history_${name}`, selector: { boolean: {} } })),
          { name: "page_size", label_key: "history_page_size", selector: { number: { min: 1, max: 50, step: 1, mode: "box" } } },
        ],
      }]),
      {
        name: "entities",
        type: "expandable",
        schema: [
          { name: "grid_power", selector: { entity: { domain: "sensor" } } },
          { name: "ev_power", selector: { entity: { domain: "sensor" } } },
          { name: "charge_mode", selector: { entity: { domain: "select" } } },
          { name: "pv_quota", selector: { entity: { domain: "number" } } },
          { name: "wallbox_status", selector: { entity: { domain: "sensor" } } },
          { name: "session_duration", selector: { entity: { domain: "sensor" } } },
          { name: "session_energy", selector: { entity: { domain: "sensor" } } },
        ],
      },
    ];
  }

  _render() {
    if (!this.shadowRoot) return;
    this.shadowRoot.innerHTML = `
      <style>
        ha-form { display: block; padding: 4px 0; }
        .hint {
          display: flex; flex-wrap: wrap; align-items: center; gap: 6px;
          margin-top: 10px; padding-top: 10px;
          border-top: 1px solid var(--divider-color);
          font-size: .8rem; line-height: 1.35; color: var(--secondary-text-color);
        }
        .hint a { color: var(--primary-color); font-weight: 600; text-decoration: none; }
        .hint a:hover { text-decoration: underline; }
      </style>
      <ha-form></ha-form>
      <div class="hint">
        <span>${this._t("hint")}</span>
        <a href="/config/integrations/integration/ems_home" target="_top">${this._t("settings")}</a>
      </div>
    `;
    const form = this.shadowRoot.querySelector("ha-form");
    form.hass = this._hass;
    // Old keys still decide what the switch shows, so an existing card opens with
    // the state it really has.
    // Show the effective values, so an untouched block reads "Monat, kWh, an, an".
    let history;
    try { history = historyConfig(this._config.history); } catch { history = { ...HISTORY_DEFAULTS, ...this._config.history }; }
    form.data = {
      ...this._config,
      // Booleans that default to on must read on: an absent key is "true" for the card.
      show_flows: this._config.show_flows !== false,
      show_controls: this._config.show_controls !== false,
      show_automatic: showAutomatic(this._config),
      show_history: this._config.show_history !== false,
      history: { ...history, vehicle: history.vehicle ?? "", title: history.title ?? "" },
    };
    form.schema = this._schema();
    form.computeLabel = (schema) => this._t(schema.label_key || schema.name);
    form.computeHelper = (schema) => {
      const helper = strings(this._hass).editor?.[`${schema.label_key || schema.name}_helper`];
      return helper || undefined;
    };
    form.addEventListener("value-changed", (ev) => {
      ev.stopPropagation();
      const before = this._config;
      this._config = { ...this._config, ...ev.detail.value };
      // One name in the YAML: the editor writes show_automatic and drops the beta aliases.
      if ("show_automatic" in ev.detail.value) {
        delete this._config.show_auto_charge;
        delete this._config.show_auto;
      }
      // Keep the YAML short: only what differs from the defaults stays in the block.
      if (this._config.history && typeof this._config.history === "object") {
        const trimmed = {};
        for (const [key, value] of Object.entries(this._config.history)) {
          if (value === undefined || value === null || (typeof value === "string" && !value.trim())) continue;
          if (HISTORY_DEFAULTS[key] === value) continue;
          trimmed[key] = value;
        }
        if (Object.keys(trimmed).length) this._config.history = trimmed;
        else delete this._config.history;
      }
      // Switches that default to on are shown on; don't write them unless they were
      // already in the YAML or are switched off.
      for (const key of ["show_flows", "show_controls", "show_automatic", "show_history"]) {
        if (this._config[key] === true && !(key in before)) delete this._config[key];
      }
      this.dispatchEvent(
        new CustomEvent("config-changed", {
          detail: { config: this._config },
          bubbles: true,
          composed: true,
        })
      );
    });
    this._form = form;
  }
}

/* ------------------------------------------------------------------ */
/* Registration                                                        */
/* ------------------------------------------------------------------ */

if (!customElements.get("ems-home-card")) {
  customElements.define("ems-home-card", EmsHomeCard);
}
if (!customElements.get("ems-home-card-editor")) {
  customElements.define("ems-home-card-editor", EmsHomeCardEditor);
}

window.customCards = window.customCards || [];
if (!window.customCards.some((card) => card.type === "ems-home-card")) {
  window.customCards.push({
    type: "ems-home-card",
    name: "eMS Home Card",
    description: strings({ language: navigator.language }).editor.description,
    preview: true,
    documentationURL: "https://github.com/TorbenStriegel/eMS-Home-HomeAssistant",
  });
}

console.info(`%c EMS-HOME-CARD %c ${VERSION} `, "background:#0f766e;color:#fff;border-radius:3px 0 0 3px", "background:#134e4a;color:#a7f3d0;border-radius:0 3px 3px 0");
