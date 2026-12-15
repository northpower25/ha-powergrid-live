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
| A Foundation/Release | Confidence-/Herkunftsattribute, Quellenwahl, Diagnose und Ansichten ergänzt. | Live-Datenverträge, Lizenzen und HA-/HACS-Abnahme bleiben offen. Bestehende Preis-IDs bleiben unverändert; keine Alias-Entities oder automatischen Quellenwechsel. |
| B Stromflüsse | Energy-Charts-CBPF und bestehende optionale ENTSO-E-Quelle sind technisch auswählbar; nur physikalische Flüsse. | CBPF-Reihen, Grenzabdeckung, Vorzeichen, Einheit, Lizenz und Live-Verfügbarkeit nicht verifiziert. Vollständige synchronisierte Borders nötig; sonst keine Summen oder Import Dependency. |
| C Prognosen | Forecast-Parser, Abrufe, Entities und Best Green Window sind angeschlossen; keine Istwert-Ableitung. | Fixture-Vertrag vorhanden, reale Antwort, Substitutionssemantik, Auflösung, Horizonte, Lizenz und Ratelimit nicht live bestätigt. |
| D Nachhaltigkeit | Anbieter-Lastquote unverändert; berechnete Lastquote und klassifizierte Erzeugungs-CO₂-Intensität aktiv. Import Dependency kann bei Flussdaten berechnet werden. | Fossil Dependency und Eco Score fehlen; Grid-Stress- und Forecastdaten bleiben von frischen, vollständigen Eingängen abhängig. Verbrauchs- und Erzeugungsmix nicht gleichsetzen. |
| E Wetter | Opt-in-Bright-Sky-Client und lokale Wetter-Entities vorhanden; fehlende Felder/alte Werte bleiben unbekannt. | Live-Vertrag, Lizenz, Limits und Warnstufenformat offen. DWD-direkt und globaler Energy-Weather-Warnungsadapter fehlen; Bright Sky ist kein automatischer Fallback. |
| F Grid Stress Index | v2 ist an bestehende Entity-ID und verfügbare Datenquellen angeschlossen; Deutschland-Referenzlast 75 GW. | Live-Validierung der Eingangsreihen/Zeiten offen. Recorder-Werte vor Modellwechsel sind semantisch nicht vergleichbar. |
| G Gasspeicher | Keine Produktivaktivierung. AGSI+-Key-Feld bleibt optional und wirkungslos; Vorbereitungs-Entities/Dashboard zeigen Status. | API, Authentifizierung, Rechte, Gastag und Live-Antwort offen. Kein Abruf. |
| H Energiemärkte | Nicht implementiert. | Brent, WTI und TTF Front Month benötigen verifizierte Quelle, Kontrakt, Rechte, Einheit, Währung und Zeitbezug. Keine Empfehlungen. |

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
- Forecast-Abfragen gehen aktuell über vier Energy-Charts-Requests. Die
  endpoint-spezifische Drosselung kann den ersten Coordinator-Refresh
  verlängern; dies ist eine bekannte Latenz, kein Fallback auf Istwerte.
- Lokales Wetter überträgt Koordinaten an Bright Sky nur nach Opt-in.
  `highest_warning_level` bleibt unbekannt, wenn Bright Sky keine explizite
  DWD-Stufe 1–4 liefert. Die feste Wind-/Solar-Kapazität ist lediglich im
  Energy-Weather-Modell hinterlegt; mangels globalem Warnungs-/Forecast-
  Adapter wird daraus noch kein produktiver Energy-Weather-Sensor berechnet.
