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
| 2 Stromflüsse Europa | Import, Export, Nettoimport, Nettoexport, Importabhängigkeit. ENTSO-E A11, nur physikalische Flüsse; kein Fallback. | Adapter, Opt-in mit Token, angeforderte Ländersensoren und Dashboard-Ansicht sind implementiert. Noch offen: Live-Vertrag, tatsächliche Einheiten/Abdeckung/Verzug sowie A11-Rechte und Attribution verifizieren; Details in [ENTSO-E-Flussdokumentation](docs/ENTSOE_PHYSICAL_FLOWS.md). |
| 3 EE-Prognosen | Wind-, Solar- und EE-Prognose. Energy-Charts Forecast; kein Fallback. | Prognosen offen. Nutzerentscheidung: Das gewünschte Zeitfenster ist das bereits vorhandene günstigste 3-Stunden-Preisfenster, kein als „grün“ bezeichnetes Fenster. Prognosereihen, Veröffentlichung und Einheiten prüfen; keine Ist-Werte als Prognose ausgeben. |
| 4 Wetter und Warnungen | Wetterdaten, Warnungen, Warnstufe und Anzahl. DWD, Bright Sky als Fallback. | Offen. Nutzerentscheidung: HA-Standortkoordinaten dürfen nach Opt-in und Hinweis übertragen werden. Warngebiet, Zeitbezug, Lizenz und vergleichbare Warnsemantik der Fallback-Quelle klären. |
| 5 Nachhaltigkeit | CO₂-Intensität, Eco Score, fossile, Kohle- und Gasabhängigkeit sowie EE-Anteil am Verbrauch. | `renewables_share_load` zeigt die Energy-Charts-Anbieterreihe zur Last mit dokumentierten Bilanzgrenzen; weitere Kennzahlen sind offen. Eco Score auf Nutzerentscheidung bis zur fachlichen Definition ausgesetzt. Importstrom nicht mit deutscher Erzeugung gleichsetzen; die fossile Erzeugungs-Untergrenze ist kein Verbrauchsanteil. |
| 6 Gasspeicher | Füllstand, 24-h-Änderung, Trend, Volumen, Aktualisierungszeit und Dashboard-Ansicht. GIE AGSI+; kein Fallback. | Offen. API-Zugang, Lizenz, Land/Einheit, Veröffentlichungsverzug und Definition des 24-h-Vergleichs prüfen. |
| 7 Energiemärkte | Brent, WTI und Natural Gas als Markttransparenz ohne Handlungsempfehlungen. | Offen. Dokumentierte Datenquelle, Lizenz, Preisart, Kontrakt, Einheit, Währung und Aktualität sind noch festzulegen. |
| 8 Dashboard V2 | Übersicht, Strommix, Netzfrequenz, Markt, Stromflüsse, Prognosen, Wetter, Nachhaltigkeit, Gasspeicher, Systemstatus. | Die ersten vier Ansichten und Systemstatus existieren; weitere Ansichten und mobile Prüfung fehlen. Quelle und `last_update` für alle Sensoren und responsive Diagramme sind noch nicht vollständig umgesetzt. |

## Geplante Entity-Schlüssel

Die folgenden Schlüssel bezeichnen Ziel-Sensoren mit dem Präfix
`sensor.stromnetz_live_`, keine Zusage bereits vorhandener Entitäten.

| Phase | Schlüssel |
|---|---|
| 1 | `price_rank`, `cheapest_hour`, `expensive_hour`, `cheapest_3h_start`, `negative_price_window` |
| 2 | `import_total`, `export_total`, `net_import`, `net_export`, `import_dependency`, `import_fr`, `import_nl`, `import_be`, `export_pl`, `export_dk`, `export_at`, `export_ch` |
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
- Der Nutzer wünscht einen automatischen SMARD-Preisfallback. Dessen
  Implementierung bleibt bis zur Prüfung von Zugriff, Preisrechten,
  Gebotszone und vergleichbarer Intervallsemantik ausgesetzt.
- `renewable_load_share` ist ein Zielname; implementiert ist
  `sensor.stromnetz_live_renewables_share_load`. Der Wert stammt direkt vom
  Anbieter und ist kein berechneter Anteil am Haushaltsverbrauch.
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
