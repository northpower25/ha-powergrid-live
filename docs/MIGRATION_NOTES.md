# Migrations- und Kompatibilitätshinweise

## Aktuelle Implementierung

- Bestehende Strompreis-Entity-IDs und ihre Werte bleiben unverändert. Es
  werden keine Alias-Entities erzeugt und keine Datenquelle automatisch
  gewechselt.
- Neue Setups wählen Energy-Charts-CBPF als Flussquelle. Bei bestehenden
  Einträgen ohne `flow_source` bleibt die Flussquelle aus; eine vorhandene
  ENTSO-E-Konfiguration bleibt ENTSO-E. Nutzer können die Auswahl in den
  Integrationsoptionen ausdrücklich ändern.
- Die bestehende Entity-ID `sensor.stromnetz_live_grid_stress_index` bleibt
  bestehen, ihre Berechnungssemantik wechselt jedoch auf Grid Stress v2.
  Vorherige Recorder-Werte sind nicht rückwirkend vergleichbar. Die
  Modellversion, Eingangsdiagnosen und der Hinweis auf den nicht-amtlichen
  Analysecharakter werden als Attribute ausgewiesen. Es findet keine
  automatische Recorder-Löschung statt.
- Forecast- und Bright-Sky-Wetter-Entities werden neu angelegt. Lokales
  Bright-Sky-Wetter benötigt explizites Opt-in; dabei werden die konfigurierten
  HA-Koordinaten an Bright Sky gesendet. DWD direkt, globales Energy Weather,
  AGSI+ und SMARD lösen keine Datenabrufe aus.
- Die Option `country` wirkt nur auf neue Forecast- und Energy-Weather-
  Funktionen. Deutschland-Entitäten des bisherigen Integrationsumfangs
  werden nicht umbenannt oder auf ein anderes Gebiet umgestellt.
- Änderungen an den Quelloptionen laden die Integration über den bestehenden
  Options-Listener neu. Der ENTSO-E-Token bleibt erhalten, wenn das Tokenfeld
  leer bleibt; bei Auswahl einer anderen Quelle wird er entfernt.

## Freigabe vor stabiler Veröffentlichung

Vor einem Release sind das Dashboard in realen Home-Assistant-Viewports,
Optionsmigrationen aus einer installierten Vorversion und die
Recorder-/Statistikfolgen des Stressindex-Wechsels zu prüfen. Die Fixture-
Tests belegen Parser- und Berechnungslogik, aber weder Live-API-Verfügbarkeit
noch Lizenzrechte oder Dashboard-Verhalten in einer konkreten HA-Version.
