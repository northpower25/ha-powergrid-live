# Entitätenkonzept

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
| `sensor.stromnetz_live_import_by_neighbor_<country>` | MW | measurement | power | – |

## Export

| Entity-ID | Einheit | State Class | Device Class | HA-Kategorie |
|---|---|---|---|---|
| `sensor.stromnetz_live_export_total` | MW | measurement | power | – |
| `sensor.stromnetz_live_export_by_neighbor_<country>` | MW | measurement | power | – |

`<country>` bezeichnet einen später festgelegten stabilen Ländercode, keine wörtliche Entity-ID. Import und Export sind jeweils nichtnegative Richtungswerte. Art des Flusses, Bezugsgebiet und Zeitintervall sind anzugeben; Summen nicht aus widersprüchlichen Daten bilden.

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

| Entity-ID | Einheit | State Class | Device Class | HA-Kategorie |
|---|---|---|---|---|
| `sensor.stromnetz_live_recommendation` | – | – | – | – |
| `sensor.stromnetz_live_recommendation_reason` | – | – | – | – |
| `sensor.stromnetz_live_recommendation_valid_until` | Zeitstempel | – | timestamp | diagnostic |
| `binary_sensor.stromnetz_live_recommendation_available` | – | – | – | diagnostic |

Empfehlungen müssen Eingaben, Bezug, Gültigkeit und Unsicherheit offenlegen. Fehlende oder veraltete Eingaben führen nicht zu einer positiven Empfehlung. Sie sind unverbindlich und lösen keine Schaltungen aus.

## Gemeinsame Regeln

Reihen benötigen nachvollziehbaren Quellen- und Raumbezug, Mess- beziehungsweise Intervallzeit sowie gesonderte Aktualitätsbewertung. Keine Scheinpräzision und keine stumme Umrechnung fehlender Daten auf Null. Die Planung verpflichtet nicht dazu, Zeitreihen als unbeschränkt wachsende Attribute oder mit sekundengenauem Recorder-Verlauf zu speichern. Kosten für Datenbank und API-Zugriffe werden vor Festlegung der Aktualisierung geprüft.
