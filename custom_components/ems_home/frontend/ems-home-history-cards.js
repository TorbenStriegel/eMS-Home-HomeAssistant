/** Standalone dashboards over the same history view, sensors and services. */
// The view module is imported with the same cache-busting query this module was
// loaded with, so an update cannot leave an old view behind for four hours.
const _version = new URL(import.meta.url).searchParams.get("v");
const {HistoryView, STRINGS, VIEW_STYLES, PARTS, PAGE_SIZE, CHEVRON, esc, numeric} = await import(
  `./ems-home-history.js${_version ? `?v=${encodeURIComponent(_version)}` : ""}`
);

const PERIODS = ["week", "month", "year", "total"];
const WINDOWS = ["rolling", "calendar"];
const METRICS = ["energy", "cost"];
const SWITCHES = [...Object.keys(PARTS), "show_sessions", "show_export"];
const STYLES = `
  :host { display: block; min-width: 0; box-sizing: border-box; }
  ha-card { display: block; overflow: hidden; box-sizing: border-box; max-width: 100%; }
  .history-view[data-chart] { padding: 12px; }
  .history-view[data-chart] .history-periods { display: none; }
  .history-view[data-chart] .history-kpi > small:last-child { display: none; }
  .history-view[data-chart] .history-column > span { display: block; overflow: hidden; white-space: nowrap; }
  .history-view[data-chart] .history-kpi { padding: 6px; }
  .history-view[data-chart] .history-kpi b { font-size: .9rem; }
  .history-view[data-chart] .history-track { height: 64px; }
  .history-view[data-chart] figure { margin-bottom: 0; }
  .history-view [data-status]:empty { display: none; }
`;

class HistoryCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({mode: "open"});
    this._config = {period: "month", layout: "full", months: 12, metric: "energy"};
    this._entities = {};
  }

  get chartOnly() { return false; }

  setConfig(config = {}) {
    const next = {period: "month", layout: "full", months: 12, metric: "energy", ...config};
    if (!PERIODS.includes(next.period)) throw new Error("period: week | month | year | total");
    if (!this.chartOnly && !["full", "compact"].includes(next.layout)) throw new Error("layout: full | compact");
    // Since 1.4.1 the bars follow the calendar period of the figures, so `months` has
    // nothing left to shape. It stays accepted, so an existing dashboard keeps loading.
    if (this.chartOnly && (!Number.isInteger(next.months) || next.months < 6 || next.months > 24)) {
      throw new Error("months: integer 6–24");
    }
    if (!METRICS.includes(next.metric)) throw new Error("metric: energy | cost");
    if (next.window !== undefined && !WINDOWS.includes(next.window)) throw new Error("window: rolling | calendar");
    if (next.title !== undefined && typeof next.title !== "string") throw new Error("title: string");
    for (const name of SWITCHES) {
      if (next[name] !== undefined && typeof next[name] !== "boolean") throw new Error(`${name}: boolean`);
    }
    if (next.page_size !== undefined && (!Number.isInteger(next.page_size) || next.page_size < 1 || next.page_size > 50)) {
      throw new Error("page_size: integer 1–50");
    }
    if (next.vehicle !== undefined && typeof next.vehicle !== "string") throw new Error("vehicle: string");
    if (next.entities !== undefined && (!next.entities || typeof next.entities !== "object" || Array.isArray(next.entities) ||
        Object.values(next.entities).some(value => typeof value !== "string"))) throw new Error("entities: role → entity_id");
    this._dispose();
    this._config = next;
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    if (this._history) this._history.update();
    else this._render();
  }

  connectedCallback() { this._render(); }
  disconnectedCallback() { this._dispose(); }

  _dispose() {
    // Invalidate in-flight reads/deletes without triggering the modal close path.
    if (this._history) {
      this._history.closed = true;
      this._history.resizeObserver?.disconnect();
      this._history.resizeObserver = null;
      ++this._history.revision;
      if (this._history._expiryTimer) {
        clearTimeout(this._history._expiryTimer);
        this._history._expiryTimer = null;
      }
      this._history = null;
    }
  }

  _render() {
    if (!this._hass || !this.isConnected || this._history) return;
    this.shadowRoot.innerHTML = "<ha-card></ha-card>";
    const style = document.createElement("style");
    style.textContent = STYLES;
    // The switches and the page size keep their names from the configuration. The list is
    // opt-in here: the ledger is an advanced view, not a default.
    const view = new HistoryView(this, {
      ...this._config,
      standalone: true,
      chartOnly: this.chartOnly,
      vehicle: this.chartOnly ? "" : this._config.vehicle,
      // The compact layout is a tile: same data, a fraction of the controls.
      compact: !this.chartOnly && this._config.layout === "compact",
    });
    this._history = view;
    view.open();
    view.panel.dataset.layout = this._config.layout;
    if (this.chartOnly) view.panel.setAttribute("data-chart", "");
    // Append after the shared styles so compact/narrow-grid rules take precedence.
    this.shadowRoot.appendChild(style);
  }

  _t(key) {
    const lang = (this._hass?.locale?.language || this._hass?.language || "en").slice(0, 2);
    return (STRINGS[lang] || STRINGS.en)[key] ?? STRINGS.en[key] ?? key;
  }

  _fmt(value, digits = 2) {
    if (!Number.isFinite(value)) return "–";
    try {
      return new Intl.NumberFormat(this._hass?.locale?.language || this._hass?.language || "en", {
        minimumFractionDigits: digits, maximumFractionDigits: digits,
      }).format(value);
    } catch { return value.toFixed(digits); }
  }

  _modeLabel(mode) { return this._t("modes")[mode] || "–"; }

  _whenLabel(iso) {
    const date = new Date(iso);
    if (!iso || Number.isNaN(date.getTime())) return "";
    return date.toLocaleString(this._hass?.locale?.language || this._hass?.language || "en", {
      year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit",
    });
  }

  getCardSize() {
    if (!this.chartOnly) return this._config.layout === "compact" ? 4 : 10;
    const height = this.shadowRoot.querySelector("ha-card")?.getBoundingClientRect().height;
    return height ? Math.ceil(height / 50) : 5;
  }
  static getConfigElement() { return document.createElement("ems-home-history-card-editor"); }
  static getStubConfig() { return {period: "month", layout: "full", metric: "energy"}; }
}

const CAR_ICON = `<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M5,11L6.5,6.5H17.5L19,11M17.5,16A1.5,1.5 0 0,1 16,14.5A1.5,1.5 0 0,1 17.5,13A1.5,1.5 0 0,1 19,14.5A1.5,1.5 0 0,1 17.5,16M6.5,16A1.5,1.5 0 0,1 5,14.5A1.5,1.5 0 0,1 6.5,13A1.5,1.5 0 0,1 8,14.5A1.5,1.5 0 0,1 6.5,16M18.92,6C18.72,5.42 18.16,5 17.5,5H6.5C5.84,5 5.28,5.42 5.08,6L3,12V20A1,1 0 0,0 4,21H5A1,1 0 0,0 6,20V19H18V20A1,1 0 0,0 19,21H20A1,1 0 0,0 21,20V12L18.92,6Z"/></svg>`;

const CAR_STYLES = `
  .history-view.cars-view figure { margin-bottom: 0; }
  .history-view .cars-choice { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 12px; }
  .history-view .cars-choice button {
    display: inline-flex; align-items: center; gap: 6px; border-radius: 22px; max-width: 100%;
    overflow-wrap: anywhere; text-align: start;
  }
  .history-view .cars-choice button::before {
    content: ""; flex: none; width: 10px; height: 10px; border-radius: 50%; box-sizing: border-box;
    border: 2px solid var(--secondary-text-color);
  }
  .history-view .cars-choice button[aria-pressed="true"]::before { border-color: var(--history-bar); background: var(--history-bar); }
  .history-view .cars-choice button[aria-pressed="false"] { color: var(--secondary-text-color); }
  .history-view .cars-list { list-style: none; margin: 0; padding: 0; }
  .history-view .cars-row { padding: 6px 0; border-top: 1px solid var(--divider-color); }
  .history-view .cars-head {
    display: grid; grid-template-columns: 38px minmax(0, 1fr) auto; gap: 2px 12px; align-items: center;
    box-sizing: border-box; width: 100%; padding: 6px 0; border: 0; border-radius: 8px; background: none;
    font: inherit; color: inherit; text-align: start;
  }
  .history-view .cars-head:disabled { opacity: 1; }
  .history-view .cars-head .history-chevron { margin-inline-start: 2px; vertical-align: -3px; }
  .history-view .cars-sessions { padding: 6px 0 8px; }
  .history-view .cars-icon {
    display: grid; place-items: center; width: 38px; height: 38px; border-radius: 50%; color: var(--history-bar);
    background: color-mix(in srgb, var(--history-bar) 14%, transparent);
  }
  .history-view .cars-name { font-size: .95rem; font-weight: 600; overflow-wrap: anywhere; }
  .history-view .cars-name small { display: block; font-weight: 400; line-height: 1.4; }
  .history-view .cars-values { text-align: end; white-space: nowrap; font-variant-numeric: tabular-nums; }
  .history-view .cars-values b { display: block; font-size: 1.15rem; font-weight: 600; line-height: 1.25; }
  .history-view .cars-values span { display: block; font-size: .85rem; color: var(--secondary-text-color); }
  .history-view .cars-share { grid-column: 1 / -1; display: flex; align-items: center; gap: 10px; margin-top: 8px; }
  .history-view .cars-track {
    flex: 1 1 auto; min-width: 0; height: 10px; border-radius: 5px; overflow: hidden;
    background: color-mix(in srgb, var(--secondary-text-color) 16%, transparent);
  }
  .history-view .cars-bar { display: flex; height: 100%; border-radius: 5px; overflow: hidden; }
  .history-view .cars-bar .history-avoided { border: 0; }
  .history-view .cars-share small { flex: none; min-width: 2.6em; text-align: end; font-variant-numeric: tabular-nums; }
  .history-view .cars-row[data-idle] .cars-icon { color: var(--secondary-text-color);
    background: color-mix(in srgb, var(--secondary-text-color) 14%, transparent); }
  .history-view [data-status]:empty { display: none; }
`;

/** Cost and energy per car: the period tabs, figures and bar language of the history. */
class VehicleView extends HistoryView {
  constructor(card, options = {}) {
    super(card, options);
    this.metric = options.metric === "energy" ? "energy" : "cost";
    this.preset = options.vehicles?.length ? options.vehicles : null;
    this.opened = null;  // the car whose charges are listed, one at a time
    this.choice = new Map();  // taps in the card; the configured selection stays the default
    this.rows = [];
  }

  /** A stable key per row; charges without a name have no vehicle. */
  keyOf(row) { return row.vehicle ?? ""; }
  nameOf(row) { return row.vehicle ?? this.t("car_unnamed"); }
  isOn(row) {
    const key = this.keyOf(row);
    return this.choice.has(key) ? this.choice.get(key) : !this.preset || this.preset.includes(key);
  }

  open() {
    this.panel = document.createElement("section");
    this.panel.className = "history-view cars-view";
    this.style = document.createElement("style");
    this.style.textContent = VIEW_STYLES + CAR_STYLES;
    this.card.shadowRoot.appendChild(this.style);
    this.card.shadowRoot.querySelector("ha-card").appendChild(this.panel);
    this.panel.innerHTML = `
      <div class="history-head"><h2></h2>
        <div class="history-periods" role="group" aria-label="${esc(this.t("history"))}">
          ${["week", "month", "year", "total"].map(period => `<button data-period="${period}"></button>`).join("")}
        </div></div>
      <div class="cars-choice" role="group" aria-label="${esc(this.t("cars_choose"))}"></div>
      <div class="history-kpis"></div>
      <figure>
        <div class="history-figure-head"><figcaption></figcaption>
          <div class="history-metrics" role="group" aria-label="${esc(this.t("chart_unit"))}">
            <button data-metric="energy" aria-label="${esc(this.t("unit_energy"))}">kWh</button>
            <button data-metric="cost" aria-label="${esc(this.t(this.savings ? "unit_cost" : "kpi_cost"))}">€</button>
          </div></div>
        <ul class="cars-list" role="list"></ul>
        <div class="history-legend"></div>
        <div class="history-note" data-chart-note></div></figure>
      <p data-status role="status"></p><button data-retry hidden></button>`;
    this.hideParts();
    this.panel.querySelectorAll("[data-period]").forEach(button => {
      button.onclick = () => {
        if (this.period === button.dataset.period) return;
        this.period = button.dataset.period;
        this.resetPage();
        this.load();
      };
    });
    this.panel.querySelectorAll("[data-metric]").forEach(button => {
      button.onclick = () => { this.metric = button.dataset.metric; this.paint(); };
    });
    this.panel.querySelector(".cars-choice").onclick = event => {
      const button = event.target.closest?.("[data-car]");
      if (!button) return;
      const row = this.rows[Number(button.dataset.car)];
      this.choice.set(this.keyOf(row), !this.isOn(row));
      this.paint();
    };
    const list = this.panel.querySelector(".cars-list");
    list.addEventListener("click", event => {
      const head = event.target.closest?.("[data-open-car]");
      if (head) this.toggle(this.rows[Number(head.dataset.openCar)]);
    });
    this.bindSessions(list);
    this.panel.querySelector("[data-retry]").onclick = () => this.load();
    this.update(false);
    this.load();
  }

  /** The rows of a car never name it again. */
  namesCar() { return false; }

  toggle(row) {
    const key = this.keyOf(row);
    this.opened = this.opened === key ? null : key;
    this.resetPage();
    if (this.opened === null) this.paint();
    else this.readSessions(0);
  }

  /** One page of the opened car in the window on screen, never the whole history. */
  readSessions(offset) {
    this.query = {...this.request(), vehicle: this.opened};
    return this.turnPage(offset);
  }

  request() {
    const data = {limit: 1, offset: 0, period: this.period, window: this.window};
    if (this.source.entryId) data.entry_id = this.source.entryId;
    return data;
  }

  // The shared code redraws the list and the status; here both are part of one picture.
  renderList() { this.paint(); }
  status() { this.paint(); }

  update(refresh = true) {
    if (this.closed || !this.panel) return;
    this.source = this.sources();
    this.panel.dataset.dark = this.card._hass?.themes?.darkMode ? "1" : "0";
    const sensors = ["week", "month", "year", "total"].map(period => this.source[period]);
    this.loadError = sensors.some(sensor => sensor?.attributes?.load_error);
    this.unavailable = ["unavailable", "unknown"].includes(this.source[this.period]?.state);
    // Any finished, corrected or deleted charge moves a period sensor.
    const signature = JSON.stringify([this.source.entryId, this.card._hass?.locale?.language,
      sensors.map(sensor => [sensor?.state, sensor?.attributes])]);
    const changed = this.sourceSignature !== undefined && this.sourceSignature !== signature;
    this.sourceSignature = signature;
    this.paint();
    if (refresh && changed && !this.deleting) this.load({offset: this.offset});
  }

  async load({offset = 0} = {}) {
    if (this.closed) return;
    this.update(false);
    const revision = ++this.revision;
    this.resetPage(true);
    this.error = null;
    this.loading = !this.loadError && !this.unavailable;
    if (this.loading && (!this.source.trusted || !this.source[this.period])) {
      this.error = "target_error";
      this.loading = false;
    }
    this.paint();
    if (!this.loading) return;
    const period = this.period;
    try {
      const response = await this.service("get_history", this.request());
      if (this.closed || revision !== this.revision) return;
      if (!Array.isArray(response?.vehicle_totals)) throw new Error("Invalid history response");
      this.rows = [...response.vehicle_totals];
      // A configured car without any charge yet still gets its row, so a new car or a
      // typing error is visible instead of silently missing.
      for (const name of this.preset || []) {
        if (!this.rows.some(row => this.keyOf(row) === name)) {
          this.rows.push({vehicle: name, sessions: 0, energy_kwh: 0, energy_grid_kwh: 0, energy_pv_kwh: 0});
        }
      }
      this.buckets = response.buckets || [];
      this.answered = period;
      const row = this.rows.find(item => this.keyOf(item) === this.opened);
      if (row?.sessions) this.readSessions(offset);
      else this.resetPage();
    } catch {
      if (!this.closed && revision === this.revision) this.error = "error";
    } finally {
      if (!this.closed && revision === this.revision) { this.loading = false; this.paint(); }
    }
  }

  /** An amount without a charge is a real zero; a charge without a price is unknown. */
  amount(row, key) { return numeric(row[key]) ? row[key] : row.sessions ? null : 0; }

  sum(rows, key) {
    const known = rows.map(row => this.amount(row, key)).filter(numeric);
    return known.length || !rows.length ? known.reduce((total, value) => total + value, 0) : null;
  }

  paint() {
    const {panel} = this;
    const set = (selector, html) => this.fill(panel.querySelector(selector), html);
    const press = (selector, on) => panel.querySelectorAll(selector).forEach(button => {
      button.setAttribute("aria-pressed", String(on(button)));
    });
    panel.querySelector("h2").textContent = this.options.title ?? this.t("cars");
    panel.querySelectorAll("[data-period]").forEach(button => {
      button.textContent = this.periodLabel(button.dataset.period);
    });
    press("[data-period]", button => button.dataset.period === this.period);
    press("[data-metric]", button => button.dataset.metric === this.metric);

    // Built only when the cars change, so a tap keeps the keyboard focus on its button.
    const names = JSON.stringify(this.rows.map(row => this.nameOf(row)));
    if (this.names !== names) {
      this.names = names;
      panel.querySelector(".cars-choice").innerHTML = this.rows.map((row, index) =>
        `<button data-car="${index}">${esc(this.nameOf(row))}</button>`).join("");
    }
    panel.querySelector(".cars-choice").hidden = this.options.show_cars === false || this.rows.length < 2;
    press("[data-car]", button => this.isOn(this.rows[Number(button.dataset.car)]));

    // Figures of another period must never stand under the new label.
    const broken = this.loadError || this.unavailable || (this.error && this.error !== "delete_error");
    const ready = this.answered === this.period && !broken;
    const money = this.metric === "cost";
    const shown = this.rows.filter(row => this.isOn(row));
    const value = row => (money ? this.amount(row, "cost") : row.energy_kwh) || 0;
    const savedOf = row => (this.savings ? this.amount(row, "saved") : null);
    const length = row => value(row) + (money ? savedOf(row) || 0 : 0);
    const whole = shown.reduce((total, row) => total + value(row), 0);
    const longest = Math.max(0, ...shown.map(length));
    if (ready) shown.sort((a, b) => value(b) - value(a));

    const figures = [
      ["cost", this.t("kpi_cost"), this.money(this.sum(shown, "cost"))],
      ["energy", this.t("kpi_energy"), this.fmt(this.sum(shown, "energy_kwh"), 1)],
      ...(this.savings ? [["saved", this.t("kpi_saved"), this.money(this.sum(shown, "saved"))]] : []),
      ["sessions", this.t("sessions"), this.fmt(this.sum(shown, "sessions"), 0)],
    ];
    panel.querySelector(".history-kpis").dataset.count = figures.length;
    set(".history-kpis", figures.map(([key, label, text]) => `<div class="history-kpi" data-kpi="${key}"><small>${esc(label)}</small><b>${
      esc(ready ? text : "–")}</b></div>`).join(""));

    set(".cars-list", shown.map(row => {
      const cost = this.amount(row, "cost"), saved = savedOf(row);
      const share = whole ? this.fmt(value(row) / whole * 100, 0) : null;
      const details = !ready ? [] : !row.sessions ? [this.t("no_sessions")] : [
        row.sessions === 1 ? this.t("car_session") : this.t("car_sessions").replace("{count}", this.fmt(row.sessions, 0)),
        ...(money ? [
          numeric(row.price_per_kwh) ? this.t("car_price").replace("{value}", this.fmt(row.price_per_kwh)) : "",
          saved ? this.t("car_saved").replace("{value}", this.money(saved)) : "",
        ] : [
          `${this.t("grid")} ${this.fmt(row.energy_grid_kwh, 1)} kWh`, `${this.t("pv")} ${this.fmt(row.energy_pv_kwh, 1)} kWh`,
        ]),
      ].filter(Boolean).map(text => text.replaceAll(" ", "\u00a0"));  // wrap between facts, not inside one
      const parts = money ? [["history-paid", cost], ["history-avoided", saved]]
        : [["history-grid", row.energy_grid_kwh], ["history-pv", row.energy_pv_kwh]];
      const bar = ready && longest ? `<span class="cars-bar" style="width:${(length(row) / longest * 100).toFixed(2)}%">${
        parts.filter(([, part]) => part > 0).map(([name, part]) => `<span class="${name}" style="flex:${part} 1 0"></span>`).join("")}</span>` : "";
      // One car alone is always 100 %, which says nothing.
      const percent = ready && share !== null && shown.length > 1
        ? `<small title="${esc(this.t(money ? "car_share_cost" : "car_share_energy").replace("{value}", share))}">${esc(share)} %</small>` : "";
      const lists = this.options.show_sessions !== false && (!ready || row.sessions > 0);
      const open = ready && lists && this.opened === this.keyOf(row);
      const index = this.rows.indexOf(row);
      const [tag, attributes] = lists
        ? ["button", ` data-open-car="${index}" data-focus="car-${index}" aria-expanded="${open}"${this.deleting ? " disabled" : ""}`] : ["div", ""];
      const older = open && this.count && row.sessions > this.count
        ? `<p class="history-note">${esc(this.t("archived_rows").replace("{count}", row.sessions - this.count))}</p>` : "";
      return `<li class="cars-row"${ready && !row.sessions ? " data-idle" : ""}><${tag} class="cars-head"${attributes}>
        <span class="cars-icon">${CAR_ICON}</span>
        <span class="cars-name">${esc(this.nameOf(row))}${lists ? CHEVRON : ""}<small>${esc(details.join(" · ")) || "&nbsp;"}</small></span>
        <span class="cars-values"><b>${esc(ready ? this.money(cost) : "–")}</b><span>${esc(ready ? `${this.fmt(row.energy_kwh, 1)} kWh` : "–")}</span></span>
        <span class="cars-share"><span class="cars-track">${bar}</span>${percent}</span></${tag}>${
        open ? `<div class="cars-sessions">${this.sessionsHtml(this.nameOf(row))}${older}</div>` : ""}</li>`;
    }).join(""));

    const range = this.answered === this.period ? this.chartRange(this.buckets) : this.periodLabel();
    panel.querySelector("figcaption").textContent = this.t(
      !money ? "cars_energy" : this.savings ? "cars_cost" : "cars_paid").replace("{range}", range);
    const legend = money ? [["paid", "paid"], ["avoided", "avoided"]] : [["grid", "grid"], ["pv", "pv"]];
    // One solid colour that the heading already names needs no legend.
    set(".history-legend", shown.length && (!money || this.savings) ? legend.map(([key, name]) =>
      `<span><i class="${name}"></i>${esc(this.t(key))}</span>`).join("") : "");
    panel.querySelector("[data-chart-note]").textContent =
      ready && shown.some(row => numeric(row.priced_sessions) && row.priced_sessions < row.sessions) ? this.t("partial") : "";

    const status = panel.querySelector("[data-status]");
    const failed = this.loadError ? "load_error" : this.unavailable ? "unavailable_history" : this.error;
    status.textContent = failed ? this.t(failed) : this.loading ? this.t("loading")
      : !this.rows.length ? this.t("empty") : !shown.length ? this.t("cars_none") : "";
    status.classList.toggle("history-error", Boolean(failed));
    const retry = panel.querySelector("[data-retry]");
    retry.textContent = this.t("retry");
    retry.hidden = !this.error;
  }
}

class VehicleCard extends HistoryCard {
  setConfig(config = {}) {
    const {vehicles} = config;
    if (vehicles !== undefined && (!Array.isArray(vehicles) || vehicles.some(name => typeof name !== "string"))) {
      throw new Error("vehicles: list of names");
    }
    super.setConfig({metric: "cost", ...config});
  }

  _render() {
    if (!this._hass || !this.isConnected || this._history) return;
    this.shadowRoot.innerHTML = `<style>${STYLES}</style><ha-card></ha-card>`;
    this._history = new VehicleView(this, this._config);
    this._history.open();
  }

  getCardSize() {
    const height = this.shadowRoot.querySelector("ha-card")?.getBoundingClientRect().height;
    return height ? Math.ceil(height / 50) : 8;
  }
  static getConfigElement() { return document.createElement("ems-home-vehicle-card-editor"); }
  static getStubConfig() { return {period: "month", metric: "cost"}; }
}

const FIELD_LABELS = {
  de: {title: "Überschrift", period: "Startzeitraum", layout: "Darstellung",
       window: "Zeitfenster", rolling: "Rollierend (letzte 7/30 Tage, 12 Monate)",
       calendar: "Kalender (diese Woche, dieser Monat, dieses Jahr)",
       months: "Monate im Diagramm", metric: "Diagramm zeigt", vehicle: "Fahrzeug (Vorauswahl)", vehicles: "Autos (Vorauswahl)",
       entry_id: "Config Entry (nur bei mehreren Geräten)", energy: "Energie (kWh)", cost: "Kosten (€)",
       show_sessions: "Ladevorgänge auflisten", page_size: "Ladevorgänge je Seite", shown: "Anzeige",
       show_export: "CSV-Export in der Karte zeigen",
       show_periods: "Zeitraum-Tasten zeigen", show_cars: "Autoauswahl zeigen", show_kpis: "Kennzahlen zeigen",
       show_savings: "Ersparnis zeigen", show_metric: "Umschalter kWh/€ zeigen",
       full: "Groß", compact: "Kompakt", all: "Alle Fahrzeuge"},
  en: {title: "Title", period: "Initial period", layout: "Layout",
       window: "Time window", rolling: "Rolling (last 7/30 days, 12 months)",
       calendar: "Calendar (this week, this month, this year)",
       months: "Months in the chart", metric: "Chart shows", vehicle: "Vehicle (preset)", vehicles: "Cars (preset)",
       entry_id: "Config entry (several devices only)", energy: "Energy (kWh)", cost: "Cost (€)",
       show_sessions: "List the charging sessions", page_size: "Sessions per page", shown: "Shown in the card",
       show_export: "Show the CSV export in the card",
       show_periods: "Show the period buttons", show_cars: "Show the choice of cars", show_kpis: "Show the key figures",
       show_savings: "Show the savings", show_metric: "Show the kWh/€ switch",
       full: "Full", compact: "Compact", all: "All vehicles"},
};

const ALL_PARTS = Object.fromEntries(Object.keys(PARTS).map(part => [part, true]));
const HISTORY_CARD_DEFAULTS = {period: "month", window: "rolling", layout: "full", months: 12, metric: "energy",
  ...ALL_PARTS, show_sessions: false, show_export: true, page_size: PAGE_SIZE};

class HistoryCardEditor extends HTMLElement {
  static DEFAULTS = HISTORY_CARD_DEFAULTS;

  constructor() {
    super();
    this.attachShadow({mode: "open"});
    this._config = {};
  }

  set hass(hass) { this._hass = hass; this._render(); }
  setConfig(config = {}) {
    // Effective defaults, or a fresh card's editor shows empty fields while the card
    // uses month / full / 12 / energy / list off / export on.
    this._given = config;
    this._config = {...this.constructor.DEFAULTS, ...config};
    this._render();
  }

  get chartOnly() { return false; }

  _text(key) {
    const lang = (this._hass?.locale?.language || this._hass?.language || "en").slice(0, 2);
    return (FIELD_LABELS[lang] || FIELD_LABELS.en)[key] || key;
  }

  _schema() {
    const periodOptions = PERIODS.map(period => ({value: period, label: this._t(period)}));
    const fields = [
      {name: "title", selector: {text: {}}},
      {name: "period", selector: {select: {mode: "dropdown", options: periodOptions}}},
      {name: "window", selector: {select: {mode: "dropdown", options: WINDOWS.map(value => ({
        value, label: this._text(value)}))}}},
      {name: "metric", selector: {select: {mode: "dropdown", options: [
        {value: "energy", label: this._text("energy")}, {value: "cost", label: this._text("cost")}]}}},
    ];
    if (!this.chartOnly) {
      fields.splice(2, 0, {name: "layout", selector: {select: {mode: "dropdown", options: [
        {value: "full", label: this._text("full")}, {value: "compact", label: this._text("compact")}]}}});
    }
    if (!this.chartOnly) {
      // Suggestions come from the stored history; a new car can still be typed.
      const vehicles = this._vehicles();
      fields.push({name: "vehicle", selector: {select: {
        mode: "dropdown", custom_value: true,
        options: [{value: "", label: this._text("all")},
                  ...vehicles.map(name => ({value: name, label: name}))],
      }}});
    }
    fields.push(
      this._shown(),
      // Picking the entry is safer than typing an opaque id.
      {name: "entry_id", selector: {config_entry: {integration: "ems_home"}}},
    );
    return fields;
  }

  /** The switches in one closed group; only those the layout really has. */
  _switches() {
    if (this.chartOnly) return ["show_kpis", "show_savings", "show_metric", "show_sessions", "show_export"];
    return this._config.layout === "compact" ? ["show_kpis", "show_savings"] : SWITCHES;
  }

  _shown() {
    const names = this._switches();
    return {name: "", type: "expandable", title: this._text("shown"), icon: "mdi:eye-outline", schema: [
      ...names.map(name => ({name, selector: {boolean: {}}})),
      ...(names.includes("show_sessions") ? [{name: "page_size", selector: {number: {min: 1, max: 50, step: 1, mode: "box"}}}] : []),
    ]};
  }

  _help(key) {
    const lang = (this._hass?.locale?.language || this._hass?.language || "en").slice(0, 2);
    const text = {
      de: {vehicle: "Wirkt auf Liste, Kennzahlen und Balken.",
           vehicles: "Leer = alle Autos. In der Karte lässt sich jedes Auto an- und abwählen.",
           show_periods: "Aus: Die Karte bleibt beim Startzeitraum.", show_cars: "Aus: Die Karte bleibt bei der Vorauswahl.",
           page_size: "So viele werden auf einmal geladen, der Rest per Blättern (1–50).",
           show_kpis: "Die Zahlen oben in der Karte.", show_savings: "Kennzahl, Text und schraffierter Balkenteil.",
           show_metric: "Aus: Das Diagramm bleibt bei der Einstellung oben.",
           window: "Standard rollierend: immer ein volles Diagramm. Kalender passt zu den Zeitraum-Sensoren.",
           show_sessions: "Die einzelnen Ladevorgänge als Tabelle.",
           show_export: "Standard an. Das Download-Symbol über dem Diagramm und der Ersatzlink."},
      en: {vehicle: "Affects the list, the figures and the bars.",
           vehicles: "Empty = all cars. Each car can be switched on and off in the card.",
           show_periods: "Off: the card stays on the initial period.", show_cars: "Off: the card stays on the preset cars.",
           page_size: "This many are loaded at a time, the rest by paging (1–50).",
           show_kpis: "The figures at the top of the card.", show_savings: "Figure, text and the hatched part of the bar.",
           show_metric: "Off: the chart stays on the setting above.",
           window: "Rolling by default: always a full chart. Calendar matches the period sensors.",
           show_sessions: "The individual charging sessions as a table.",
           show_export: "On by default. The download symbol above the chart and its fallback link."},
    };
    return ((text[lang] || text.en)[key]) || "";
  }

  _vehicles() {
    const names = new Set();
    for (const state of Object.values(this._hass?.states || {})) {
      const stored = state.attributes?.by_vehicle;
      if (stored && typeof stored === "object") {
        for (const name of Object.keys(stored)) names.add(name);
      }
    }
    return [...names].sort((a, b) => a.localeCompare(b));
  }

  _render() {
    if (!this._hass) return;
    if (!this._form) {
      const style = document.createElement("style");
      style.textContent = ":host { display: block; } ha-form { display: block; }"
        + " p.export-hint { margin: 8px 2px 0; font-size: .78rem; line-height: 1.35;"
        + " color: var(--secondary-text-color); }";
      this._form = document.createElement("ha-form");
      this._form.computeLabel = schema => this._text(schema.name) || schema.name;
      this._form.computeHelper = schema => this._help(schema.name);
      this._form.addEventListener("value-changed", event => this._changed(event));
      this._hint = document.createElement("p");
      this._hint.className = "export-hint";
      this.shadowRoot.append(style, this._form, this._hint);
    }
    this._form.hass = this._hass;
    this._form.schema = this._schema();
    this._form.data = {...this._config};
    this._hint.textContent = this._t("editor_export_hint");
    this._hint.hidden = !this.chartOnly && this._config.layout === "compact";
  }

  _changed(event) {
    const next = {};
    for (const [key, value] of Object.entries(event.detail.value || {})) {
      if (value === undefined || value === null) continue;
      // An emptied field must remove the option instead of storing a blank value.
      if (typeof value === "string" && !value.trim()) continue;
      if (Array.isArray(value) && !value.length) continue;
      // Keep the YAML short: a default is only written if it was there before.
      if (this.constructor.DEFAULTS[key] === value && !(key in (this._given || {}))) continue;
      next[key] = value;
    }
    this._config = {...this.constructor.DEFAULTS, ...next};
    this.dispatchEvent(new CustomEvent("config-changed", {detail: {config: next}, bubbles: true, composed: true}));
  }

  _t(key) {
    const lang = (this._hass?.locale?.language || this._hass?.language || "en").slice(0, 2);
    return (STRINGS[lang] || STRINGS.en)[key] ?? STRINGS.en[key] ?? key;
  }
}

class HistoryChartEditor extends HistoryCardEditor {
  get chartOnly() { return true; }
}

class VehicleCardEditor extends HistoryCardEditor {
  static DEFAULTS = {period: "month", window: "rolling", metric: "cost", ...ALL_PARTS, show_sessions: true, page_size: PAGE_SIZE};

  _switches() { return [...Object.keys(PARTS), "show_sessions"]; }

  _schema() {
    const fields = Object.fromEntries(super._schema().map(field => [field.name, field]));
    return [
      fields.title,
      {name: "vehicles", selector: {select: {mode: "dropdown", multiple: true, custom_value: true,
        options: this._vehicles().map(name => ({value: name, label: name}))}}},
      fields.period, fields.window, fields.metric,
      this._shown(), fields.entry_id,
    ];
  }

  _render() {
    super._render();
    if (this._hint) this._hint.hidden = true;  // this card has no export
  }
}

class HistoryChart extends HistoryCard {
  get chartOnly() { return true; }
  static getConfigElement() { return document.createElement("ems-home-history-chart-editor"); }
  static getStubConfig() { return {period: "month", metric: "energy"}; }
}

for (const [tag, element] of [
  ["ems-home-history-card", HistoryCard], ["ems-home-history-chart", HistoryChart],
  ["ems-home-history-card-editor", HistoryCardEditor], ["ems-home-history-chart-editor", HistoryChartEditor],
  ["ems-home-vehicle-card", VehicleCard], ["ems-home-vehicle-card-editor", VehicleCardEditor],
]) {
  if (!customElements.get(tag)) customElements.define(tag, element);
}

const language = (document.documentElement.lang || navigator.language || "en").slice(0, 2);
const strings = STRINGS[language] || STRINGS.en;
window.customCards = window.customCards || [];
for (const [type, name, description] of [
  ["ems-home-history-card", strings.history, strings.history_description],
  ["ems-home-history-chart", strings.analysis, strings.chart_description],
  ["ems-home-vehicle-card", strings.cars, strings.cars_description],
]) {
  if (!window.customCards.some(card => card.type === type)) window.customCards.push({type, name, description, preview: true});
}
