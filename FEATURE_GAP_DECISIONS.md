# Entscheidungen zu offenen Feature Gaps

**Stand:** 15. Dezember 2026. Dies ist eine Liste benötigter Entscheidungen
und Nachweise, keine Freigabe und keine Implementierung. Verbindlich bleiben
die [Projektentscheidungen](docs/DECISIONS.md#2026-12-15-methodik-und-migration):
keine Preis-Entity-Änderung, keine Aliase, keine Breaking Changes, kein
automatischer Quellenwechsel, keine Daten-Scraper und keine ersetzten oder
erfundenen Werte.

| Lücke | Offene Entscheidung | Benötigte Quelle | Vor Implementierung zu verifizieren | Empfehlung |
|---|---|---|---|---|
| Forecasts | Welche Forecast-Typen/Reihen sind für Wind/Solar jeweils Pflicht, und welche Qualitätsstufe genügt für das 3h-Fenster? `substitute=true` muss ausgeschlossen werden; Mittelwert-Gewichtung und Tie-Break (empfohlen: frühester Start) bestätigen. | Energy Charts `/v2/public_power_forecast`, `/v2/ren_share_forecast` | Echte deutsche Antworten, Serien und Einheiten, Horizon, tatsächliche Auflösung, Ausgabe-/Gültigkeitszeit, Lücken, aktuelle Lizenz/Attribution und Rate-Limit. | Forecast-Entities als eigene Schicht; „Best Green Window“ nur aus einer vollständigen, nicht ersetzten, zusammenhängenden 3-Stunden-EE-Anteil-an-Last-Reihe. Bei Lücke unbekannt. |
| Wetter global | Was bedeutet ein Landeswert: Hauptstadt/Referenzstation, repräsentativer Ort oder Aggregation? Welche Länder müssen umfasst sein? | DWD MOSMIX / aktuelle Stationsdaten; Bright Sky als explizite alternative DWD-Schnittstelle | Station-/Länderabdeckung, Mess-/Prognosebedeutung, Veröffentlichung, Kosten/Lizenz, Attribution, Bright-Sky-Limits, Koordinatenverarbeitung und Warngebiete. | Keine erfundene Landesaggregation. Zunächst nur explizite Referenzstation/-ort. Global- und Lokalopt-in getrennt; Quelle auswählbar, kein Failover. |
| Wetter lokal | Soll Home-Assistant-Standort automatisch verwendet werden, oder muss der Nutzer Standort/Station selbst wählen? | DWD oder Bright Sky, je expliziter Wahl | HA-Standortänderung, Datenminimierung, ob Koordinaten an Dritten übertragen werden, Standortgenauigkeit, Warngebiet-Mapping. | Separates Opt-in; Bright Sky nennt Koordinatenübertragung deutlich; Standort nicht in Logs/Diagnosen. |
| DWD-Warnungen | Aggregation mehrerer gleichzeitiger Warnungen; Umgang mit Vorabinformation, abgelaufenen Meldungen und fehlender Warngebietabdeckung. | DWD CAP direkt oder Bright Sky `/alerts` ausdrücklich gewählt | CAP-Semantik/Version, Warnstufen 1–4 und Vorwarnung, Gebietscode und Ausgabezeit, Warnungs-Updates/Entwarnung. | Höchste aktive Stufe nur, wenn als Aggregation beschlossen. Keine Warnung nur bei erfolgreicher Abdeckung behaupten. |
| Physikalische Stromflüsse | Primär Energy Charts, ENTSO-E optional: wie Quellenwahl und bestehendes optionales ENTSO-E Opt-in ohne Änderung bestehender Einträge dargestellt werden. | Energy Charts `/v2/cbpf`; vorhandener ENTSO-E-A11-Adapter | Live-Gebiets-/Richtungswerte, Einheit/Signum, Grenzabdeckung, gemeinsamer Zeitstempel, Rate-Limit, Lizenz. | Explizite Wahl und Migration für Neueinrichtung; bestehende ENTSO-E-Option unverändert, kein automatischer Wechsel. Nur physikalische Flüsse. |
| Grid Stress Index | Wie werden Last, Import, Frequenz und Residuallast zeitlich kompatibel gemacht, wenn Quelle/Auflösung auseinanderliegen? Aktuelle alte Entity-Parameter und Historie. | Vorhandene Energy Charts Reihen plus ausdrücklich aktivierte Flüsse | Verfügbarkeit/Zeiten der Pflichtkomponenten, zulässige Aktualität, Lastobergrenze 75 GW, Input-Semantik, bestehender HA-Statistik-/Optionsbestand. | Freigegebene Formel verwenden; keine Interpolation. Fehlende Pflichtkomponente macht Index unbekannt. Modellversion ausweisen und altes/newes Recorder-Historie als nicht vergleichbar kennzeichnen. |
| CO₂/Nachhaltigkeit | Importstrom ist derzeit ausgeschlossen. Wie folgt später ein dokumentierter Importmix in die Bilanz ein? Noch offene Faktoren für nicht zugeordnete Kategorien bleiben ohne Faktor. | Energy Charts Mix und ggf. dokumentierter Grenzfluss-/Importmix | Quellenabdeckung, Herkunft/Zuteilung, Faktoren, Systemgrenzen, Faktorversion und Balance. | Bestehende Klassifikationsgrenzen und 1-%-Blockierung beibehalten; keine pauschale „Sonstige“-Zuordnung. Eco Score bleibt bis vollständiger Carbon-/Renewable-/Fossil-/Import-Inputs ausgesetzt. |
| Gasspeicher | Ist `full` die maßgebliche Füllstandsreihe; welches Datum gilt als Tagesdatum; tägliche Änderung statt „24h“? | GIE AGSI+ | Aktuelle Authentifizierung (Dokumente widersprechen sich zu Key-Übertragung), vollständige Antwort, Einheiten, Gastag, Missing-Marker, Attribution/Rechte, Rate-Limit. | Ein Opt-in und ein persönlicher, änderbarer Key; ein Tagesabruf. Korrekturen und fehlende Werte sichtbar machen. |
| Energiemärkte | EIA Spot-Tag/Verzug für Brent und WTI akzeptieren? Gibt es einen lizenzierten ICE-Front-Month-Datenvertrag für TTF? | EIA API `RBRTE`, `RWTC`; ICE/autorisiert lizenzierter Distributor für TTF | Aktuelle API-Limits und Key/Terms, Lizenz/Attribution, Veröffentlichungszeit und Revision; TTF-Kontrakt-/Rollover-/Anzeige-/Weitergaberecht. | Brent/WTI als tägliche Spot-Daten explizit so benennen. TTF nicht veröffentlichen, bis Lizenz und stabiler Endpunkt explizit freigegeben sind. |
| SMARD | Wird SMARD als ausdrücklich gewählte alternative Preisquelle unterstützt oder nur in einem Vergleichs-/Diagnosemodus? Bestehende Entities müssen bleiben. | Offizielle SMARD-Datennutzung und JSON-Chart-Endpunkte | Endpunktstabilität, Verfügbarkeit, Preisintervall, Lizenz/Attribution, Datenrevision, Request-Limit und Unterschiede zu Energy Charts. | Technisch separater Adapter hinter expliziter Auswahl; kein automatischer Fallback, keine Datenmischung, dieselben bestehenden Preis-IDs nur nach Nutzerwahl und vollständiger Semantikprüfung. |
| Provenienz/Alter | Wie werden `last_update`, Mess-/Forecastzeit, Alter und `valid_until` für jede Datenquelle verwendet? | Jeweilige Anbieterantwort | tatsächlicher Publikations-/Abrufzeitstempel, Cache/Revision, Toleranz je Reihe, Ablaufregel | Zeitstempel unterscheiden; keine vermeintliche Aktualität aus Abrufzeit ableiten. Neue Entities folgen Entity-Modell und Confidence-Regel. |

Ein Gap ist erst freigegeben, wenn die zugehörigen Quellberichte als
nachgewiesen aktualisiert, die nötige Nutzerentscheidung getroffen und ein
konkreter Datenvertrag mit mindestens einer echten repräsentativen Antwort
gespeichert ist. Fehlende Netzwerk-/Rechteprüfung ist ein Blocker, kein
Anlass, auf sekundäre Inhalte oder Nullwerte auszuweichen.

## Berichte

- [Energy-Charts-Prognosen](REPORT_FORECASTS.md)
- [DWD und Bright Sky](REPORT_WEATHER.md)
- [AGSI+](REPORT_GAS_STORAGE.md)
- [Energiemärkte](REPORT_ENERGY_MARKETS.md)
- [SMARD](REPORT_SMARD.md)
