import "./stromnetz-live-card.js?v=5";

class StromnetzHistoryFallback extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
  }

  setConfig(config) {
    this.config = config;
  }

  set hass(value) {
    this._hass = value;
    if (this.isConnected && !this.started) this.refresh();
  }

  connectedCallback() {
    if (this._hass && !this.started) this.refresh();
    this.timer = window.setInterval(() => this.refresh(), 300000);
  }

  disconnectedCallback() {
    clearInterval(this.timer);
  }

  async refresh() {
    if (!this._hass || !this.config) return;
    this.started = true;
    const stats = this.config.type === "statistics-graph";
    const end = Date.now();
    const start = end - (stats ? 7 * 24 : this.config.hours_to_show) * 3600000;
    const entities = this.config.entities;
    try {
      const query = stats
        ? { type: "recorder/statistics_during_period", start_time: new Date(start).toISOString(),
            statistic_ids: entities, period: "day", types: ["mean"] }
        : { type: "history/history_during_period", start_time: new Date(start).toISOString(),
            entity_ids: entities, no_attributes: true };
      const data = await this._hass.callWS(query);
      if (!this.isConnected) return;
      this.render(data, stats, start, end);
    } catch (error) {
      if (!this.isConnected) return;
      this.shadowRoot.textContent = `Verlauf nicht verfügbar: ${error.message || error}`;
    }
  }

  render(data, stats, start, end) {
    const root = this.shadowRoot;
    root.replaceChildren();
    const style = document.createElement("style");
    style.textContent = `
      :host { display:block; } .card { padding:18px; border-radius:12px;
        color:var(--primary-text-color); background:var(--card-background-color);
        border:1px solid var(--divider-color); }
      h3 { margin:0 0 12px; } svg { display:block; width:100%; height:auto; }
      p { font-size:.8rem; color:var(--secondary-text-color); overflow-wrap:anywhere; }
    `;
    root.append(style);
    const card = document.createElement("div");
    card.className = "card";
    const title = document.createElement("h3");
    title.textContent = stats ? "7 Tage · Tagesmittel" : `Verlauf · ${this.config.hours_to_show} Stunden`;
    card.append(title);
    const colors = ["#218c86", "#d6822e", "#6a72bc", "#b7506a"];
    const series = this.config.entities.map((id) => (data[id] || []).map((p) => ({
      time: stats ? Number(p.start) : Date.parse(p.last_changed),
      value: stats ? p.mean : (p.state === "unknown" || p.state === "unavailable" ? null : Number(p.state)),
    })).map((p) => ({...p, value: p.value === null || !Number.isFinite(p.value) ? null : p.value})));
    const values = series.flat().filter((p) => p.value !== null && Number.isFinite(p.time));
    if (!values.length) {
      const empty = document.createElement("p");
      empty.textContent = "Keine Recorder-Daten verfügbar.";
      card.append(empty);
      root.append(card);
      return;
    }
    const min = Math.min(...values.map((p) => p.value));
    const max = Math.max(...values.map((p) => p.value));
    const span = max - min || 1;
    const ns = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(ns, "svg");
    svg.setAttribute("viewBox", "0 0 600 180");
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", `${title.textContent}. Minimum ${min}, Maximum ${max}.`);
    series.forEach((points, index) => {
      let segment = [];
      const flush = () => {
        if (!segment.length) return;
        const path = document.createElementNS(ns, segment.length === 1 ? "circle" : "polyline");
        if (segment.length === 1) {
          const [x, y] = segment[0].split(",");
          path.setAttribute("cx", x);
          path.setAttribute("cy", y);
          path.setAttribute("r", "3");
        } else {
          path.setAttribute("points", segment.join(" "));
        }
        path.setAttribute("fill", "none");
        path.setAttribute("stroke", colors[index % colors.length]);
        path.setAttribute("stroke-width", "3");
        svg.append(path);
        segment = [];
      };
      let previous = null;
      for (const point of points) {
        if (point.value === null || !Number.isFinite(point.time)) {
          flush();
          previous = null;
          continue;
        }
        if (stats && previous !== null && point.time - previous > 36 * 3600000) flush();
        const x = Math.max(0, Math.min(600, (point.time - start) / (end - start) * 600));
        const y = 160 - (point.value - min) / span * 140;
        segment.push(`${x},${y}`);
        previous = point.time;
      }
      flush();
    });
    card.append(svg);
    const legend = document.createElement("p");
    this.config.entities.forEach((id, i) => {
      const item = document.createElement("span");
      item.style.color = colors[i % colors.length];
      item.textContent = `● ${this._hass.states[id]?.attributes.friendly_name || id}  `;
      legend.append(item);
    });
    const range = document.createElement("p");
    const unit = this._hass.states[this.config.entities[0]]?.attributes.unit_of_measurement || "";
    range.textContent = `Minimum ${min} / Maximum ${max} ${unit} · HA Recorder`;
    card.append(legend, range);
    root.append(card);
  }
}

if (!customElements.get("stromnetz-history-fallback")) {
  customElements.define("stromnetz-history-fallback", StromnetzHistoryFallback);
}

class StromnetzEntitiesFallback extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
  }

  setConfig(config) { this.config = config; }
  set hass(value) {
    this._hass = value;
    this.render();
  }

  render() {
    if (!this.config || !this._hass) return;
    const root = this.shadowRoot;
    root.replaceChildren();
    const style = document.createElement("style");
    style.textContent = `div { padding:18px; border-radius:12px; color:var(--primary-text-color);
      background:var(--card-background-color); border:1px solid var(--divider-color); }
      button { display:flex; justify-content:space-between; gap:12px; width:100%;
      padding:10px 0; border:0; border-bottom:1px solid var(--divider-color);
      color:inherit; background:none; font:inherit; text-align:left; cursor:pointer; }
      span { overflow-wrap:anywhere; }`;
    root.append(style);
    const box = document.createElement("div");
    const title = document.createElement("h3");
    title.textContent = this.config.title;
    box.append(title);
    for (const id of this.config.entities) {
      const state = this._hass.states[id];
      const row = document.createElement("button");
      const name = document.createElement("span");
      const value = document.createElement("span");
      name.textContent = state?.attributes.friendly_name || id;
      value.textContent = state?.state || "Nicht verfügbar";
      row.append(name, value);
      row.addEventListener("click", () => this.dispatchEvent(new CustomEvent("hass-more-info", {
        detail: { entityId: id }, bubbles: true, composed: true,
      })));
      box.append(row);
    }
    root.append(box);
  }
}

if (!customElements.get("stromnetz-entities-fallback")) {
  customElements.define("stromnetz-entities-fallback", StromnetzEntitiesFallback);
}

class StromnetzLivePanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this.selected = 0;
    this.cards = [];
    this.generation = 0;
  }

  set panel(value) {
    this._panel = value;
    if (this.isConnected) this.render();
  }

  set hass(value) {
    this._hass = value;
    for (const card of this.cards) card.hass = value;
  }

  connectedCallback() {
    this.render();
  }

  disconnectedCallback() {
    this.generation++;
    this.cards = [];
  }

  async render() {
    const config = this._panel?.config?.dashboard;
    if (!config || !Array.isArray(config.views)) return;
    const generation = ++this.generation;
    this.cards = [];
    const root = this.shadowRoot;
    root.replaceChildren();
    const style = document.createElement("style");
    style.textContent = `
      :host { display:block; min-height:100%; color:var(--primary-text-color);
        background:var(--primary-background-color); }
      header { padding:20px 20px 0; max-width:1400px; margin:auto; }
      h1 { margin:0 0 16px; font-size:1.55rem; }
      nav { display:flex; gap:6px; overflow-x:auto; padding-bottom:12px; }
      nav button { white-space:nowrap; padding:10px 14px; border:0; border-radius:12px;
        background:transparent; color:var(--primary-text-color); font:inherit; cursor:pointer; }
      nav button[aria-current="page"] { background:var(--primary-color); color:var(--text-primary-color,#fff); }
      nav button:focus-visible { outline:3px solid var(--primary-color); }
      main { max-width:1400px; padding:12px 20px 28px; margin:auto; display:grid;
        grid-template-columns:repeat(auto-fit,minmax(min(100%,360px),1fr));
        align-items:start; gap:16px; }
      main > * { min-width:0; }
      .error { padding:16px; border:1px solid var(--error-color,#c43b3b);
        border-radius:12px; background:var(--card-background-color); }
      @media (max-width:500px) { header { padding:16px 12px 0; }
        main { padding:8px 12px 20px; grid-template-columns:1fr; } }
    `;
    root.append(style);
    const header = document.createElement("header");
    const heading = document.createElement("h1");
    heading.textContent = config.title || "Stromnetz Live";
    header.append(heading);
    const fullscreen = document.createElement("button");
    fullscreen.textContent = document.fullscreenElement ? "Vollbild verlassen" : "Vollbild";
    fullscreen.addEventListener("click", async () => {
      try {
        if (document.fullscreenElement) await document.exitFullscreen();
        else await this.requestFullscreen();
        fullscreen.textContent = document.fullscreenElement ? "Vollbild verlassen" : "Vollbild";
      } catch (error) {
        fullscreen.textContent = `Vollbild nicht verfügbar: ${error.message}`;
      }
    });
    header.append(fullscreen);
    const nav = document.createElement("nav");
    nav.setAttribute("aria-label", "Dashboard-Ansichten");
    config.views.forEach((view, index) => {
      const button = document.createElement("button");
      button.textContent = view.title;
      if (index === this.selected) button.setAttribute("aria-current", "page");
      button.addEventListener("click", () => { this.selected = index; this.render(); });
      nav.append(button);
    });
    header.append(nav);
    root.append(header);
    const main = document.createElement("main");
    root.append(main);
    const view = config.views[this.selected] || config.views[0];
    if (!view) return;
    for (const cardConfig of view.cards || []) {
      try {
        let card;
        if (cardConfig.type === "custom:stromnetz-live-card") {
          card = document.createElement("stromnetz-live-card");
          card.setConfig(cardConfig);
        } else if (typeof window.loadCardHelpers !== "function" &&
                   (cardConfig.type === "history-graph" || cardConfig.type === "statistics-graph")) {
          card = document.createElement("stromnetz-history-fallback");
          card.setConfig(cardConfig);
        } else if (typeof window.loadCardHelpers !== "function" &&
                   cardConfig.type === "entities") {
          card = document.createElement("stromnetz-entities-fallback");
          card.setConfig(cardConfig);
        } else {
          if (typeof window.loadCardHelpers !== "function") {
            throw new Error("Home Assistant stellt die Card-Helper nicht bereit.");
          }
          const helpers = await window.loadCardHelpers();
          card = await helpers.createCardElement(cardConfig);
        }
        if (generation !== this.generation) return;
        if (this._hass) card.hass = this._hass;
        this.cards.push(card);
        main.append(card);
      } catch (error) {
        if (generation !== this.generation) return;
        const message = document.createElement("div");
        message.className = "error";
        message.setAttribute("role", "alert");
        message.textContent = `HA-Standardkarte konnte nicht geladen werden: ${error.message}`;
        main.append(message);
      }
    }
  }
}

if (!customElements.get("stromnetz-live-panel")) {
  customElements.define("stromnetz-live-panel", StromnetzLivePanel);
}
