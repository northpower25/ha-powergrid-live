const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

function makeCard() {
  const registry = new Map();
  const context = {
    HTMLElement: class {
      attachShadow() {}
    },
    customElements: {
      get: (name) => registry.get(name),
      define: (name, value) => registry.set(name, value),
    },
    Intl,
  };
  const file = path.join(
    __dirname,
    "../custom_components/stromnetz_live/www/stromnetz_live_card/stromnetz-live-card.js"
  );
  vm.runInNewContext(fs.readFileSync(file, "utf8"), context, { filename: file });
  return new (registry.get("stromnetz-live-card"))();
}

test("unavailable values are not presented as zero", () => {
  const card = makeCard();
  card.config = { entities: { load: "sensor.load" } };
  card._hass = { states: { "sensor.load": { state: "unavailable", attributes: {} } } };
  assert.equal(card.value("load"), "Nicht verfügbar");
  card._hass.states["sensor.load"] = {
    state: "-3.4",
    attributes: { unit_of_measurement: "EUR/MWh" },
  };
  assert.match(card.value("load"), /-3,4 EUR\/MWh/);
});

test("fossil tile identifies its value as a lower bound", () => {
  const card = makeCard();
  const texts = [];
  card.config = { entities: { fossil_share_generation: "sensor.fossil" } };
  card._hass = { states: { "sensor.fossil": { state: "33.33", attributes: {} } } };
  card.node = (_tag, _className, text) => {
    if (text) texts.push(text);
    return { type: "", setAttribute() {}, append() {}, addEventListener() {} };
  };
  card.tile("fossil_share_generation");
  assert.ok(texts.includes("Fossil (Untergrenze)"));
});

test("mix rows keep power and share paired in their correct groups", () => {
  const card = makeCard();
  const root = { children: [], replaceChildren() { this.children = []; }, append(...nodes) { this.children.push(...nodes); } };
  card.shadowRoot = root;
  card.config = { mode: "mix", entities: {} };
  card._hass = { states: {} };
  card.node = (tag, className, text) => ({
    tag, className, text, children: [],
    append(...nodes) { this.children.push(...nodes); },
  });
  card.tile = (key) => ({ key });
  card.render();
  const nodes = root.children[1].children;
  const titles = nodes.filter((node) => node.tag === "h3").map((node) => node.text);
  assert.deepEqual(titles, ["Erneuerbare", "Fossile Erzeugung (Untergrenze)", "Weitere Erzeugung", "Weitere Kennzahlen"]);
  const rows = nodes.filter((node) => node.className === "mix-row").map((node) => node.children.map((child) => child.key));
  assert.deepEqual(rows.slice(0, 3), [
    ["renewables_generation", "renewables_share_generation"],
    ["wind_generation", "wind_share_generation"],
    ["solar_generation", "solar_share_generation"],
  ]);
  assert.deepEqual(rows[6], ["fossil_generation", "fossil_share_generation"]);
  assert.deepEqual(rows[12], ["nuclear_generation", "nuclear_share_generation"]);
  assert.ok(rows.every(([power, share]) => power.endsWith("_generation") && share.endsWith("_share_generation")));
});

test("market data reloads when the source status changes", () => {
  const card = makeCard();
  card.config = {
    mode: "market",
    entry_id: "entry",
    entities: { day_ahead_price: "sensor.price", price_status: "sensor.status" },
  };
  card.render = () => {};
  let requests = 0;
  card.loadPrices = () => { requests++; };
  const hass = {
    states: {
      "sensor.price": { state: "2", attributes: { retrieved_at: "one" } },
      "sensor.status": { state: "ok", attributes: {} },
    },
  };
  card.hass = hass;
  card.hass = hass;
  assert.equal(requests, 1);
  hass.states["sensor.status"] = { state: "error", attributes: {} };
  card.hass = hass;
  assert.equal(requests, 2);
});

test("analysis values render rank, local time and negative window notice", () => {
  const card = makeCard();
  card.config = {
    entities: {
      price_current_rank: "sensor.rank",
      price_next_cheapest_hour: "sensor.cheap",
      negative_price_window: "binary_sensor.neg",
    },
  };
  card._hass = {
    config: { time_zone: "Europe/Berlin" },
    locale: { language: "de" },
    states: {
      "sensor.rank": { state: "3", attributes: { rank_total: 96 } },
      "sensor.cheap": {
        state: "2026-06-01T01:00:00+00:00",
        attributes: {
          device_class: "timestamp",
          window_end: "2026-06-01T02:00:00+00:00",
        },
      },
      "binary_sensor.neg": {
        state: "on",
        attributes: { window_end: "2026-06-01T12:00:00+02:00", window_open_ended: false },
      },
    },
  };
  assert.equal(card.value("price_current_rank"), "3 von 96");
  assert.match(card.value("price_next_cheapest_hour"), /03:00.03:00|03:00–04:00/);
  const texts = [];
  card.node = (_tag, _className, text) => {
    if (text) texts.push(text);
    return { append() {} };
  };
  card.negativeWindow({ append() {} });
  assert.match(texts[0], /Negatives Preisfenster aktiv bis .*12:00/);
  card._hass.states["binary_sensor.neg"] = { state: "unavailable", attributes: {} };
  texts.length = 0;
  card.negativeWindow({ append() {} });
  assert.match(texts[0], /nicht verfügbar/);
});
