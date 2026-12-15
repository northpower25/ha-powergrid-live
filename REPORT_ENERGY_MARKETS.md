# Quellenbericht: Energiemarktpreise

**Prüfstand:** 15. Dezember 2026. Zielreihen: Brent Spot, WTI Spot und
TTF-Front-Month-Future. Brent/WTI-Spot und TTF-Future sind unterschiedliche
Produkte und dürfen nicht als austauschbare „Gas-/Ölpreise“ dargestellt
werden. Ein Live-Abruf war wegen DNS-Problemen nicht möglich.

## Quellenvergleich

| Reihe | Geeignete Quelle | Lizenz / Zugang | Home-Assistant-Eignung |
|---|---|---|---|
| Europe Brent Spot | U.S. EIA tägliche Spotpreisreihe `RBRTE` | EIA Open Data API benötigt laut API-Dokumentation einen persönlichen API-Key in der URL. EIA beschreibt Spotreihen als amtliche Daten; EIA-Angaben zu Attribution und möglicher Drittanbieterrechte je Datenreihe kontrollieren. | **Teilweise geeignet** für einen täglichen Referenzsensor in USD/Barrel. Kein Live-Preis. API-Key im Config Flow als Secret führen, URL redigieren, geringe Updatefrequenz und EIA-Limits live bestätigen. |
| Cushing/OK WTI Spot | U.S. EIA tägliche Spotpreisreihe `RWTC` | Wie Brent. WTI bezeichnet Cushing/OK, nicht einen Futures-Kontrakt. | **Teilweise geeignet** als täglicher Referenzsensor in USD/Barrel; Veröffentlichungstag und letzter Datenpunkt ausweisen. |
| TTF Front Month | ICE Endex TTF-Futures, über ICE oder einen autorisierten Datenvertreiber | ICE weist auf proprietäre Marktdaten und Lizenz-/Genehmigungspflichten selbst für delayed öffentliche Darstellung hin. Datenzugang kann kommerzielle Verträge/Gebühren erfordern. Kein freier, verifizierter HA-öffentlicher API-Vertrag festgestellt. | **Nicht implementierbar als frei weiterverteilte Reihe ohne ausdrückliche Lizenz.** Mit autorisiertem Vertrag/API wäre es technisch möglich, aber Schlüssel, Kosten, Quotierung, Rollover und Anzeige-/Weitergaberechte sind zu lösen. |

Die [EIA-API-Dokumentation](https://www.eia.gov/opendata/documentation.php)
beschreibt API v2 und Schlüsselregistrierung. Der EIA-API-Browser identifiziert
`RBRTE` als Europe Brent Spot Price FOB, Dollars per Barrel. Für WTI ist der
entsprechende EIA-Datensatz `RWTC` (Cushing, Oklahoma). EIA-Zeitreihen sind
Spotpreise mit Tagesperiodizität; sie sind keine Echtzeitnotierungen und
keine ICE/NYMEX-Futures.

Für TTF bezeichnet „Front Month“ den jeweils nächsten liquiden
Monats-Futureskontrakt. Ein Sensor muss den konkreten Kontraktmonat,
Lieferpunkt, Währung (typischerweise EUR), Einheit (typischerweise EUR/MWh),
Preisart (Settlement/last/trade), Beobachtungszeit und Rollregel offenlegen.
EEX bietet ebenfalls Gasderivate- und Marktdatenprodukte; das ist aber nicht
automatisch der exakt gewünschte ICE-Endex-TTF-Front-Month-Kontrakt. Ein
Produktwechsel wäre eine fachliche Entscheidung, kein stiller Ersatz.

## Lizenz, Verfügbarkeit und Betrieb

- Die EIA-Datenseite führt die Spotreihe als EIA-Veröffentlichung und
  empfiehlt Quellenangabe/Veröffentlichungsdatum. Für den konkreten
  API-Datensatz, mögliche Rechte Dritter und dessen
  Aktualisierungsfrequenz, rückwirkende Revision und Request-Limit ist die
  aktuelle API-Antwort/Dokumentation vor Umsetzung maßgeblich. Eine
  EIA-API-Key-Anfrage enthält den Key in der URL; HTTP-Logging muss diese
  Query redigieren. Kein Aufruf pro Entity; beide Reihen nach Möglichkeit
  gebündelt und höchstens gemäß veröffentlichtem Limit abrufen.
- ICE erklärt seine Futures-Marktdaten als proprietär. Delayed Daten sind
  nicht automatisch kostenlos weiterverwendbar. Für UI-Anzeige,
  Verteilung über eine Integration und Benutzerzahl sind schriftliche
  Lizenzbedingungen des ICE oder autorisierten Vertreibers erforderlich.
- Eine andere kostenlose Öl-/Gas-Webseite, Suchmaschinenergebnis oder
  Scraper ist kein Ersatz für einen dokumentierten, lizenzierten Vertrag.
  Keine Website-Scraper und keine automatischen Quellenwechsel.

## Entitäten und Konfigurationsbedarf

Vorgeschlagene IDs: `brent_spot_price`, `wti_spot_price`,
`ttf_front_month_price`. Die Entitäten müssen Spot/Futures, Datenquelle,
Kontrakt, Währung, Einheit und Zeitauflösung im Namen/Attributen klar
unterscheiden. Keine bestehenden Strompreis-Entity-IDs ändern oder Aliase
anlegen. Daily EIA-Werte nicht als „aktuell“ darstellen, wenn sie für den
letzten verfügbaren Handelstag gelten.

Setup-/Config-Flow: getrenntes Energiemarkt-Opt-in; nur für EIA-API
erforderlichen persönlichen Schlüssel mit Anbieterlink erfassen und später
änderbar machen. TTF erst aktivieren, wenn eine konkrete lizenzierte
Verbindung sowie deren Geheimnis/Anmeldung vereinbart sind. Keine TTF-
Eingabe ohne verfügbaren Anbieter. Secrets redigieren und keine API-Keys in
Entity-Attributen speichern.

## Bewertung

Brent und WTI: **teilweise implementierbar**, sofern tägliche
EIA-Datenlatenz akzeptiert, aktuelles Limit/Terms bestätigt und Schlüssel
sicher behandelt werden. TTF Front Month: **nicht implementierbar im
öffentlichen Gratis-Integrationsmodell**, bis ein ausdrückliches
Weitergabe-/Anzeige-Recht und ein stabiler API-Datenvertrag vorliegen.
Empfehlung: EIA-Sensoren als separater, explizit aktivierter Marktbereich;
TTF bleibt `not configured`/nicht veröffentlicht, nicht mit EIA-Erdgas oder
einem Web-Scraper substituieren.

## Quellen

- [EIA Open Data API](https://www.eia.gov/opendata/documentation.php)
- [EIA API Browser: Brent Spot `RBRTE`](https://www.eia.gov/opendata/browser/petroleum/pri/spt?data=value&facets=series&series=RBRTE;&frequency=daily)
- [EIA Spotpreise Übersicht](https://www.eia.gov/petroleum/prices/)
- [ICE Futures market data and redistribution](https://www.ice.com/fixed-income-data-services/data-and-analytics/proprietary-data)
- [ICE Developer Portal: ICE Futures Europe](https://developer.ice.com/fixed-income-data-services/catalog/ice-futures-europe)
- [EEX Group DataSource](https://www.eex.com/en/market-data/eex-group-datasource/real-time-data)
