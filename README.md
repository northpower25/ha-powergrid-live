# ha-powergrid-live

Eigenständige Home-Assistant-Integration für netz- und energiewirtschaftliche Informationen aus freigegebenen Primärdatenquellen. [Stromnetz Live](https://stromnetz-live.de/) ist ausschließlich fachliche Referenz; das Projekt ist unabhängig vom Betreiber der Website.

## Projektphase

**Entwicklungsstand:** Die Integration fragt Energy-Charts ab und stellt Sensoren für Frequenz, Erzeugung, Last und Day-Ahead-Preise, Preisanalyse-Sensoren (ohne Empfehlungen) sowie Diagnose bereit. Die Lastreihe wurde für das MVP mit dokumentierten Einschränkungen akzeptiert. Ein eigenes Sidebar-Panel wird bei erfolgreicher Einrichtung registriert; ein HACS-Release ist noch nicht veröffentlicht.

ENTSO-E-Stromflüsse können optional bei der Einrichtung oder später unter
**Einstellungen → Geräte & Dienste → Stromnetz Live → Konfigurieren**
mit einem persönlichen API-Token aktiviert werden. Tokenwechsel und
Deaktivierung sind dort ebenfalls möglich. Die A11-Live- und Rechteprüfung
steht noch aus; Details und Speicherhinweise siehe
[ENTSO-E-Stromflüsse](docs/ENTSOE_PHYSICAL_FLOWS.md).

**Neu in Arbeit:** Energy-Charts-Forecasts, physikalische Energy-Charts-
Grenzflüsse und Grid Stress v2 sind technisch angeschlossen, aber nicht live
verifiziert. Forecast-Abfragen können den ersten Abruf wegen des
API-Ratelimits deutlich verlängern. Stromflüsse benötigen eine vollständige
Grenzland-Abdeckung; ohne vollständige, zeitlich passende Daten bleiben
Fluss-Summen, Importabhängigkeit und Grid Stress unbekannt. Das bestehende
Stress-Entity behält seine ID; seine Berechnungssemantik ist jetzt v2.

Lokales Wetter kann ausdrücklich aktiviert werden. Bei Wahl von Bright Sky
werden die Home-Assistant-Koordinaten an den Dienst übertragen; nur direkt
gelieferte Werte erscheinen. Veraltete Werte werden nicht weiter als aktuell
ausgegeben. Bright-Sky-Livevertrag, Lizenz und Warnstufen-Mapping sind noch
nicht verifiziert. DWD direkt sowie globales Energy Weather sind noch nicht
angebunden und bleiben als unbekannt gekennzeichnet. Gasspeicher- und
SMARD-Quellen bleiben deaktiviert. Ein
[AGSI+-Schlüssel](https://agsi.gie.eu/) kann vorgemerkt werden, aktiviert
jedoch keinen Abruf; Home Assistant speichert ihn in den
Integrationsoptionen, nicht verschlüsselt.

Die optionalen Länder DE, AT und CH betreffen nur neue Forecast- und
Energy-Weather-Funktionen; bestehende Deutschland-Entitäten bleiben
unverändert. Quellenberichte und Blocker stehen in
[Feature-Gap-Analyse](feature_gap_analyse.md) und
[Implementierungs-Backlog](IMPLEMENTATION_BACKLOG.md) sowie
[Migrationshinweise](docs/MIGRATION_NOTES.md).

Der Sensor `sensor.stromnetz_live_renewables_share_load` zeigt die von
Energy-Charts veröffentlichte Kennzahl „Renewable share of load“ in Prozent.
Sie bezieht sich auf die Anbieterdefinition der deutschen Last, nicht auf den
Strommix eines Haushalts. Die genaue Lastbilanz ist nicht vollständig
dokumentiert; Werte über 100 % sind möglich. Fehlende, ungültige oder mehr als
drei Stunden alte Werte sind nicht verfügbar. Es entsteht kein zusätzlicher
API-Abruf.

Für die geplanten Quellen und Phasen dokumentiert die
[Quellenprüfung](SOURCES.md#quellenprüfung-für-die-neuen-phasen)
Endpunkte, Zugänge, bekannte Limits und noch offene Rechte- und
Datenvertragsfragen. Nicht verifizierte neue Quellen sind nicht aktiviert.

Zusätzlich berechnet `sensor.stromnetz_live_calculated_renewables_share_load`
aus der Gesamterzeugung, dem veröffentlichten EE-Erzeugungsanteil und der
Last eine eigene Quote. `sensor.stromnetz_live_renewables_share_load_delta`
zeigt die Differenz zur Anbieterquote in Prozentpunkten. Die bestehenden
Sensoren bleiben unverändert. Die Berechnung benötigt vollständige,
zeitgleiche Eingangswerte und verwendet keine Schätzung für fehlende Werte.
Bei mehr als 40 Minuten Messdatenalter wird kein Wert ausgegeben; durch den
Veröffentlichungsverzug der Quelle können die neuen Werte häufig `unknown`
sein. Details zur Methodik und den Confidence-Stufen:
[Projektentscheidungen](docs/DECISIONS.md#2026-12-15-methodik-und-migration).

`sensor.stromnetz_live_carbon_intensity` schätzt die CO₂-Intensität der
klassifizierten öffentlichen Erzeugung in gCO2eq/kWh; Importe und ungeklärte
Kategorien bleiben ausgeschlossen. Bei über 1 % ungeklärter Erzeugung ist der
Wert unbekannt. Die Attribute zeigen klassifizierte und ungeklärte Leistung
und den ungeklärten Anteil. Wegen unbekannter Importherkunft beträgt die
Confidence höchstens 50. Der Wert beschreibt nicht den Verbrauchsmix.
Auch hier sind vollständige, zeitgleiche und höchstens 40 Minuten alte
Eingaben nötig, einschließlich einer expliziten Kernkraftreihe; fehlende
Kategorien werden nicht als null angenommen. Der Wert kann deshalb häufig
unbekannt sein. Es entstehen keine zusätzlichen API-Abrufe.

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

Die Zeitsensoren haben die Device Class `timestamp`; Attribute `window_start`, `window_end` und `average_price` beschreiben das Fenster. Der Binary Sensor liefert `window_start`/`window_end` des laufenden bzw. nächsten negativen Fensters sowie `window_open_ended`, falls das Ende wegen einer Lücke oder noch nicht veröffentlichter Daten unbekannt ist. In diesem Fall ist `window_end` nur das Ende des letzten bekannten negativen Intervalls.

**Diagnoseattribute** jeder Preisanalyse-Entität: `source`, `source_endpoint`,
`source_type` (`api`), `last_update` (letzter erfolgreicher Abruf der
verwendeten Daten), `data_age` (Sekunden seit diesem Abruf zum
Berechnungszeitpunkt), `confidence` (derzeit unbekannt / `null`),
`measurement_kind` (`derived`), `calculation_time`, `valid_until` und
`price_zone`. Die Analysewerte sind abgeleitete Werte aus der veröffentlichten
Day-Ahead-Preisreihe, keine eigenständige Messung oder Prognose.
`input_generated_at`, `input_interval_minutes`, `input_start`,
`input_end` (exklusiv), `input_count` und `input_unit` beschreiben die
verwendete Preisreihe. Anfang, Ende und Anzahl garantieren keine Lückenfreiheit.
Bei einer in der Zukunft liegenden Abrufzeit ist `data_age` unbekannt.
Der authentifizierte HA-WebSocket `stromnetz_live/prices` liefert mit
`entry_id` die verfügbaren Preiswerte des aktuellen und folgenden Tages in
Quellzeitzone; er kann bei abweichender HA-Zeitzone oder älteren Daten nicht
immer sämtliche Analyse-Eingänge wiedergeben. Einzelwerte werden nicht in
jedem Entity-Attribut dupliziert. Ein vollständiger Eingabenachweis für alle
Fälle bleibt offen. `valid_until` ist keine Garantie gegen nachträgliche
Quellenrevisionen oder neu veröffentlichte Preise.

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
- Ein responsives Dashboard für Mobilgeräte, Tablets und Desktop; keine Handlungsempfehlungen für Energiemärkte.
- Einrichtung und Optionen über Home Assistant, Diagnose und datensparsame Fehlerbehandlung.

Der tatsächliche Umfang hängt von Datenverfügbarkeit, Nutzungsrechten, räumlicher Abdeckung und technischen Grenzen ab. Werte verschiedener Quellen sind nicht automatisch gleich aktuell oder methodisch vergleichbar.

## Nicht-Ziele

- Keine Steuerung kritischer Infrastruktur, keine Netzschutz- oder Sicherheitsfunktion und keine verbindliche Netzstabilitätsbewertung.
- Keine Anlageberatung, Tarifgarantie oder automatische Schaltung von Geräten durch das Projekt.
- Keine ungeprüfte Übernahme geschützter Inhalte, Logos oder eines nicht freigegebenen Website-APIs.
- Keine Zusage sekundengenauer Werte oder vollständiger Nachbildung nicht öffentlich verfügbarer Daten.

## Dokumentation

- [Datenquellen und Recherche](SOURCES.md) · [Architektur](ARCHITECTURE.md) · [Entitätenkonzept](ENTITY_MODEL.md)
- [Dashboardkonzept](DASHBOARD_CONCEPT.md) · [Roadmap](ROADMAP.md) · [Feature-Gap-Analyse](feature_gap_analyse.md)
- [MVP-Definition](MVP.md) · [Energy-Charts-Implementierungsplan](docs/IMPLEMENTATION_PLAN.md)
- [Energy-Charts-Adapter und Antwortmodelle](docs/ENERGY_CHARTS.md)
- [Coordinator-Fehlertoleranz](docs/FAULT_TOLERANCE.md)
- [Projektentscheidungen](docs/DECISIONS.md)
- [Release Notes v0.1.0-rc1](RELEASE_NOTES.md) · [Testanleitung](TESTING.md) · [Changelog](CHANGELOG.md)
- [Dashboard-Implementierung](docs/DASHBOARD_IMPLEMENTATION.md) · [Langzeitstatistiken](docs/LONG_TERM_STATISTICS.md) · [Dashboard-Mockups](docs/DASHBOARD_SCREENSHOTS.md)
- [Experimentelle Indikatoren](docs/EXPERIMENTAL_INDICATORS.md) · [Historie und Statistik](docs/HISTORY_AND_STATISTICS.md)
- [ENTSO-E-Stromflüsse](docs/ENTSOE_PHYSICAL_FLOWS.md)
- [Entwicklung](DEVELOPMENT.md) · [Mitwirken](CONTRIBUTING.md)

Der Projektcode steht unter der [MIT-Lizenz](LICENSE). Für Daten, Marken und Inhalte Dritter gelten deren eigene Bedingungen.
