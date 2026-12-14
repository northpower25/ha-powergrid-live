# ha-powergrid-live

Eigenständige Home-Assistant-Integration für netz- und energiewirtschaftliche Informationen aus freigegebenen Primärdatenquellen. [Stromnetz Live](https://stromnetz-live.de/) ist ausschließlich fachliche Referenz; das Projekt ist unabhängig vom Betreiber der Website.

## Projektphase

**Entwicklungsstand:** Die Integration fragt Energy-Charts ab und stellt Sensoren für Frequenz, Erzeugung, Last und Day-Ahead-Preise, Preisanalyse-Sensoren (ohne Empfehlungen) sowie Diagnose bereit. Die Lastreihe wurde für das MVP mit dokumentierten Einschränkungen akzeptiert. Ein eigenes Sidebar-Panel wird bei erfolgreicher Einrichtung registriert; ein HACS-Release ist noch nicht veröffentlicht.

## Analyse-Sensoren (Preisanalyse)

Aus der Energy-Charts-Day-Ahead-Zeitreihe (DE-LU) berechnet das Modul `analysis.py` reine **Analysewerte**. Es gibt keine Handlungsempfehlungen; die Recommendation Engine bleibt deaktiviert. Alle Zeiten erscheinen in der Home-Assistant-Lokalzeit.

| Entität | Bedeutung |
|---|---|
| `sensor.stromnetz_live_price_current_rank` | Rang des aktuellen Preisintervalls im lokalen Kalendertag (1 = günstigstes Intervall; gleiche Preise teilen den besseren Rang). Attribut `rank_total` = Zahl der Intervalle. |
| `sensor.stromnetz_live_price_today_min` / `_today_max` | Niedrigster bzw. höchster Preis des lokalen Kalendertags in EUR/MWh (auch negativ). |
| `sensor.stromnetz_live_price_next_cheapest_hour` | Beginn der günstigsten vollständigen Stunde ab jetzt (Mittelwert der Intervalle; bei Gleichstand die früheste). |
| `sensor.stromnetz_live_price_next_cheapest_3h_start` | Beginn des günstigsten Blocks aus drei lückenlos aufeinanderfolgenden Stunden ab jetzt. |
| `sensor.stromnetz_live_price_next_expensive_hour` | Beginn der teuersten vollständigen Stunde ab jetzt. |
| `binary_sensor.stromnetz_live_negative_price_window` | `on`, solange der Preis des aktuellen Intervalls kleiner als 0 ist (0 gilt nicht als negativ). |

Die Zeitsensoren haben die Device Class `timestamp`; Attribute `window_start`, `window_end` und `average_price` beschreiben das Fenster. Der Binary Sensor liefert `window_start`/`window_end` des laufenden bzw. nächsten negativen Fensters sowie `window_open_ended`, falls das Ende noch nicht veröffentlicht ist.

**Diagnoseattribute** jeder Analyse-Entität: `source` (Quelle), `calculation_time` (Berechnungszeitpunkt), `valid_until` (Zeitpunkt, ab dem der Wert nicht mehr gilt) und `price_zone` (Gebotszone, `DE-LU`).

**Fehlende Daten:** Es wird nie interpoliert. Tageswerte (Rang, Minimum, Maximum) benötigen alle Intervalle des lokalen Tages, sonst sind sie `unavailable`. Stunden mit fehlendem Intervall werden übersprungen, 3-Stunden-Blöcke dürfen keine Lücke enthalten. Ohne Preisintervall für den aktuellen Zeitpunkt sind Rang und negatives Fenster nicht verfügbar. Intervalle sind 15 oder 60 Minuten lang; Sommer-/Winterzeitumstellung (23/25 Stunden) wird berücksichtigt.

### Beispiel-Dashboard

Die Marktansicht im Sidebar-Panel „Stromnetz Live“ zeigt die Kacheln *Günstigste Stunde*, *Günstigste 3 Stunden*, *Teuerste Stunde*, *Preis-Rang aktuell*, Tagesminimum/-maximum und einen Hinweis auf ein negatives Preisfenster. Eigenes Lovelace-Beispiel:

```yaml
type: entities
title: Strompreis-Analyse
entities:
  - entity: sensor.stromnetz_live_price_current_rank
  - entity: sensor.stromnetz_live_price_today_min
  - entity: sensor.stromnetz_live_price_today_max
  - entity: sensor.stromnetz_live_price_next_cheapest_hour
  - entity: sensor.stromnetz_live_price_next_cheapest_3h_start
  - entity: sensor.stromnetz_live_price_next_expensive_hour
  - entity: binary_sensor.stromnetz_live_negative_price_window
```

### Grenzen der Aussagekraft

- Es handelt sich um Börsen-Day-Ahead-Preise, keine Endkundenpreise (Netzentgelte, Steuern, Umlagen und dynamische Tarife fehlen) und keine Prognose von Intraday-Preisen.
- „Günstig“ bezieht sich nur auf die veröffentlichte Preiskurve; Netzlage, CO₂-Intensität und eigene Randbedingungen fließen nicht ein.
- Der Betrachtungshorizont endet mit den veröffentlichten Daten (die Preise für den Folgetag erscheinen erst nachmittags). Das „nächste“ Optimum kann sich nach neuen Veröffentlichungen ändern.
- Die Werte werden mit dem Abruf-Intervall (5 Minuten) aktualisiert und können bis dahin um ein Intervall nachlaufen; `valid_until` gibt das Ende der Gültigkeit an.
- „Tag“ ist der Kalendertag der HA-Zeitzone. Weicht sie von Europe/Berlin stark ab, fehlen ggf. Intervalle und die Tageswerte sind nicht verfügbar.

## Geplanter Funktionsumfang

- Netzfrequenz, Strommix, Erzeugung, Verbrauch, Grenzflüsse und verfügbare Marktdaten.
- Einordnung von Netzsituation, Emissionen, Preisentwicklung und Prognosen mit nachvollziehbarer Herkunft und Aktualität.
- Erklärbare, unverbindliche Empfehlungen sowie ein responsives Dashboard für Mobilgeräte, Tablets und Desktop.
- Einrichtung und Optionen über Home Assistant, Diagnose und datensparsame Fehlerbehandlung.

Der tatsächliche Umfang hängt von Datenverfügbarkeit, Nutzungsrechten, räumlicher Abdeckung und technischen Grenzen ab. Werte verschiedener Quellen sind nicht automatisch gleich aktuell oder methodisch vergleichbar.

## Nicht-Ziele

- Keine Steuerung kritischer Infrastruktur, keine Netzschutz- oder Sicherheitsfunktion und keine verbindliche Netzstabilitätsbewertung.
- Keine Anlageberatung, Tarifgarantie oder automatische Schaltung von Geräten durch das Projekt.
- Keine ungeprüfte Übernahme geschützter Inhalte, Logos oder eines nicht freigegebenen Website-APIs.
- Keine Zusage sekundengenauer Werte oder vollständiger Nachbildung nicht öffentlich verfügbarer Daten.

## Dokumentation

- [Datenquellen und Recherche](SOURCES.md) · [Architektur](ARCHITECTURE.md) · [Entitätenkonzept](ENTITY_MODEL.md)
- [Dashboardkonzept](DASHBOARD_CONCEPT.md) · [Roadmap](ROADMAP.md)
- [MVP-Definition](MVP.md) · [Energy-Charts-Implementierungsplan](docs/IMPLEMENTATION_PLAN.md)
- [Energy-Charts-Adapter und Antwortmodelle](docs/ENERGY_CHARTS.md)
- [Coordinator-Fehlertoleranz](docs/FAULT_TOLERANCE.md)
- [Projektentscheidungen](docs/DECISIONS.md)
- [Release Notes v0.1.0-rc1](RELEASE_NOTES.md) · [Testanleitung](TESTING.md) · [Changelog](CHANGELOG.md)
- [Dashboard-Implementierung](docs/DASHBOARD_IMPLEMENTATION.md) · [Langzeitstatistiken](docs/LONG_TERM_STATISTICS.md) · [Dashboard-Mockups](docs/DASHBOARD_SCREENSHOTS.md)
- [Experimentelle Indikatoren](docs/EXPERIMENTAL_INDICATORS.md) · [Historie und Statistik](docs/HISTORY_AND_STATISTICS.md)
- [Entwicklung](DEVELOPMENT.md) · [Mitwirken](CONTRIBUTING.md)

Der Projektcode steht unter der [MIT-Lizenz](LICENSE). Für Daten, Marken und Inhalte Dritter gelten deren eigene Bedingungen.
