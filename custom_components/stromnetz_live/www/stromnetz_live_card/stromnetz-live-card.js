/* Local Home Assistant card. No network requests or external dependencies. */
const LABELS = {
  grid_frequency: ["Netzfrequenz", "mdi:sine-wave"],
  grid_frequency_deviation: ["Abweichung", "mdi:delta"],
  load: ["Last Deutschland", "mdi:transmission-tower"],
  generation_total: ["Öffentliche Erzeugung", "mdi:flash"],
  renewables_share_generation: ["Erneuerbare", "mdi:leaf"],
  renewables_share_load: ["EE-Anteil an Last", "mdi:leaf"],
  calculated_renewables_share_load: ["EE-Lastanteil berechnet", "mdi:calculator"],
  renewables_share_load_delta: ["Differenz zum Anbieter", "mdi:delta"],
  carbon_intensity: ["CO₂-Intensität klassifizierte Erzeugung", "mdi:molecule-co2"],
  wind_share_generation: ["Wind", "mdi:weather-windy"],
  solar_share_generation: ["Solar", "mdi:white-balance-sunny"],
  fossil_share_generation: ["Fossil (Untergrenze)", "mdi:factory"],
  day_ahead_price: ["Börsenpreis jetzt", "mdi:currency-eur"],
  day_ahead_price_next_interval: ["Nächstes Preisintervall", "mdi:clock-outline"],
  import_total: ["Gesamtimport", "mdi:transmission-tower-import"],
  export_total: ["Gesamtexport", "mdi:transmission-tower-export"],
  net_import: ["Nettoimport", "mdi:arrow-down-bold"],
  net_export: ["Nettoexport", "mdi:arrow-up-bold"],
  import_dependency: ["Importabhängigkeit", "mdi:transmission-tower-import"],
  import_fr: ["Import aus Frankreich", "mdi:flag"],
  import_nl: ["Import aus den Niederlanden", "mdi:flag"],
  import_be: ["Import aus Belgien", "mdi:flag"],
  export_pl: ["Export nach Polen", "mdi:flag"],
  export_dk: ["Export nach Dänemark", "mdi:flag"],
  export_at: ["Export nach Österreich", "mdi:flag"],
  export_ch: ["Export in die Schweiz", "mdi:flag"],
  price_current_rank: ["Preis-Rang aktuell", "mdi:podium"],
  price_next_cheapest_hour: ["Günstigste Stunde", "mdi:arrow-down-bold-circle-outline"],
  price_next_cheapest_3h_start: ["Günstigste 3 Stunden", "mdi:clock-time-three-outline"],
  price_next_expensive_hour: ["Teuerste Stunde", "mdi:arrow-up-bold-circle-outline"],
  price_today_min: ["Tagesminimum", "mdi:arrow-collapse-down"],
  price_today_max: ["Tagesmaximum", "mdi:arrow-collapse-up"],
  powergrid_signal: ["Stromampel (experimentell)", "mdi:traffic-light"],
  grid_stress_index: ["Experimental Grid Stress Index", "mdi:gauge"],
  renewables_generation: ["Erneuerbare", "mdi:leaf"],
  wind_generation: ["Wind", "mdi:weather-windy"],
  solar_generation: ["Solar", "mdi:white-balance-sunny"],
  fossil_generation: ["Fossil (Untergrenze)", "mdi:factory"],
  geothermal_generation: ["Geothermie", "mdi:earth"],
  geothermal_share_generation: ["Geothermie Anteil", "mdi:earth"],
  nuclear_generation: ["Kernkraft", "mdi:atom"],
  nuclear_share_generation: ["Kernkraft Anteil", "mdi:atom"],
  oil_generation: ["Öl", "mdi:oil"],
  oil_share_generation: ["Öl Anteil", "mdi:oil"],
  coal_gas_generation: ["Kohlegas", "mdi:fire"],
  coal_gas_share_generation: ["Kohlegas Anteil", "mdi:fire"],
  waste_generation: ["Abfall", "mdi:delete"],
  waste_share_generation: ["Abfall Anteil", "mdi:delete"],
  gas_generation: ["Gas", "mdi:fire"],
  gas_share_generation: ["Gas Anteil", "mdi:fire"],
  lignite_generation: ["Braunkohle", "mdi:factory"],
  lignite_share_generation: ["Braunkohle Anteil", "mdi:factory"],
  hard_coal_generation: ["Steinkohle", "mdi:factory"],
  hard_coal_share_generation: ["Steinkohle Anteil", "mdi:factory"],
  biomass_generation: ["Biomasse", "mdi:leaf"],
  biomass_share_generation: ["Biomasse Anteil", "mdi:leaf"],
  hydro_generation: ["Wasser", "mdi:water"],
  hydro_share_generation: ["Wasser Anteil", "mdi:water"],
  pumped_storage_generation: ["Pumpspeicher", "mdi:water"],
  pumped_storage_share_generation: ["Pumpspeicher Anteil", "mdi:water"],
  other_generation: ["Sonstige", "mdi:flash"],
  other_share_generation: ["Sonstige Anteil", "mdi:flash"],
};

const MIX_GROUPS = [
  ["Erneuerbare", [
    ["renewables_generation", "renewables_share_generation"],
    ["wind_generation", "wind_share_generation"],
    ["solar_generation", "solar_share_generation"],
    ["hydro_generation", "hydro_share_generation"],
    ["biomass_generation", "biomass_share_generation"],
    ["geothermal_generation", "geothermal_share_generation"],
  ]],
  ["Fossile Erzeugung (Untergrenze)", [
    ["fossil_generation", "fossil_share_generation"],
    ["gas_generation", "gas_share_generation"],
    ["oil_generation", "oil_share_generation"],
    ["lignite_generation", "lignite_share_generation"],
    ["hard_coal_generation", "hard_coal_share_generation"],
    ["coal_gas_generation", "coal_gas_share_generation"],
  ]],
  ["Weitere Erzeugung", [
    ["nuclear_generation", "nuclear_share_generation"],
    ["pumped_storage_generation", "pumped_storage_share_generation"],
    ["waste_generation", "waste_share_generation"],
    ["other_generation", "other_share_generation"],
  ]],
];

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
      if (this.config && this._hass && ["status", "energy_center"].includes(this.config.mode)) this.render();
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
    if (state.attributes.device_class === "timestamp") return this.timestamp(state);
    if (key === "price_current_rank") {
      const total = state.attributes.rank_total;
      return total ? `${state.state} von ${total}` : state.state;
    }
    const n = Number(state.state);
    const value = Number.isFinite(n)
      ? new Intl.NumberFormat(this._hass.locale?.language || "de", {
          maximumFractionDigits: 3,
        }).format(n)
      : state.state;
    return `${value}${state.attributes.unit_of_measurement ? ` ${state.attributes.unit_of_measurement}` : ""}`;
  }

  timestamp(state) {
    const when = new Date(state.state);
    if (Number.isNaN(when.valueOf())) return state.state;
    const end = state.attributes.window_end ? new Date(state.attributes.window_end) : null;
    const options = { timeZone: this._hass.config?.time_zone, hour: "2-digit", minute: "2-digit" };
    const language = this._hass.locale?.language || "de";
    const day = new Intl.DateTimeFormat(language, { ...options, weekday: "short" }).format(when);
    const range = end && !Number.isNaN(end.valueOf())
      ? `–${new Intl.DateTimeFormat(language, options).format(end)}` : "";
    return `${day}${range}`;
  }

  negativeWindow(parent) {
    const state = this.state("negative_price_window");
    if (!state || ["unknown", "unavailable"].includes(state.state)) {
      parent.append(this.node("p", "", "Negatives Preisfenster: nicht verfügbar (fehlende Preisintervalle)."));
      return;
    }
    const attrs = state.attributes;
    const language = this._hass.locale?.language || "de";
    const fmt = (iso) => new Intl.DateTimeFormat(language, {
      timeZone: this._hass.config?.time_zone, weekday: "short", hour: "2-digit", minute: "2-digit",
    }).format(new Date(iso));
    let text = "Aktuell kein negatives Preisfenster.";
    if (state.state === "on") {
      text = `Negatives Preisfenster aktiv${attrs.window_end ? ` bis ${fmt(attrs.window_end)}` : ""}${attrs.window_open_ended ? " (Ende noch nicht veröffentlicht)" : ""}.`;
    } else if (attrs.window_start) {
      text = `Nächstes negatives Preisfenster: ${fmt(attrs.window_start)}–${fmt(attrs.window_end)}.`;
    }
    parent.append(this.node("p", state.state === "on" ? "negative" : "", text));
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
    parent.append(this.node("h3", "", "Preisplaner · heute"));
    if (!data.planner) {
      parent.append(this.node("p", "", "Nicht verfügbar: vollständige Tagesintervalle erforderlich."));
      return;
    }
    for (const [key, label] of [["cheapest_1h", "Günstigste Stunde"], ["expensive_1h", "Teuerste Stunde"], ["cheapest_3h", "Günstigste 3 Stunden"], ["cheapest_6h", "Günstigste 6 Stunden"]]) {
      const window = data.planner[key];
      parent.append(this.node("div", "detail", `${label}: ${window.start} – ${window.end} · ${window.average} ${data.unit}`));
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
    if ((key.startsWith("day_ahead_price") || key === "price_today_min") && state &&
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
      ["load", "Last"], ["price", "Preis"],
      ...(this.config.entities.flows_status ? [["flows", "ENTSO-E Flüsse"]] : []),
      ["coordinator", "Coordinator"],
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
      .mix-row { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:10px; margin-bottom:10px; }
      .tile { display:grid; grid-template-columns:28px 1fr; gap:4px 8px; align-items:center;
        text-align:left; color:inherit; border:1px solid var(--divider-color);
        border-radius:14px; padding:14px; background:var(--secondary-background-color);
        cursor:pointer; font:inherit; min-width:0; }
      .tile:focus-visible { outline:3px solid var(--primary-color); }
      .icon { color:var(--primary-color); grid-row:span 2; }
      .label { font-size:.82rem; color:var(--secondary-text-color); }
      .value { font-size:1.08rem; font-weight:700; overflow-wrap:anywhere; }
      .negative { color:var(--error-color,#c43b3b); }
      .traffic { display:flex; align-items:center; gap:8px; margin:16px 0 8px; }
      .light { width:20px; height:20px; border-radius:50%; background:var(--divider-color);
        border:2px solid var(--secondary-text-color); }
      .light.active.GREEN { background:#18864b; } .light.active.YELLOW { background:#d89a00; }
      .light.active.RED { background:#c43b3b; }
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
    const titles = { energy_center: "Energiezentrale", overview: "Energieübersicht", mix: "Strommix", frequency: "Netzfrequenz",
      market: "Strommarkt", flows: "Stromflüsse", status: "Systemstatus" };
    card.append(this.node("h2", "", titles[mode] || "Stromnetz Live"));

    if (mode === "flows") {
      card.append(this.node("p", "", "ENTSO-E · physikalische Grenzflüsse (A11), keine Handelspläne. Gesamtwerte umfassen alle konfigurierten Nachbarländer; Länderwerte zeigen die ausgewählten Grenzen."));
      this.statuses(card);
      const keys = ["import_total", "export_total", "net_import", "net_export",
        "import_dependency", "import_fr", "import_nl", "import_be",
        "export_pl", "export_dk", "export_at", "export_ch"];
      const grid = this.node("div", "grid");
      for (const key of keys) grid.append(this.tile(key));
      card.append(grid);
      const state = this.state("import_total");
      if (state?.attributes.source) {
        const interval = state.attributes.interval_seconds;
        card.append(this.node("p", "", `${state.attributes.source} · Messzeit ${state.attributes.data_timestamp || "unbekannt"} · Intervall ${interval ? `${interval} s` : "unbekannt"} · Abruf ${state.attributes.last_update || "unbekannt"}`));
      }
      card.append(this.node("p", "", "Werte ohne vollständige gemeinsame Intervalle oder bei Daten älter als drei Stunden sind nicht verfügbar. Importabhängigkeit = Nettoimport / Last × 100."));
      return;
    }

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
    const keys = mode === "overview" || mode === "energy_center"
      ? ["grid_frequency", "grid_frequency_deviation", "load", "generation_total",
          "renewables_share_generation", "day_ahead_price", "day_ahead_price_next_interval",
          ...(mode === "energy_center" ? ["powergrid_signal", "grid_stress_index"] : [])]
      : mode === "mix"
        ? ["renewables_share_load", "calculated_renewables_share_load", "renewables_share_load_delta", "carbon_intensity"]
        : ["day_ahead_price", "day_ahead_price_next_interval",
           ...(mode === "market" ? ["price_next_cheapest_hour", "price_next_cheapest_3h_start",
             "price_next_expensive_hour", "price_current_rank", "price_today_min", "price_today_max"] : [])];
    if (mode === "mix") {
      card.append(this.node("p", "", "Links Leistung in MW, rechts Anteil an der öffentlichen Erzeugung. Erneuerbare MW werden aus der Anbieterquote berechnet und können gerundet sein. Fossil umfasst nur eindeutig fossile Reihen und ist eine Untergrenze; Kernkraft ist nicht fossil. Pumpspeicher und gemischte Reihen sind separat ausgewiesen. Anteile nicht addieren."));
      for (const [title, rows] of MIX_GROUPS) {
        card.append(this.node("h3", "", title));
        for (const [power, share] of rows) {
          const row = this.node("div", "mix-row");
          row.append(this.tile(power), this.tile(share));
          card.append(row);
        }
      }
      card.append(this.node("h3", "", "Weitere Kennzahlen"));
      card.append(this.node("p", "", "Der EE-Anteil an der Last ist kein Haushaltsstrommix. Die berechnete Quote nutzt die EE-Erzeugungsquote des Anbieters; die Differenz wird in Prozentpunkten angegeben. CO₂ bezieht sich nur auf klassifizierte öffentliche Erzeugung ohne Importe."));
    }
    if (mode === "market") card.append(this.node("p", "", "DE-LU Day-Ahead-Börsenpreise, keine Haushalts-Endpreise. Lücken bedeuten fehlende Daten. Die Analysewerte sind keine Handlungsempfehlungen."));
    if (mode === "market") this.negativeWindow(card);
    const grid = this.node("div", "grid");
    for (const key of keys) grid.append(this.tile(key));
    card.append(grid);
    if (mode === "overview" || mode === "energy_center") this.statuses(card);
    if (mode === "energy_center") {
      const state = this.state("powergrid_signal")?.state;
      const signal = ["GREEN", "YELLOW", "RED"].includes(state) ? state : null;
      const traffic = this.node("div", "traffic");
      traffic.setAttribute("aria-label", `Stromampel: ${signal || "nicht verfügbar"}`);
      for (const color of ["GREEN", "YELLOW", "RED"]) {
        traffic.append(this.node("span", `light ${color}${signal === color ? " active" : ""}`));
      }
      traffic.append(this.node("strong", "", signal || "Nicht verfügbar"));
      card.append(traffic);
      const explanation = signal === "GREEN" ? "EE-Anteil und Preis erfüllen die eingestellten grünen Grenzen."
        : signal === "YELLOW" ? "Mittlerer EE-Anteil oder Preis über der grünen Schwelle."
        : signal === "RED" ? "Niedriger EE-Anteil." : "Nicht genügend vollständige aktuelle Daten.";
      card.append(this.node("p", "", `${explanation} Experimentelle Orientierungswerte; keine Netzsicherheitsbewertung.`));
      const stressStatus = this.state("grid_stress_index")?.attributes.status;
      const stressLabel = {normal: "Normal", observation: "Beobachtung", stressed: "Belastet", critical: "Kritisch"}[stressStatus] || "nicht verfügbar";
      card.append(this.node("p", "", `Indexstatus: ${stressLabel}. Aktualisierung automatisch; Datenalter und Abrufzeiten unter Systemstatus.`));
      for (const key of ["grid_frequency", "generation_total", "load", "day_ahead_price"]) {
        const state = this.state(key);
        const time = Date.parse(state?.attributes.data_timestamp || "");
        const age = Number.isFinite(time) && time <= Date.now() ? `${Math.floor((Date.now() - time) / 60000)} min` : "unbekannt";
        const retrieved = state?.attributes.retrieved_at || "unbekannt";
        card.append(this.node("div", "detail", `${LABELS[key][0]}: Datenalter ${age} · Abruf ${retrieved}`));
      }
    }
    if (mode === "market") this.priceCharts(card);
  }
}

if (!customElements.get("stromnetz-live-card")) {
  customElements.define("stromnetz-live-card", StromnetzLiveCard);
}
