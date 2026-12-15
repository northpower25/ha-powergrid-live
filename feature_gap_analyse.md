# Feature-Gap-Analyse

**Stand:** 15. Dezember 2026. Grundlage sind der aktuelle Integrationscode,
die [Projektentscheidungen](docs/DECISIONS.md#2026-12-15-methodik-und-migration),
[Architektur](ARCHITECTURE.md), [MVP](MVP.md), [Roadmap](ROADMAP.md) und
[Entitätenmodell](ENTITY_MODEL.md). Bei Widersprüchen ersetzen die
Entscheidungen vom 15. Dezember ältere Planungsannahmen.

Die Quellenrecherche und die daraus folgenden Gates sind jetzt getrennt
dokumentiert: [Prognosen](REPORT_FORECASTS.md),
[Wetter](REPORT_WEATHER.md), [Gasspeicher](REPORT_GAS_STORAGE.md),
[Energiemärkte](REPORT_ENERGY_MARKETS.md), [SMARD](REPORT_SMARD.md),
[offene Entscheidungen](FEATURE_GAP_DECISIONS.md) und
[Implementierungs-Backlog](IMPLEMENTATION_BACKLOG.md). Direkte Live-
Antworten waren in dieser Umgebung wegen DNS-Ausfällen nicht abrufbar;
indexierte Anbieterunterlagen sind kein Live- oder Rechtsnachweis.
Die [neuen Beschlüsse](docs/DECISIONS.md#2026-12-15-energy-weather-und-technischer-umsetzungsbeginn)
geben die technische Vorbereitung auch ohne Live-Antwort frei; AGSI+ und
SMARD bleiben als Quellen deaktiviert. Reine Berechnungsmodelle und
Vorbereitungs-Entities sind keine funktionierenden Datenadapter.

## Status und nächste Phasen

| Phase | Stand | Fehlende Umsetzung und Freigabe |
|---|---|---|
| A Foundation/Release | Abgestufte Confidence für neue EE-Analysewerte implementiert; Source-Recherche in [SOURCES.md](SOURCES.md#quellenprüfung-für-die-neuen-phasen). | Vollständige Quellenprüfung, echte HA-/HACS- und Live-Abnahmen. Keine neuen Aliase, keine Änderung bestehender Preis-Entities, kein automatischer Quellenwechsel. |
| B Stromflüsse | ENTSO-E optional vorhanden; Bestandseinstellungen bleiben erhalten. Isolierte Berechnung für vollständige physikalische Flüsse vorbereitet. | Energy-Charts `/v2/cbpf`-Adapter, explizite Quellenwahl und Migration fehlen; Datenvertrag, Gebiete, Einheiten, Lizenz und Live-Antwort prüfen. |
| C Prognosen | Fensterberechnung und inaktive Entities vorbereitet; keine Datenquelle angeschlossen. | Energy-Charts-Forecast-Adapter, Prognoseabfragen, Einbindung, Datenvertrag und Substitution prüfen; keine Ableitung aus Istwerten. |
| D Nachhaltigkeit | Anbieter-Lastquote bleibt unverändert. Separate berechnete Lastquote, Differenz und CO₂-Intensität klassifizierter öffentlicher Erzeugung implementiert. | CO₂-Bilanzgrenzen und Datenvertrag live prüfen, Importmix ergänzen; fossile Abhängigkeit und Importabhängigkeit, dann Eco Score. Verbrauch und deutsche Erzeugung nicht gleichsetzen. |
| E Wetter | Berechnungsmodell für Energy Weather, getrennte Vormerk-Opt-ins sowie inaktive Entities und Dashboardansicht vorbereitet. | DWD/Bright-Sky-Adapter, lokales Wetter, Warnereignis-Zuordnung, Kapazitäts-/Forecastdaten und Integration fehlen; keine Anfrage und keine Wetterwerte. |
| F Grid Stress Index | Bisheriges experimentelles Modell ist weiter aktiv; neue Formel isoliert implementiert. | Bestehende Entität erst nach Einbindung synchroner Pflichtdaten, Optionen-/Recorder-Migration und entsprechender Kennzeichnung umstellen. |
| G Gasspeicher | Inaktives Adapterskelett, Vorbereitungs-Entities, Dashboard und optionale Schlüsselverwaltung vorhanden. | AGSI+-Live-Anbindung, Gastag, Einheiten, Lizenz und API-Antwort prüfen. Keine AGSI+-Abrufe. |
| H Energiemärkte | Nicht implementiert. | Brent, WTI und europäisches TTF; Quelle, konkrete Kontrakte, Tarif, Rechte, Einheit, Währung und Zeitbezug bestimmen. Keine Empfehlungen. |

## Anforderungen je Phase

Adapter, Sensoren, Tests, Dashboard, Dokumentation, Migration und Changelog
gemeinsam prüfen. Vor einer neuen Quelle Endpunkt, Authentifizierung,
Rate-Limit, Lizenz, Attribution, Auflösung, Aktualisierung, Datenvertrag und
Fehlerverhalten vor Liveaktivierung nachweisen. Nicht verifizierte oder rechtlich
ungeklärte Adapter deaktiviert lassen und ihren Status kennzeichnen. Bestehende
Quellen oder Optionen werden dadurch nicht still geändert.

Neue Entitäten benötigen `source`, `source_type`, `last_update`, `data_age`,
`confidence`, `valid_until`, `measurement_kind` und `area`. Fehlende
Pflichteingänge sind keine Nullwerte. Keine Website-Scraper.

## Berechnete EE-Lastquote

`calculated_renewables_share_load = generation_total *
(renewables_share_generation / 100) / load * 100`. Die Erzeugungsquote muss
die **veröffentlichte Anbieterquote** sein; Abfall und Sonstige werden nicht
eigenständig eingeteilt. Der Delta-Sensor zeigt berechnet minus Anbieterquote
in Prozentpunkten. Für beide Berechnungen müssen die benötigten Werte
zeitgleich sein; bei fehlender Quote ist nur das Delta unbekannt.

Die Confidence verwendet das Fünf-Minuten-Abrufintervall und die Messzeit;
nach mehr als 40 Minuten ist der neue Wert `unknown`. Aufgrund des
Anbieterverzugs kann dies häufig vorkommen. Bestehende Sensoren behalten ihre
bisherige Frische- und Statistiksemantik; zusätzliche Recorder-Zustände können
Speicher benötigen.

## Offene methodische Grenzen

- Für den Eco Score sind neben Last, EE-Erzeugung, Gas, Braun- und Steinkohle
  auch die CO₂- und Importteilwerte unverzichtbar. Fehlende Teilwerte machen
  den Score unbekannt. Die Gewichtung ersetzt keine vollständigen Eingänge.
- CO₂-Faktoren für nicht ausdrücklich zugeordnete Reihen und
  Importstromherkunft müssen vor einer Veröffentlichung geklärt werden.
  Fehlen Importherkunftsdaten, dürfen Importe nur wie beschlossen
  ausgeschlossen und die Confidence auf 50 begrenzt werden.
- Abfall, Sonstige, Öl, Kohlegas, Pumpspeicher und Kernkraft erhalten keinen
  pauschalen Faktor. Übersteigt die Summe nicht zugeordneter Kategorien 1 %
  der Gesamterzeugung, ist CO₂ unbekannt mit Confidence 0 und
  `diagnostic_reason = unmapped_generation_categories`. Andernfalls wird
  nur klassifizierte Erzeugung im Nenner verwendet; Attribute weisen die
  ungeklärte Menge und ihren Anteil aus. Wegen ausgeschlossener Importe ist
  die Confidence derzeit höchstens 50. Eine gesonderte
  Zuordnungsentscheidung ist für 1.0 nötig.
- Vor der Wetterumsetzung sind Definition des globalen Landeswerts,
  Standortübertragung, Warngebiet und Abdeckung zu klären. Ein sekundärer
  Dienst bedeutet keine Erlaubnis zum automatischen Quellenwechsel.
- Live-Datenverträge und Rechte der neuen Quellen sind in dieser Umgebung
  wegen DNS-Problemen nicht unmittelbar geprüft. Die Roadmap enthält ältere
  Abnahmehäkchen ohne vollständige Nachweise; sie sind vor einer stabilen
  Freigabe anhand konkreter Versionen und Ergebnisse zu vervollständigen.
