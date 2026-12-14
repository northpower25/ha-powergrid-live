/* Local Home Assistant card. No network requests or external dependencies. */
const LABELS = {
  grid_frequency: ["Netzfrequenz", "mdi:sine-wave"],
  grid_frequency_deviation: ["Abweichung", "mdi:delta"],
  load: ["Last Deutschland", "mdi:transmission-tower"],
  generation_total: ["Öffentliche Erzeugung", "mdi:flash"],
  renewables_share_generation: ["Erneuerbare", "mdi:leaf"],
  wind_share_generation: ["Wind", "mdi:weather-windy"],
  solar_share_generation: ["Solar", "mdi:white-balance-sunny"],
  fossil_share_generation: ["Fossil (Untergrenze)", "mdi:factory"],
  day_ahead_price: ["Börsenpreis jetzt", "mdi:currency-eur"],
  day_ahead_price_next_interval: ["Nächstes Preisintervall", "mdi:clock-outline"],
};

class StromnetzLiveCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this.signature = "";
  }

  setConfig(config) {
    if (!config || !config.entities || !config.mode) {
      throw new Error("Stromnetz Live: mode und entities sind erforderlich");
    }
    this.config = config;
    this.signature = "";
    this.priceKey = undefined;
    if (this._hass) this.hass = this._hass;
  }

  set hass(hass) {
    this._hass = hass;
    if (!this.config) return;
    const signature = JSON.stringify(
      Object.values(this.config.entities).map((id) => hass.states[id])
    );
    if (signature !== this.signature) {
      this.signature = signature;
      this.render();
    }
    if (this.config.mode === "market" && this.config.entry_id) {
      const state = this.state("day_ahead_price");
      const key = `${state?.attributes.retrieved_at || ""}:${state?.state || ""}:${this.state("price_status")?.state || ""}`;
      if (key !== this.priceKey) {
        this.priceKey = key;
        this.loadPrices();
      }
    }
  }

  connectedCallback() {
    this.timer = window.setInterval(() => {
      if (this.config && this._hass && this.config.mode === "status") this.render();
    }, 60000);
  }

  disconnectedCallback() {
    window.clearInterval(this.timer);
  }

  getCardSize() {
    return this.config?.mode === "overview" ? 6 : 4;
  }

  state(key) {
    return this._hass.states[this.config.entities[key]];
  }

  node(tag, className, text) {
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (text !== undefined) el.textContent = text;
    return el;
  }

  value(key) {
    const state = this.state(key);
    if (!state || ["unknown", "unavailable"].includes(state.state)) return "Nicht verfügbar";
    const n = Number(state.state);
    const value = Number.isFinite(n)
      ? new Intl.NumberFormat(this._hass.locale?.language || "de", {
          maximumFractionDigits: 3,
        }).format(n)
      : state.state;
    return `${value}${state.attributes.unit_of_measurement ? ` ${state.attributes.unit_of_measurement}` : ""}`;
  }

  info(key) {
    const id = this.config.entities[key];
    if (!id) return;
    this.dispatchEvent(new CustomEvent("hass-more-info", {
      detail: { entityId: id }, bubbles: true, composed: true,
    }));
  }

  async loadPrices() {
    const request = (this.priceRequest || 0) + 1;
    this.priceRequest = request;
    try {
      const data = await this._hass.callWS({
        type: "stromnetz_live/prices", entry_id: this.config.entry_id,
      });
      if (this.priceRequest !== request) return;
      this.prices = data;
      this.priceError = null;
    } catch (error) {
      if (this.priceRequest !== request) return;
      this.prices = null;
      this.priceError = error?.message || "Preisreihe konnte nicht geladen werden";
    }
    if (this.isConnected) this.render();
  }

  priceCharts(parent) {
    if (this.priceError) {
      parent.append(this.node("p", "", `Preisreihe nicht verfügbar: ${this.priceError}`));
      return;
    }
    if (!this.prices) {
      parent.append(this.node("p", "", "Preisreihe wird geladen …"));
      return;
    }
    const data = this.prices;
    const formatter = new Intl.DateTimeFormat("en-CA", {
      timeZone: data.timezone, year: "numeric", month: "2-digit", day: "2-digit",
    });
    const day = (date) => {
      const parts = Object.fromEntries(formatter.formatToParts(date).map((p) => [p.type, p.value]));
      return `${parts.year}-${parts.month}-${parts.day}`;
    };
    const today = day(new Date());
    const tomorrowDate = new Date(`${today}T00:00:00Z`);
    tomorrowDate.setUTCDate(tomorrowDate.getUTCDate() + 1);
    const tomorrow = tomorrowDate.toISOString().slice(0, 10);
    const valid = data.points.filter((p) =>
      Number.isFinite(p.value) && Number.isFinite(Date.parse(p.timestamp)));
    parent.append(this.node("p", "", `${data.source} · Abruf ${data.retrieved_at}${data.available ? "" : " · letzter Abruf fehlgeschlagen"}`));
    for (const [label, target] of [["Heute", today], ["Morgen", tomorrow]]) {
      const points = valid.filter((p) => day(new Date(p.timestamp)) === target);
      parent.append(this.node("h3", "", `${label} (${data.timezone})`));
      if (!points.length) {
        parent.append(this.node("p", "", "Keine veröffentlichten Werte vorhanden."));
        continue;
      }
      const ns = "http://www.w3.org/2000/svg";
      const svg = document.createElementNS(ns, "svg");
      svg.setAttribute("viewBox", "0 0 640 160");
      svg.setAttribute("role", "img");
      svg.setAttribute("aria-label", `${label}: ${points.length} Preisintervalle in ${data.unit}. Negative Preise sind rot markiert.`);
      const values = points.map((p) => p.value);
      const min = Math.min(0, ...values);
      const max = Math.max(0, ...values);
      const span = max - min || 1;
      const zero = 140 - (0 - min) / span * 120;
      const first = Date.parse(points[0].timestamp);
      const last = Date.parse(points[points.length - 1].timestamp);
      const timespan = last - first || 1;
      const axis = document.createElementNS(ns, "line");
      for (const [name, value] of Object.entries({ x1: 0, x2: 640, y1: zero, y2: zero })) {
        axis.setAttribute(name, value);
      }
      axis.setAttribute("stroke", "currentColor");
      svg.append(axis);
      for (const point of points) {
        const x = (Date.parse(point.timestamp) - first) / timespan * 630;
        const y = 140 - (point.value - min) / span * 120;
        const bar = document.createElementNS(ns, "line");
        for (const [name, value] of Object.entries({ x1: x, x2: x, y1: zero, y2: y })) {
          bar.setAttribute(name, value);
        }
        bar.setAttribute("stroke", point.value < 0 ? "#c84f63" : "#378f87");
        bar.setAttribute("stroke-width", "3");
        const title = document.createElementNS(ns, "title");
        title.textContent = `${point.timestamp}: ${point.value} ${data.unit}`;
        bar.append(title);
        svg.append(bar);
      }
      parent.append(svg);
      const fmt = new Intl.DateTimeFormat(this._hass.locale?.language || "de", {
        timeZone: data.timezone, hour: "2-digit", minute: "2-digit",
      });
      parent.append(this.node("p", "", `${fmt.format(new Date(first))}–${fmt.format(new Date(last))} · min ${Math.min(...values)} / max ${Math.max(...values)} ${data.unit} · Rot: negative Preise`));
    }
  }

  tile(key) {
    const [label, icon] = LABELS[key];
    const button = this.node("button", "tile");
    button.type = "button";
    button.setAttribute("aria-label", `${label}: ${this.value(key)}`);
    const symbol = this.node("ha-icon", "icon");
    symbol.setAttribute("icon", icon);
    const value = this.node("span", "value", this.value(key));
    const state = this.state(key);
    if (key.startsWith("day_ahead_price") && state &&
        state.state !== "unavailable" && Number(state.state) < 0) {
      value.classList.add("negative");
    }
    button.append(symbol, this.node("span", "label", label), value);
    button.addEventListener("click", () => this.info(key));
    return button;
  }

  statuses(parent) {
    const panel = this.node("div", "statuses");
    for (const [source, label] of [
      ["frequency", "Frequenz"], ["generation", "Erzeugung"],
      ["load", "Last"], ["price", "Preis"], ["coordinator", "Coordinator"],
    ]) {
      const state = this.state(`${source}_status`)?.state;
      const text = state === "ok" ? "OK" : state === "error" ? "Fehler" : "Unbekannt";
      const badge = this.node("span", `badge ${state === "ok" ? "ok" : "problem"}`, `${label}: ${text}`);
      panel.append(badge);
    }
    parent.append(panel);
  }

  render() {
    const root = this.shadowRoot;
    root.replaceChildren();
    const style = this.node("style");
    style.textContent = `
      :host { display:block; color:var(--primary-text-color); }
      ha-card { padding:20px; box-sizing:border-box; background:var(--card-background-color); }
      h2 { margin:0 0 6px; font-size:1.25rem; }
      p { color:var(--secondary-text-color); line-height:1.4; margin:4px 0 16px; }
      .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,165px),1fr)); gap:10px; }
      .tile { display:grid; grid-template-columns:28px 1fr; gap:4px 8px; align-items:center;
        text-align:left; color:inherit; border:1px solid var(--divider-color);
        border-radius:14px; padding:14px; background:var(--secondary-background-color);
        cursor:pointer; font:inherit; min-width:0; }
      .tile:focus-visible { outline:3px solid var(--primary-color); }
      .icon { color:var(--primary-color); grid-row:span 2; }
      .label { font-size:.82rem; color:var(--secondary-text-color); }
      .value { font-size:1.08rem; font-weight:700; overflow-wrap:anywhere; }
      .negative { color:var(--error-color,#c43b3b); }
      .statuses { display:flex; flex-wrap:wrap; gap:8px; margin-top:16px; }
      .badge { border-radius:999px; padding:5px 10px; font-size:.78rem;
        border:1px solid var(--divider-color); }
      .ok { color:var(--success-color,#16804c); }
      .problem { color:var(--warning-color,#a96100); }
      .instrument { text-align:center; padding:20px 8px; }
      .frequency { font-size:clamp(2rem,8vw,4rem); font-weight:750; }
      .bar { height:10px; border-radius:8px; margin:14px auto; max-width:440px;
        background:linear-gradient(90deg,#ae4456 0%,#d89a3c 25%,#399d78 40%,#399d78 60%,#d89a3c 75%,#ae4456 100%); }
      .zone { font-weight:700; } .detail { margin:7px 0; color:var(--secondary-text-color); }
      svg { display:block; width:100%; height:auto; overflow:visible; }
      h3 { margin:20px 0 8px; }
      @media (max-width:400px) { ha-card { padding:14px; } .grid { grid-template-columns:1fr; } }
    `;
    root.append(style);
    const card = this.node("ha-card");
    root.append(card);
    const mode = this.config.mode;
    const titles = { overview: "Energieübersicht", mix: "Strommix", frequency: "Netzfrequenz",
      market: "Strommarkt", status: "Systemstatus" };
    card.append(this.node("h2", "", titles[mode] || "Stromnetz Live"));

    if (mode === "frequency") {
      const instrument = this.node("div", "instrument");
      instrument.append(this.node("div", "frequency", this.value("grid_frequency")));
      instrument.append(this.node("div", "", `Sollwert 50 Hz · Abweichung ${this.value("grid_frequency_deviation")}`));
      instrument.append(this.node("div", "bar"));
      const state = this.state("grid_frequency");
      const n = state && !["unknown", "unavailable"].includes(state.state) ? Number(state.state) : NaN;
      const deviation = Math.abs(n - 50);
      const zone = !Number.isFinite(n) ? "Keine Einordnung möglich" :
        deviation < 0.05 ? "Normal" : deviation < 0.2 ? "Beobachtung" : "Kritisch";
      instrument.append(this.node("div", "zone", zone));
      instrument.append(this.node("p", "", "Orientierungszonen, keine Netzsicherheitsbewertung. Messort: Freiburg."));
      card.append(instrument);
      return;
    }
    if (mode === "status") {
      card.append(this.node("p", "", "Letzter Abruf und Messzeit können voneinander abweichen."));
      this.statuses(card);
      for (const key of ["grid_frequency", "generation_total", "load", "day_ahead_price"]) {
        const state = this.state(key);
        const timestamp = state?.attributes.data_timestamp;
        const when = timestamp ? new Date(timestamp) : null;
        const delta = when && !Number.isNaN(when.valueOf()) ? Date.now() - when.valueOf() : null;
        const age = delta === null ? "unbekannt" : delta < 0
          ? "Zeitstempel liegt in der Zukunft" : `${Math.floor(delta / 60000)} min`;
        card.append(this.node("div", "detail", `${LABELS[key][0]}: Datenalter ${age}`));
      }
      return;
    }
    const keys = mode === "overview"
      ? ["grid_frequency", "grid_frequency_deviation", "load", "generation_total",
          "renewables_share_generation", "day_ahead_price", "day_ahead_price_next_interval"]
      : mode === "mix"
        ? ["renewables_share_generation", "wind_share_generation", "solar_share_generation", "fossil_share_generation"]
        : ["day_ahead_price", "day_ahead_price_next_interval"];
    if (mode === "mix") card.append(this.node("p", "", "Wind und Solar sind Teil der Erneuerbaren; Anteile nicht addieren. Fossil zeigt nur eindeutig fossile Reihen und ist eine Untergrenze."));
    if (mode === "market") card.append(this.node("p", "", "DE-LU Day-Ahead-Börsenpreise, keine Haushalts-Endpreise. Lücken bedeuten fehlende Daten."));
    const grid = this.node("div", "grid");
    for (const key of keys) grid.append(this.tile(key));
    card.append(grid);
    if (mode === "overview") this.statuses(card);
    if (mode === "market") this.priceCharts(card);
  }
}

if (!customElements.get("stromnetz-live-card")) {
  customElements.define("stromnetz-live-card", StromnetzLiveCard);
}
