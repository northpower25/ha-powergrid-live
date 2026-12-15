# Entitätenkonzept

Die am 15. Dezember 2026 festgelegte
[Methodik](docs/DECISIONS.md#2026-12-15-methodik-und-migration) hat bei
Widersprüchen Vorrang. Bestehende Preis-Entities bleiben unverändert; Aliase
und automatische Quellenwechsel sind ausgeschlossen.

Für Forecast, Energy Weather, lokales Wetter und Gasspeicher existieren
Vorbereitungs-Entities ohne Datenanbindung. Sie bleiben `unknown`; ihre
Herkunft ist nicht als tatsächliche Datenquelle ausgewiesen. Die
entsprechenden Quellenstatus sind `not_configured` oder
`validation_required`. Details und die Abgrenzung zum produktiv laufenden
alten Stressmodell stehen in den
[aktuellen Entscheidungen](docs/DECISIONS.md#2026-12-15-energy-weather-und-technischer-umsetzungsbeginn).

`carbon_intensity` ist als Intensität klassifizierter öffentlicher Erzeugung
ohne Importe umgesetzt; Grenzen und Diagnose siehe
[Methodik](docs/DECISIONS.md#2026-12-15-methodik-und-migration).

Dies ist ein Zielmodell, keine Liste existierender Entitäten oder Zusage verfügbarer Daten. Alle IDs sind Vorschläge unter der Domain `stromnetz_live`; tatsächliche IDs, Verfügbarkeit und Umfang ergeben sich erst aus freigegebenen Quellen und Home-Assistant-Konventionen. Jedes fachliche Kapitel ist die angeforderte Kategorie. Die letzte Spalte bezeichnet zusätzlich die Home-Assistant-Entitätskategorie: `–` bedeutet keine, `diagnostic` eine Diagnoseentität.

`measurement`, `total` und `total_increasing` sind mögliche State Classes; `–` bedeutet keine. `power`, `energy`, `frequency` und `timestamp` sind vorgesehene Device Classes; `–` bedeutet keine. Die tatsächliche Zulässigkeit jeder Kombination ist bei Implementierung gegen die dann gültige Home-Assistant-Version zu prüfen. Prozentwerte, Preisverhältnisse und CO₂-Intensität erhalten keine unpassende Device Class.

## Netzfrequenz

| Entity-ID | Einheit | State Class | Device Class | HA-Kategorie |
|---|---|---|---|---|
| `sensor.stromnetz_live_grid_frequency` | Hz | measurement | frequency | – |
| `sensor.stromnetz_live_grid_frequency_deviation` | Hz | measurement | frequency | – |
| `sensor.stromnetz_live_grid_frequency_updated` | Zeitstempel | – | timestamp | diagnostic |

Die Abweichung ist Frequenz minus 50 Hz. Messort und Messzeit sind auszuweisen. Eine lokale Messung steht nicht für jeden Netzpunkt.

## Netzstabilität

| Entity-ID | Einheit | State Class | Device Class | HA-Kategorie |
|---|---|---|---|---|
| `sensor.stromnetz_live_regional_grid_status` | – | – | – | – |
| `binary_sensor.stromnetz_live_regional_grid_warning` | – | – | problem | – |
| `binary_sensor.stromnetz_live_frequency_outside_range` | – | – | problem | – |

Der regionale Status und seine Warnung gelten ausschließlich für die abgedeckte Region und die Definition des Anbieters. Die Frequenzwarnung setzt eine später begründete Schwelle voraus; sie ist weder amtliche Netzampel noch umfassende Stabilitätsbewertung. Bei fehlender Eingabe bleibt der jeweilige Zustand unbekannt beziehungsweise nicht verfügbar, nicht automatisch sicher.

## Strommix

| Entity-ID | Einheit | State Class | Device Class | HA-Kategorie |
|---|---|---|---|---|
| `sensor.stromnetz_live_renewables_share_generation` | % | measurement | – | – |
| `sensor.stromnetz_live_renewables_share_load` | % | measurement | – | – |
| `sensor.stromnetz_live_calculated_renewables_share_load` | % | measurement | – | – |
| `sensor.stromnetz_live_renewables_share_load_delta` | Prozentpunkte (`%`) | measurement | – | – |
| `sensor.stromnetz_live_wind_share_generation` | % | measurement | – | – |
| `sensor.stromnetz_live_solar_share_generation` | % | measurement | – | – |
| `sensor.stromnetz_live_hydro_share_generation` | % | measurement | – | – |
| `sensor.stromnetz_live_biomass_share_generation` | % | measurement | – | – |
| `sensor.stromnetz_live_fossil_share_generation` | % | measurement | – | – |

Anteile bezogen auf Erzeugung und Last haben unterschiedliche Nenner. Die Lastquote kann über 100 % liegen. Kategorien dürfen nur anhand passender Quellendefinitionen aggregiert werden.

## Erzeugung

| Entity-ID | Einheit | State Class | Device Class | HA-Kategorie |
|---|---|---|---|---|
| `sensor.stromnetz_live_generation_total` | MW | measurement | power | – |
| `sensor.stromnetz_live_generation_renewable` | MW | measurement | power | – |
| `sensor.stromnetz_live_generation_wind_onshore` | MW | measurement | power | – |
| `sensor.stromnetz_live_generation_wind_offshore` | MW | measurement | power | – |
| `sensor.stromnetz_live_generation_solar` | MW | measurement | power | – |
| `sensor.stromnetz_live_generation_hydro` | MW | measurement | power | – |
| `sensor.stromnetz_live_generation_biomass` | MW | measurement | power | – |
| `sensor.stromnetz_live_generation_lignite` | MW | measurement | power | – |
| `sensor.stromnetz_live_generation_hard_coal` | MW | measurement | power | – |
| `sensor.stromnetz_live_generation_gas` | MW | measurement | power | – |
| `sensor.stromnetz_live_generation_other` | MW | measurement | power | – |
| `sensor.stromnetz_live_generation_pumped_storage` | MW | measurement | power | – |

Summen sind nur bei vollständig definierten und zeitlich kompatiblen Eingaben sinnvoll. Quellenspezifische Kategorien und gegebenenfalls Kernenergie sind nicht stillschweigend in `other` umzudeuten.

## Verbrauch

| Entity-ID | Einheit | State Class | Device Class | HA-Kategorie |
|---|---|---|---|---|
| `sensor.stromnetz_live_load` | MW | measurement | power | – |
| `sensor.stromnetz_live_residual_load` | MW | measurement | power | – |
| `sensor.stromnetz_live_pumped_storage_consumption` | MW | measurement | power | – |

Last, Residual- und Pumpspeicherlast folgen der jeweiligen Anbieterdefinition; ob sie in Summen enthalten sind, muss dokumentiert sein.

## Import

| Entity-ID | Einheit | State Class | Device Class | HA-Kategorie |
|---|---|---|---|---|
| `sensor.stromnetz_live_import_total` | MW | measurement | power | – |
| `sensor.stromnetz_live_import_fr` | MW | measurement | power | – |
| `sensor.stromnetz_live_import_nl` | MW | measurement | power | – |
| `sensor.stromnetz_live_import_be` | MW | measurement | power | – |

## Export

| Entity-ID | Einheit | State Class | Device Class | HA-Kategorie |
|---|---|---|---|---|
| `sensor.stromnetz_live_export_total` | MW | measurement | power | – |
| `sensor.stromnetz_live_export_pl` | MW | measurement | power | – |
| `sensor.stromnetz_live_export_dk` | MW | measurement | power | – |
| `sensor.stromnetz_live_export_at` | MW | measurement | power | – |
| `sensor.stromnetz_live_export_ch` | MW | measurement | power | – |

Die Stromflusssensoren werden nur nach Opt-in mit einem persönlichen
ENTSO-E-API-Token angelegt. Sie verwenden ausschließlich physikalische
Grenzflüsse (A11), nicht kommerzielle Handelspläne. Deutschland plus alle
angrenzenden ENTSO-E-Gebiete bilden die Gesamtsummen; die obigen Länderwerte
sind die angeforderten Einzelsensoren. Dänemark summiert seine zwei
Bietungszonen. Import und Export sind nichtnegative Richtungswerte.
Gesamtsummen benötigen alle Länder in einem identischen, frischen Intervall;
bei Lücken bleiben sie unavailable.

## Abgeleitete Kennzahlen

| Entity-ID | Einheit | State Class | Device Class | HA-Kategorie |
|---|---|---|---|---|
| `sensor.stromnetz_live_net_import` | MW | measurement | power | – |
| `sensor.stromnetz_live_net_export` | MW | measurement | power | – |
| `sensor.stromnetz_live_import_dependency` | % | measurement | – | – |
| `sensor.stromnetz_live_load_indicator` | % | measurement | – | – |
| `sensor.stromnetz_live_load_trend` | MW | – | power | – |

Nettoimport = `max(Import − Export, 0)`, Nettoexport = `max(Export − Import, 0)`;
bei gültigem Saldo ist höchstens einer positiv. Importabhängigkeit =
`Nettoimport / Last * 100` und benötigt Last desselben Messintervalls. Ohne
kompatible und vollständige Eingaben kein Ergebnis. Der Lastindikator bezieht
sich auf eine dokumentierte Referenzlast, nicht auf die lokale Auslastung einer
Leitung. Der beispielhafte Lasttrend ist die Lastdifferenz über ein angegebenes,
festes Zeitfenster; eine Steigung benötigte eine andere Einheit.
Berechnungen und Voraussetzungen stehen im [Architekturkonzept](ARCHITECTURE.md#analyse-berechnungsregeln).

## Emissionen

| Entity-ID | Einheit | State Class | Device Class | HA-Kategorie |
|---|---|---|---|---|
| `sensor.stromnetz_live_carbon_intensity` | gCO₂eq/kWh | measurement | – | – |
| `sensor.stromnetz_live_carbon_emissions_today` | tCO₂eq | total | – | – |

Es handelt sich um methodisch ausgewiesene Schätzungen, nicht um gemessene individuelle Emissionen. Tagesbilanz: lokaler Kalendertag, Quellen und Faktoren versionieren; rückwirkende Korrekturen können den Wert senken. Ohne vollständige Daten keine scheinbar vollständige Bilanz.

## Strompreise

| Entity-ID | Einheit | State Class | Device Class | HA-Kategorie |
|---|---|---|---|---|
| `sensor.stromnetz_live_day_ahead_price` | EUR/MWh | measurement | – | – |
| `sensor.stromnetz_live_day_ahead_price_next_interval` | EUR/MWh | – | – | – |
| `sensor.stromnetz_live_estimated_household_price` | EUR/kWh | measurement | – | – |
| `binary_sensor.stromnetz_live_negative_day_ahead_price` | – | – | – | – |

Umgesetzte Analyse-Entitäten (ohne Empfehlungen, siehe [README](README.md#analyse-sensoren-preisanalyse)); das negative Preisfenster wird als `binary_sensor.stromnetz_live_negative_price_window` bereitgestellt, nicht als oben konzipierter `…_negative_day_ahead_price`:

| Entity-ID | Einheit | State Class | Device Class | HA-Kategorie |
|---|---|---|---|---|
| `sensor.stromnetz_live_price_current_rank` | Rang (einheitenlos) | – | – | – |
| `sensor.stromnetz_live_price_today_min` / `…_today_max` | EUR/MWh | – | – | – |
| `sensor.stromnetz_live_price_next_cheapest_hour` / `…_next_cheapest_3h_start` / `…_next_expensive_hour` | Zeitstempel | – | timestamp | – |
| `binary_sensor.stromnetz_live_negative_price_window` | – | – | – | – |

Die Preisanalyse-Entitäten tragen `source`, `last_update`, `data_age`,
`confidence`, `calculation_time`, `valid_until`, `price_zone` und Metadaten
der Preis-Eingangsreihe. `confidence` ist noch nicht definiert und daher
`null`; zur Bedeutung und den Grenzen siehe [README](README.md#analyse-sensoren-preisanalyse).

Gebotszone, Preisintervall und Zeitpunkt der Veröffentlichung sind anzugeben. Negative Preise sind zulässig. Der geschätzte Haushaltswert setzt individuell nachvollziehbare Preisbestandteile voraus und ist kein garantierter Tarif; bei fehlender Grundlage entfällt er.

## Prognosen

| Entity-ID | Einheit | State Class | Device Class | HA-Kategorie |
|---|---|---|---|---|
| `sensor.stromnetz_live_forecast_generation_wind` | MW | – | power | – |
| `sensor.stromnetz_live_forecast_generation_solar` | MW | – | power | – |
| `sensor.stromnetz_live_forecast_load` | MW | – | power | – |
| `sensor.stromnetz_live_forecast_renewables_share` | % | – | – | – |
| `sensor.stromnetz_live_forecast_grid_status` | – | – | – | – |
| `sensor.stromnetz_live_forecast_valid_at` | Zeitstempel | – | timestamp | diagnostic |

Prognoseziel, Gültigkeitsintervall, Erstellungszeit, Gebiet und Quelle sind kenntlich zu machen. Zeitreihen und ihr Speicherformat werden gesondert entworfen; ein Einzelzustand ersetzt keine komplette Prognose.

## Empfehlungen

Eine Entität pro Regel und Geltungsbereich ist vorgesehen; `<rule>` und `<scope>` stehen für stabile, bei Umsetzung festzulegende Schlüssel, nicht für wörtliche IDs. Die globale und lokale Bewertung derselben Handlung bleiben getrennt. Es werden nur fachlich unterstützte Regeln bereitgestellt; fehlende Geräte oder nicht verfügbare Daten werden nicht als vorhanden ausgegeben.

| Entity-ID-Muster | Zustand / Einheit | State Class | Device Class | HA-Kategorie |
|---|---|---|---|---|
| `sensor.stromnetz_live_<scope>_<rule>_recommendation` | `recommended`, `neutral`, `not_recommended`, `unavailable` | – | – | – |
| `sensor.stromnetz_live_<scope>_<rule>_score` | 0–100, einheitenlos | – | – | – |
| `sensor.stromnetz_live_<scope>_<rule>_confidence` | 0–100, einheitenlos | – | – | – |
| `sensor.stromnetz_live_<scope>_<rule>_valid_until` | Zeitstempel | – | timestamp | diagnostic |

Regelschlüssel decken global Strom jetzt nutzen, Verbrauch verschieben, Elektroauto laden, Speicher laden und entladen, Wärmepumpe bevorzugt betreiben und flexible Verbraucher einschalten ab. Lokal sind mindestens PV-Fenster, Ladezeit, EE-Erzeugungsfenster und Lastverschiebung vorgesehen. Die einzelne Empfehlung enthält als begrenzte, lokalisierbare Metadaten **Priorität**, Begründung, Gebiet, Quellen, Datenstand, Zielintervall und Regelversion; numerischer Score und Confidence sind zusätzlich eigenständig auswertbar. Priorität `high`/`medium`/`low` gilt nur bei `recommended`; sonst fehlt sie. `unavailable` ist ein fachlicher Ergebnisstatus mit Grund; fällt die Integration selbst aus, gelten die HA-Verfügbarkeitsmechanismen. Für ein nicht berechenbares Ergebnis sind Score und Gültigkeitsende nicht verfügbar; Confidence wird nur bei sinnvoll berechenbarer Qualität ausgewiesen. Es gibt keine positiven Standardwerte.

Die Zustände und das konkrete Mapping auf Home-Assistant-Zustand, Übersetzungen und Verfügbarkeit sind bei Umsetzung auf HA-Konformität zu prüfen; technische Statuswerte sind keine bereits vorhandenen Entitäten. Gewichtung, Qualitätsregeln, Ablauf und Konfliktauflösung stehen im [Architekturkonzept](ARCHITECTURE.md#empfehlungssystem). Einzelne Entitäten erhöhen die Anzahl von Zustandsänderungen und den Recorder-Aufwand; sinnvolle Voreinstellungen und eine begrenzte Zahl von Zuständen sind bei der Implementierung zu prüfen.

## Lokaler Kontext und Quellenstatus

| Entity-ID | Einheit / Zustand | State Class | Device Class | HA-Kategorie |
|---|---|---|---|---|
| `sensor.stromnetz_live_local_pv_forecast` | W oder kW | – | power | – |
| `sensor.stromnetz_live_local_context_updated` | Zeitstempel | – | timestamp | diagnostic |
| `sensor.stromnetz_live_<source>_status` | Status | – | – | diagnostic |
| `sensor.stromnetz_live_<source>_last_success` | Zeitstempel | – | timestamp | diagnostic |

Eine lokale PV-Prognose setzt eine geeignete zusätzliche Prognosequelle oder HA-Entität und einen bekannten Anlagenbezug voraus; Wetter allein ist kein PV-Ertrag. Lokaler Wetterkontext kann vorhandene HA-Entitäten verwenden, sofern Herkunft und Aktualität bekannt sind, und muss nicht dupliziert werden. `<source>` ist ein stabiler Quellenplatzhalter. Quellenstatus soll mindestens verfügbar, veraltet, ausgefallen, nicht abgedeckt und nicht freigegeben unterscheiden, soweit bekannt. Der lokale Kontext ist optional und nach ausdrücklicher Zustimmung standortbezogen.

## Gemeinsame Regeln

Reihen benötigen nachvollziehbaren Quellen- und Raumbezug, Mess- beziehungsweise Intervallzeit sowie gesonderte Aktualitätsbewertung. Messung, Prognose und Schätzung bleiben unterscheidbar. Keine Scheinpräzision und keine stumme Umrechnung fehlender Daten auf Null. Die Planung verpflichtet nicht dazu, Zeitreihen als unbeschränkt wachsende Attribute oder mit sekundengenauem Recorder-Verlauf zu speichern. Eine geeignete Schnittstelle für Zukunftsreihen und Kosten für Datenbank und API-Zugriffe werden vor Festlegung der Aktualisierung geprüft. Tier-2-Stammdaten liefern Metadaten, keine Live-Sensorwerte; ihre Bereitstellung erfordert keinen Vollimport pro Installation.
