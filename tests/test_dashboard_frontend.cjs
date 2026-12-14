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
