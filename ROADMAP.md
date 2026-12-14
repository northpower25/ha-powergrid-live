# Roadmap: Stromnetz Live 2.0

Ziel ist ein Energie-Lagezentrum für Deutschland, keine Website-Replik.
Verwendet werden ausschließlich Primärquellen oder dokumentierte APIs, keine
Scraper und keine direkte technische Abhängigkeit von stromnetz-live.de.
Eine Datenquelle gilt erst nach Prüfung ihrer aktuellen Dokumentation, Rechte,
Abdeckung und Nutzungsbedingungen als freigegeben. Die vorhandenen
[MVP-Release-Gates](MVP.md#freigabe-und-blocker-von-v01) gelten weiterhin.
Ältere Empfehlungsvorschläge sind nicht Bestandteil dieser acht Phasen;
für Energiemärkte sind Handlungsempfehlungen ausdrücklich ausgeschlossen.

| Phase | Ziel und Datenquelle | Stand / nächste Schritte |
|---|---|---|
| 1 Markt und Preise | Günstigste und teuerste Stunde, günstigste 3 h, negativer Preis und aktueller Preisrang. Energy-Charts, SMARD als Fallback. | Preisanalyse und Marktansicht vorhanden, aber mit [abweichenden Entity-IDs und Semantik](README.md#analyse-sensoren-preisanalyse). Metadaten teilweise ergänzt; SMARD-Fallback, dessen Preisrechte und Quellwechsel fehlen. |
| 2 Stromflüsse Europa | Import, Export, Nettoimport, Nettoexport, Importabhängigkeit. Energy-Charts, ENTSO-E als Fallback. | Offen. Handels- oder physikalische Flüsse, Länderabdeckung, Vorzeichen, Zeitauflösung und Nenner zuerst definieren; ENTSO-E-Zugang und Nutzungsbedingungen prüfen. |
| 3 EE-Prognosen | Wind-, Solar- und EE-Prognose sowie bestes grünes Zeitfenster. Energy-Charts Forecast; kein Fallback. | Offen. Prognosereihen, Veröffentlichung, Einheiten, Fensterlänge und Optimierungskriterium prüfen und festlegen; keine Ist-Werte als Prognose ausgeben. |
| 4 Wetter und Warnungen | Wetterdaten, Warnungen, Warnstufe und Anzahl. DWD, Bright Sky als Fallback. | Offen. Standort, Warngebiet, Zeitbezug, Lizenz, Datenschutz und vergleichbare Warnsemantik der Fallback-Quelle klären. |
| 5 Nachhaltigkeit | CO₂-Intensität, Eco Score, fossile, Kohle- und Gasabhängigkeit sowie EE-Anteil am Verbrauch. | Offen. Quelle und Bilanzgrenzen für Emissionen und Verbrauch verifizieren; Importstrom nicht mit deutscher Erzeugung gleichsetzen. Die bisherige fossile Erzeugungs-Untergrenze ist kein Verbrauchsanteil. |
| 6 Gasspeicher | Füllstand, 24-h-Änderung, Trend, Volumen, Aktualisierungszeit und Dashboard-Ansicht. GIE AGSI+; kein Fallback. | Offen. API-Zugang, Lizenz, Land/Einheit, Veröffentlichungsverzug und Definition des 24-h-Vergleichs prüfen. |
| 7 Energiemärkte | Brent, WTI und Natural Gas als Markttransparenz ohne Handlungsempfehlungen. | Offen. Dokumentierte Datenquelle, Lizenz, Preisart, Kontrakt, Einheit, Währung und Aktualität sind noch festzulegen. |
| 8 Dashboard V2 | Übersicht, Strommix, Netzfrequenz, Markt, Stromflüsse, Prognosen, Wetter, Nachhaltigkeit, Gasspeicher, Systemstatus. | Die ersten vier Ansichten und Systemstatus existieren; weitere Ansichten und mobile Prüfung fehlen. Quelle und `last_update` für alle Sensoren und responsive Diagramme sind noch nicht vollständig umgesetzt. |

## Geplante Entity-Schlüssel

Die folgenden Schlüssel bezeichnen Ziel-Sensoren mit dem Präfix
`sensor.stromnetz_live_`, keine Zusage bereits vorhandener Entitäten.

| Phase | Schlüssel |
|---|---|
| 1 | `price_rank`, `cheapest_hour`, `expensive_hour`, `cheapest_3h_start`, `negative_price_window` |
| 2 | `import_total`, `export_total`, `net_import`, `net_export`, `import_dependency` |
| 5 | `eco_score`, `carbon_intensity`, `fossil_dependency`, `coal_dependency`, `gas_dependency`, `renewable_load_share` |
| 6 | `gas_storage_fill_level`, `gas_storage_change_24h`, `gas_storage_trend`, `gas_storage_volume`, `gas_storage_updated` |
| 7 | `brent_price`, `wti_price`, `natural_gas_price` |

Für Prognosen und Wetter sind eindeutige Schlüssel, Einheiten und
Entity-Typen vor der Implementierung festzulegen.

## Fachliche und technische Freigaben

- Phase 1 behält bestehende Entity-IDs und Automationen bei. Die gewünschten
  Namen `price_rank`, `cheapest_hour`, `expensive_hour`, `cheapest_3h_start`
  und `negative_price_window` sind Zielnamen, keine bereits verfügbaren
  Alias-Entitäten. Das negative Fenster ist derzeit ein Binary Sensor.
  Migration oder Alias-Verhalten muss vor Einführung geklärt werden.
- Der gewünschte Eco Score gewichtet CO₂-Intensität mit 40 %, EE-Anteil am
  Verbrauch mit 25 %, fossilen Anteil mit 20 % und Importabhängigkeit mit
  15 %. Daraus allein folgt noch kein Score: Normalisierung, Referenzgrenzen,
  zeitliche und räumliche Kompatibilität, fehlende Werte und Rundung sind
  offen. Ohne diese Definition keinen 0–100-Wert ausgeben. Vor einer
  Implementierung Formel, Eingänge, Herkunft und Grenzen dokumentieren.
- Fallbacks nur nach dokumentierter Rechte- und Semantikprüfung einsetzen.
  Bei einem Wechsel Quelle und Datenstand sichtbar machen; fehlende oder
  veraltete Daten nicht als Null oder als aktuelle Messung darstellen.
  Fallbacks sind derzeit nicht implementiert.
- Jede Analyse soll `source`, `last_update`, `data_age`, `confidence` und
  `valid_until` tragen sowie Eingänge und Berechnung nachvollziehbar
  offenlegen. `confidence` bleibt unbekannt, bis eine belastbare,
  dokumentierte Qualitätsmetrik definiert ist. Der Umfang dieser Anforderung
  über die bestehenden Preisanalysen hinaus ist noch umzusetzen.
- Vollständige Type Hints, pytest, Ruff und mypy sind Qualitätsziele, keine
  Aussage über den bereits erreichten Stand. Neue Adapter benötigen Tests
  für Lücken, Einheiten, Zeitgrenzen, Rechte, Fehler und Quellenwechsel.
- Live-Verträge und reale Lizenzantworten der bestehenden Energy-Charts-v2-
  Anbindung müssen noch geprüft werden. Der bisherige Adapter basiert auf
  einer bereitgestellten Spezifikation und Fixtures, nicht auf einem
  erfolgreichen Live-Nachweis ([Details](docs/ENERGY_CHARTS.md)).

Zusätzliche Abrufe können Rate-Limits, Aktualisierungszeiten und Speicherbedarf
erhöhen. Zeitstempel von Messung, Prognose, Veröffentlichung und Abruf sind
getrennt zu behandeln. Neue Quellen oder Phasen werden erst aktiviert, wenn
deren jeweilige Daten- und Betriebsgrenzen verifiziert sind.
