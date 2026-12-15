# Quellenbericht: Energy-Charts-Prognosen

**Prüfstand:** 15. Dezember 2026. **Ergebnis:** Die API ist anhand ihrer
veröffentlichten Dokumentation teilweise spezifiziert, aber nicht live
verifiziert. DNS-Auflösung zu `api.energy-charts.info` scheiterte in dieser
Umgebung; es wurden keine echten Forecast-Antworten abgerufen. Dies ist eine
Quellenprüfung, keine Freigabe zur Aktivierung.

## Endpunkte und dokumentierter Vertrag

| Endpunkt | Dokumentierte Daten | Einschränkungen |
|---|---|---|
| [`/v2/public_power_forecast`](https://api.energy-charts.info/openapi.json) | Prognostizierte öffentliche Erzeugung oder Last in MW. Dokumentierte `production_type`: `solar`, `wind_onshore`, `wind_offshore`, `wind`, `load`. Die Prognoseart ist `current`, `intraday`, `day-ahead` oder `week-ahead`; Last unterstützt laut API-Dokumentation nur `day-ahead`. `country`, `production_type`, `forecast_type`, `start` und `end` sind Filter. | Die Namen der Horizonttypen sind dokumentiert, aber keine belastbare feste Gültigkeitsdauer pro Reihe. Ob jede Kombination aktuell Daten liefert und welche zeitlichen Lücken auftreten, muss live geprüft werden. |
| [`/v2/ren_share_forecast`](https://api.energy-charts.info/openapi.json) | Prognostizierter EE-Anteil an der Last in Prozent; die Anbieterbeschreibung nennt auch Solar-, Onshore- und Offshore-Wind-Anteile. | Erfordert die Prüfung der tatsächlichen Antwort, Zeitachse, `substitute`-Kennzeichnung und Abdeckung. Nicht aus Istwerten rekonstruieren. |

Die aktuelle API-Dokumentation beschreibt ein versioniertes, selbstbeschreibendes
Antwortformat mit Zeitstempeln, Serien-IDs, Einheiten, einer deklarierten
zeitlichen Auflösung sowie tatsächlich verfügbarer Zeitspanne. Zeitstempel
bezeichnen den Anfang des Bezugsintervalls. ISO-8601-Dauern wie `PT15M` oder
`PT1H` sind mögliche Auflösungsangaben; das ist **keine** Zusage, dass jede
Forecast-Reihe eine dieser festen Auflösungen hat. Die konkrete Struktur und
Pflichtfelder jeder Antwort sind vor Implementierung an einer echten,
bereinigten Antwort zu validieren.

Der Abruf ohne Datumsgrenzen reicht laut API-Dokumentation vom aktuellen Tag
bis zum Ende der verfügbaren Prognose. Das liefert keine feste Garantie für
den Horizont oder für die Veröffentlichung eines Forecasts. Die Dokumentation
bezeichnet die Prognosedaten als derzeit nur für Deutschland verfügbar. Eine
Vorhersageart (zum Beispiel `day-ahead`) ist kein genauer Forecast-Ausgabe-
oder Gültigkeitszeitpunkt; beides getrennt speichern.

## Limits, Rechte und Provenienz

- Der API-Katalog nennt standardmäßig 2 Requests/Minute je Client-IP und
  Endpunkt, Burst 4; die Grenzwerte können dynamisch sinken. Für `/v2` gilt
  das jeweilige Limit des entsprechenden v1-Endpunkts. Nicht pro Messreihe
  pollen; koordiniert, sparsam cachen und `Retry-After` respektieren.
- Die allgemeine API-Dokumentation nennt CC BY 4.0 mit Namensnennung
  `energy-charts.info`, sofern das `license`-Feld der konkreten Antwort
  nichts anderes bestimmt. Lizenz und Attribution müssen aus jeder
  tatsächlich verwendeten Antwort übernommen und im Entity-Kontext angezeigt
  werden.
- Quelle: [Energy-Charts API-Katalog](https://api.energy-charts.info/) und
  [API-OpenAPI-Dokumentation](https://api.energy-charts.info/openapi.json).
  Diese Seiten wurden hier über indexierte Originaldokumentations-Ausschnitte
  geprüft; ein direkter Live-Abruf war nicht möglich.

## Eignung und Status

**Teilweise implementierbar, noch nicht release-fähig.** Die dokumentierten
Endpunkte und Datenarten passen zum vereinbarten Forecast-only-Ansatz. Vor
einem Adapter sind echte Antworten für Deutschland, `country`, gültige
Serien-IDs, Einheit, zeitliche Auflösung, Ausgabe-/Gültigkeitszeit, Lücken,
Fehlerantworten, Lizenz und aktuelle Limits zu erfassen. Der Dienst muss
Forecast-Daten klar von Messwerten trennen. Keine stillen Fallbacks,
Interpolation oder Erzeugung von Prognosewerten aus Messreihen.

Die indexierte Beschreibung des älteren `/ren_share_forecast`-Formats nennt
eine `substitute`-Kennzeichnung für ersatzweise aus historischen Werten
gebildete Schätzungen. Ob und in welcher Form diese Kennzeichnung im aktuellen
v2-Vertrag erscheint, ist live zu verifizieren. **Solche ersatzweise
gebildeten Werte sind für dieses Projekt nicht als Forecast zulässig**; bei
Substitution muss die Prognose und das „Best Green Window“ unbekannt bleiben.

Das „Best Green Window“ darf nur aus einer lückenlosen 3-Stunden-Sequenz der
EE-Anteil-an-Last-Forecastreihe bestimmt werden. Empfohlene Bewertung ist
der zeitgewichtete mittlere prognostizierte EE-Anteil im Fenster; bei
unterschiedlichen Intervalllängen muss die Dauer berücksichtigt werden. Die
Tie-Break-Regel (empfohlen: frühester Start) ist vor Implementierung zu
bestätigen. Forecast-Zeitstempel,
Forecast-Erzeugungszeit, Datenabruf und Prognosehorizont müssen separat
erkennbar sein. Bei Zeitachsenlücken oder unzureichendem Forecast-Horizont
kein Fenster ausgeben.

| Teilfunktion | Status | Grund |
|---|---|---|
| Wind-/Solar-Leistungsforecast aus `/v2/public_power_forecast` | **Teilweise implementierbar** | Endpunkt, Typen und MW sind dokumentiert; Kombinationen, Horizon, tatsächliche Antwort und Auflösung nicht live bestätigt. |
| Forecast-EE-Anteil an Last aus `/v2/ren_share_forecast` | **Teilweise implementierbar** | Gewünschte Kennzahl ist dokumentiert; echte aktuelle v2-Antwort und Substitutionssemantik fehlen. |
| „Best Green Window“ | **Teilweise implementierbar** | Fachliche Regel ist festgelegt; hängt von vollständiger, ausreichend dichter und nicht ersetzter EE-Forecast-Zeitreihe ab. |
| Andere Länder / fehlende Forecast-Reihen | **Nicht implementierbar mit dem derzeit dokumentierten Nachweis** | API-Dokumentation nennt Deutschland als Abdeckung. Keine Länderabdeckung oder Reihe unterstellen. |

## Vorgesehene Entitäten und Oberfläche

Vorschlag, noch nicht bestehende IDs: `forecast_wind_onshore`,
`forecast_wind_offshore`, `forecast_solar`, `forecast_renewables_share_load`
und `best_green_window`. Einheiten müssen sich nach verifizierter API-Antwort
richten (`MW`, `%` beziehungsweise Zeitstempel). Falls kein eigenständiger
Wind-Gesamtforecast verfügbar ist, Onshore/Offshore nicht zusätzlich zu
`wind` summieren. Die drei Stunden beziehen sich auf die EE-Lastquote, nicht
auf Strompreis oder erzeugte Leistung.

Forecast-Entities benötigen mindestens die vereinbarten Provenienz- und
Qualitätsattribute (`source`, `source_type`, `last_update`, `data_age`,
`confidence`, `valid_until`, `measurement_kind=forecast`, `area`) sowie
`forecast_issued_at`, `forecast_type`, `valid_time` und `resolution`.
Für abgeleitete Fenster außerdem Start, Ende, Score und verwendete
Forecast-Zeitstempel. Dashboard: eigene Prognose-Ansicht und getrenntes
grünes Zeitfenster; niemals mit dem Preisfenster verwechseln.

## Quellen

- [Energy-Charts API](https://api.energy-charts.info/)
- [Energy-Charts OpenAPI](https://api.energy-charts.info/openapi.json)
- [Energy-Charts API-Dokumentation zu `/v2/public_power_forecast`](https://skmtc.dev/energy-charts/apis/energy-charts-api/docs/v2/public_power_forecast/get) — Drittanbieter-Index, nicht der Datenanbieter; nur ergänzender Hinweis auf die Parameternamen.
- [Energy-Charts API-Dokumentation zu `/v2/ren_share_forecast`](https://skmtc.dev/energy-charts/apis/energy-charts-api/docs/v2/ren_share_forecast/get) — Drittanbieter-Index; aktuelle Substitutionssemantik dort nicht als verifiziert behandeln.

## Technischer Umsetzungsstand

Der Forecast-Adapter ist inzwischen fixturebasiert angeschlossen. Er fragt
Wind, Solar und Last über `/v2/public_power_forecast` sowie EE-Lastanteil über
`/v2/ren_share_forecast` ab; es werden keine Istwerte als Prognose verwendet.
Die Entitäten heißen `forecast_generation_wind`,
`forecast_generation_solar`, `forecast_load`,
`forecast_renewables_share`, `forecast_valid_at` und `best_green_window`.
Die Antwort wird nur verwendet, wenn die expliziten Zeit-, Einheiten-,
Substitutions- und Herkunftsfelder der Implementierung gültig sind.

Das 3-Stunden-Fenster benötigt lückenlose EE-Lastanteilsintervalle; bei
Gleichstand wird der früheste Start gewählt. Die technischen Parser- und
Berechnungstests belegen nur den vereinbarten Fixture-Vertrag. Sie lösen
weder die oben offenen Live-Fragen noch die rechtliche Prüfung. Pro Refresh
fallen vier Forecast-Requests an; endpoint-spezifische Drosselung kann die
erste Aktualisierung merklich verzögern.
