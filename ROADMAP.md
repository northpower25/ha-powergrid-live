# Roadmap: Stromnetz Live 2.0

Ziel ist ein Energie-Lagezentrum für Deutschland, keine Website-Replik.
Verwendet werden ausschließlich Primärquellen oder dokumentierte APIs, keine
Scraper und keine direkte technische Abhängigkeit von stromnetz-live.de.
Eine Datenquelle gilt erst nach Prüfung ihrer aktuellen Dokumentation, Rechte,
Abdeckung und Nutzungsbedingungen als freigegeben. Die vorhandenen
[MVP-Release-Gates](MVP.md#freigabe-und-blocker-von-v01) gelten weiterhin.
Verbindlich sind die [Entscheidungen vom 15. Dezember 2026](docs/DECISIONS.md#2026-12-15-methodik-und-migration)
und die Reihenfolge A–H. Die Tabelle darunter dokumentiert den aktuellen
Implementierungsstand und verbleibende Validierungs-Gates; abweichende
frühere Pläne sind ersetzt.
Ältere Empfehlungsvorschläge sind nicht Bestandteil der Umsetzung;
für Energiemärkte sind Handlungsempfehlungen ausdrücklich ausgeschlossen.
Die technische Vorbereitung darf ohne Live-Antwort beginnen; AGSI+ und
SMARD bleiben deaktiviert. Globales Wetter ist als Energy Weather statt
eines Länder-Mittelwerts definiert; Einzelheiten und tatsächlicher Stand
stehen in den [aktuellen Entscheidungen](docs/DECISIONS.md#2026-12-15-fixturebasierte-implementierung-phase-a-f).

| Phase | Ziel und Datenquelle | Stand / nächste Schritte |
|---|---|---|
| 1 Markt und Preise | Günstigste und teuerste Stunde, günstigste 3 h, negativer Preis und aktueller Preisrang. | Preisanalyse vorhanden. Bestehende Entity-IDs bleiben unverändert, keine Aliase und kein automatischer Fallback. |
| 2 Stromflüsse Europa | Physikalische Flüsse, Energy-Charts primär; ENTSO-E optional. | Energy-Charts-CBPF und bestehender ENTSO-E-Adapter sind per Auswahl angeschlossen; Live-Antworten, Gebiete, Rechte und Einheiten nicht verifiziert. Kein automatischer Wechsel. |
| 3 EE-Prognosen | Wind-, Solar- und EE-Prognose ausschließlich Energy-Charts Forecast. | Forecast-Parser, Abrufe, Entities und Best Green Window fixturebasiert angeschlossen. Keine Istwert-Ableitung; Live-Datenvertrag/Abdeckung/Rate-Limit offen. |
| 4 Wetter und Warnungen | Globaler Länderkontext und lokaler Kontext; DWD primär, Bright Sky sekundär. | Lokales Bright-Sky-Wetter nach Opt-in implementiert; live nicht validiert. DWD direkt und globales Energy Weather ohne Adapter und unbekannt. Kein automatischer Quellenwechsel. |
| 5 Nachhaltigkeit | CO₂-Intensität, Eco Score, fossile und Importabhängigkeit sowie EE-Anteil an der Last. | Anbieter-Lastquote, berechnete Lastquote, Differenz und klassifizierte Erzeugungs-CO₂-Intensität vorhanden. Import Dependency bei vollständigen Flussdaten. Fossil Dependency und Eco Score offen. |
| 6 Gasspeicher | Füllstand, 24-h-Änderung, Trend, Volumen, Aktualisierungszeit und Dashboard-Ansicht. GIE AGSI+; kein Fallback. | Offen. API-Zugang, Lizenz, Land/Einheit, Veröffentlichungsverzug und Definition des 24-h-Vergleichs prüfen. |
| 7 Energiemärkte | Brent, WTI und Natural Gas als Markttransparenz ohne Handlungsempfehlungen. | Offen. Dokumentierte Datenquelle, Lizenz, Preisart, Kontrakt, Einheit, Währung und Aktualität sind noch festzulegen. |
| 8 Dashboard V2 | Übersicht, Strommix, Netzfrequenz, Markt, Stromflüsse, Prognosen, Wetter, Nachhaltigkeit, Gasspeicher, Systemstatus. | Fluss-, Forecast-, Wetter-, Energy-Weather-, Nachhaltigkeits- und Gasansichten sind im Panel. CSS enthält responsive Breakpoints; echte HA-Browser-/Viewport-Abnahme für Desktop, Tablet und Mobile ist offen. |

## Geplante Entity-Schlüssel

Die folgenden Schlüssel bezeichnen Ziel-Sensoren mit dem Präfix
`sensor.stromnetz_live_`, keine Zusage bereits vorhandener Entitäten.

| Phase | Schlüssel |
|---|---|
| 1 | Bestehende Preis-Entities gemäß [README](README.md#analyse-sensoren-preisanalyse), keine neuen Aliase |
| 2 | `import_total`, `export_total`, `net_import`, `net_export`, `import_dependency`, `import_fr`, `import_nl`, `import_be`, `export_pl`, `export_dk`, `export_at`, `export_ch` |
| 5 | `carbon_intensity`, `fossil_dependency`, `import_dependency`, `eco_score`, `renewables_share_load`, `calculated_renewables_share_load`, `renewables_share_load_delta` |
| 6 | `gas_storage_fill_level`, `gas_storage_change_24h`, `gas_storage_trend`, `gas_storage_volume`, `gas_storage_updated` |
| 7 | `brent_price`, `wti_price`, `natural_gas_price` |

Forecast keys sind `forecast_generation_wind`, `forecast_generation_solar`,
`forecast_load`, `forecast_renewables_share`, `forecast_valid_at` und
`best_green_window`. Lokale Wetter- und Energy-Weather-IDs sind in
[ENTITY_MODEL.md](ENTITY_MODEL.md) festgelegt. Diese Adapter sind technisch
angeschlossen, aber nicht live validiert.

## Fachliche und technische Freigaben

- Phase 1 behält bestehende Entity-IDs und Automationen bei. Es gibt keine
  neuen Alias-Entities und keinen automatischen SMARD-Preisfallback.
- `sensor.stromnetz_live_renewables_share_load` stammt direkt vom Anbieter
  und ist kein berechneter Anteil am Haushaltsverbrauch. Die berechnete
  Quote und die Differenz sind separate Entitäten.
- Die Methodik für Eco Score und Stressindex ist in den Projektentscheidungen
  festgelegt. Grid Stress v2 ist angeschlossen; Eco Score und Fossil
  Dependency fehlen weiterhin.
- Quellen nur ausdrücklich wechseln. Fehlende oder veraltete Daten nicht als
  Null oder als aktuelle Messung darstellen.
- Jede Analyse soll `source`, `last_update`, `data_age`, `confidence` und
  `valid_until` tragen sowie Eingänge und Berechnung nachvollziehbar
  offenlegen. Die neue abgestufte Confidence gilt für neue Entitäten; ältere
  Preisanalysen behalten ihre bisherige Semantik.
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

## Prüfpunkte für Nutzerfreigabe

Die folgenden Abnahmen erfordern Zugang zu einer laufenden Home-Assistant-
Installation, einer Umgebung mit funktionierendem Netzwerkzugang oder eine
fachliche Freigabe durch den Betreiber. Bis die Ergebnisse dokumentiert sind,
bleiben die betreffenden Release-Gates offen. Zu jedem Punkt bitte Ergebnis,
Datum, getestete Version bzw. Quelle und relevante Beobachtungen ergänzen.

### Phase 0 – bestehender MVP und Release

- [x] **Energy-Charts Live-Daten:** `/v2/frequency`, `/v2/public_power` und
  `/v2/price` (DE-LU) erfolgreich abrufen. Für jeden Endpunkt Antwortstatus,
  Lizenz/Attribution, Datenalter, Intervall, Gebotszone bzw. Region/Messort und
  gelieferte Reihen dokumentieren. Prüfung durch den Nutzer abgeschlossen;
  Einzelheiten können hier zur dauerhaften Nachweisführung ergänzt werden.
- [x] **Rechte und Verwendung:** Die aktuellen Bedingungen/Lizenzen der
  tatsächlich verwendeten Produkte einschließlich erforderlicher Attribution
  und Weiterverwendung für Home-Assistant-Sensoren bestätigen.
- [x] **Home Assistant:** Unterstützte Minimal- und Maximalversion festlegen
  und Installation, Einrichtung, Neustart, Entitäten und Deinstallation auf
  diesen Versionen abnehmen.
- [x] **HACS:** Aktuelle HACS-Validierung bzw. Aufnahme-/Release-Anforderungen
  prüfen und den Installationsweg testen; HACS-Kompatibilität erst nach
  erfolgreicher Prüfung bestätigen.
- [x] **Dashboard mobil:** Sidebar-Panel in der Home-Assistant-App auf einem
  unterstützten Smartphone auf Lesbarkeit, Bedienbarkeit, Diagramme und
  Überläufe prüfen.
- [x] **Dashboard Tablet/Desktop:** Layout, Navigation und Diagramme auf
  Tablet und Desktop prüfen; Bildschirmgrößen und verwendete HA-Frontend-
  Version dokumentieren.
- [x] **Browser:** Unterstützte Browser festlegen und Panel mindestens in
  diesen Browsern auf Darstellung, Navigation und Browserkonsole prüfen.

### Phase 1–8 – externe Quellen und fachliche Freigaben

- [x] **Flusstyp:** Für die Stromflüsse sind physikalische Grenzflüsse (A11)
  freigegeben; Handelspläne werden nicht verwendet oder damit vermischt.
- [ ] **Stromflüsse / ENTSO-E:** Aktuellen API-Zugang, Token-Verwendung,
  Nutzungsrechte und Attribution für A11 sowie Gebiete/Grenzen, Richtung,
  Vorzeichen, Einheit, Zeitauflösung und Veröffentlichungsverzug mit
  konkreten Live-Beispielen bestätigen.
- [ ] **Energy-Charts als optionale Flussquelle:** Nur falls gewünscht, die
  Semantik und Abdeckung der gelieferten Flussreihen getrennt von ENTSO-E
  belegen; keinen automatischen Quellenwechsel freigeben.
- [ ] **Prognosen:** Aktuelle Energy-Charts-Forecast-Antworten, Lizenz,
  Reihen, räumlichen Bezug, Einheiten, Ausgabezeit und Prognosehorizont
  prüfen. Bestätigen, dass Ist- und Prognosewerte getrennt ausgewiesen werden;
  fehlende Intervalle bleiben fehlend.
- [ ] **Wetter/Warnungen:** DWD-Produkte, Lizenz, Warngebietsbezug,
  Gültigkeitszeiten und benötigte Standortangaben prüfen. Datenschutz und
  Opt-in-Verhalten in der Einrichtung freigeben. Bright Sky nur separat nach
  Nachweis kompatibler Semantik und Nutzungsbedingungen zulassen.
- [ ] **Nachhaltigkeit:** Datenquelle und Bilanzgrenzen für CO₂-Intensität,
  Erzeugung/Verbrauch, erneuerbaren Anteil und Importe fachlich bestätigen.
  Für einen Eco Score zusätzlich Normalisierung, Referenzwerte,
  Kompatibilität der Zeit-/Gebietsbezüge, Umgang mit fehlenden Werten und
  Rundung freigeben; ohne vollständige Definition keinen Score veröffentlichen.
- [ ] **Gasspeicher / GIE AGSI+:** API-Zugang, Lizenz, Land, Einheit,
  Veröffentlichungszeit und Veröffentlichungsverzug prüfen. Die Definition
  „24 h“ als Vergleich des aktuellen Tagesstands mit dem Stand des Vortags
  anhand verfügbarer Tagesdaten bestätigen. `gasspeicherstand.de` bleibt
  ausgeschlossen.
- [ ] **Energiemärkte:** Für Brent, WTI und TTF je eine konkrete zugelassene
  Quelle und Lizenz sowie Preisart/Kontrakt, Währung, Einheit und
  Aktualisierungszeit bestätigen. Daten dürfen nur Information sein, ohne
  Empfehlungen oder Automatisierungen.
- [ ] **Eco Score / Confidence:** Falls diese Kennzahlen freigegeben werden,
  sicherstellen, dass Teilwerte und Eingangsdaten sichtbar sind und fehlende
  bzw. veraltete Werte zu „nicht berechenbar“ führen statt zu Ersatzwerten.
- [ ] **Release-Abnahme je Phase:** Nach Umsetzung jeder Phase Code, Tests,
  Dokumentation, Dashboard, Diagnose und Datenherkunft gemeinsam prüfen und
  erst danach die Phase als abgeschlossen markieren.
