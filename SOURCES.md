# Datenquellenanalyse

## Vertiefende Feature-Gap-Berichte

- [Energy-Charts-Prognosen](REPORT_FORECASTS.md)
- [DWD und Bright Sky](REPORT_WEATHER.md)
- [GIE AGSI+](REPORT_GAS_STORAGE.md)
- [Brent, WTI und TTF](REPORT_ENERGY_MARKETS.md)
- [SMARD im Vergleich zu Energy Charts](REPORT_SMARD.md)
- [Offene Feature-Gap-Entscheidungen](FEATURE_GAP_DECISIONS.md)
- [Implementierungs-Backlog A–F](IMPLEMENTATION_BACKLOG.md)

## Quellenprüfung für die neuen Phasen

Stand 15. Dezember 2026: Die Angaben stammen aus indexierten
Anbieterdokumenten; ein direkter Live-Abruf scheiterte in dieser
Entwicklungsumgebung an DNS. Die Tabelle ist eine **Vorprüfung**, keine
Freigabe. Status „offen“ bedeutet: Vor Aktivierung direkt anhand einer
bereinigten Antwort, aktueller Anbieterbedingungen und der Zielinstallation
bestätigen. Neue, nicht verifizierte oder rechtlich ungeklärte Adapter
bleiben deaktiviert und sollen `not configured` anzeigen. Bestehende
Anbindungen werden dadurch nicht stillschweigend deaktiviert.

| Quelle / geplanter Endpunkt | Authentifizierung / Limit | Lizenz und Attribution | Auflösung, Aktualisierung, Datenvertrag und Fehler |
|---|---|---|---|
| [Energy-Charts `/v2/cbpf`](https://api.energy-charts.info/) – physikalische Grenzflüsse | Laut API-Katalog ohne Token; Standardlimit 2/min pro IP und Endpunkt, Burst 4, dynamisch reduzierbar; `Retry-After` beachten. | Laut Katalog grundsätzlich CC BY 4.0 mit `energy-charts.info`, sofern die Antwort nichts Abweichendes angibt; konkrete Antwort prüfen. | Indexierte Beschreibung: GW, positiver Import, negativer Export, Länderreihen und Summe. Reale Reihen, Grenzen, gemeinsame Intervalle, Herkunft, Auflösung und Verzug offen; HTTP-/Schemafehler und fehlende Länder dürfen keine Nullsummen erzeugen. |
| [Energy-Charts Forecast](https://api.energy-charts.info/) – `/v2/public_power_forecast`, `/v2/ren_share_forecast` | Ohne Token laut Katalog; gleiches Standardlimit pro Endpunkt und IP. | Katalogangaben wie oben; Lizenz jeder tatsächlichen Antwort prüfen. | Prognoseleistung in MW bzw. prognostizierter EE-Lastanteil in % dokumentiert. Konkrete Reihen-IDs, Modellzeit, Zeitauflösung, Horizon und Veröffentlichung offen; Fehler/Lücken nicht durch Istwerte ersetzen. |
| [DWD Open Data](https://www.dwd.de/DE/leistungen/opendata/opendata.html) – Produkt noch zu wählen | Öffentlicher Zugang; produktspezifische Zugriffsvorgaben und Limits offen. | DWD nennt weitgehend entgeltfreie Daten und eigene Nutzungsbedingungen; Lizenz und Quellenangabe des konkreten Produkts offen. | Datenformat, Abrufintervall, weltweite Gebietsabdeckung, Warngebiete, Warnstufen und Fehlerverhalten produktbezogen belegen; Warnungen außerhalb der Abdeckung nicht als Entwarnung anzeigen. |
| [Bright Sky](https://brightsky.dev/docs/) – `/current_weather`, `/alerts` | Öffentliche Instanz laut Anbieter ohne API-Key; Limits offen. | Vermittelt DWD-Daten; laut Anbieter gelten DWD-Nutzungsbedingungen. Rechte, Attribution und Dienstbedingungen konkret prüfen. | API-/Warnschema, Auflösung, Aktualität, Standort-/Warngebietsbezug und Fehlerfälle offen. Getrenntes Opt-in für Koordinatenübertragung; kein automatischer Wechsel zu DWD. |
| [ENTSO-E A11](docs/ENTSOE_PHYSICAL_FLOWS.md) – `/api` | Persönlicher API-Token; Rechte und aktuelle Limits je Datensatz offen. | ENTSO-E Transparency Platform; tatsächliche A11-Weiterverwendung und Attribution offen. | Implementierung prüft XML, Gebiete, Richtung, MW und Zeitauflösung; reale Antwort, Abdeckung und Verzug nicht live nachgewiesen. Bereits bestehender opt-in Adapter bleibt unverändert. |
| [GIE AGSI+](https://www.gie.eu/transparency-platform/GIE_API_documentation_v013.pdf) – `/api` | Registrierung und persönlicher Schlüssel per `x-key`; aktuelles Limit offen. | GIE-Quellenangabe laut Handbuch erforderlich; Bedingungen und Attribution im konkreten Einsatz bestätigen. | Gastageswerte einschließlich `full` und `gasInStorage` beschrieben; Veröffentlichung, TWh, Änderungsverhalten, Schema und Fehlerantworten live prüfen. `-` oder fehlende Werte nicht als null behandeln. |

Die Quellen und der geplante Nutzungsumfang sind ebenfalls in den
[Projektentscheidungen](docs/DECISIONS.md#2026-12-15-methodik-und-migration)
beschrieben. Neue Sensoreingaben werden erst nach fachlicher Freigabe genutzt;
es erfolgt kein automatischer Anbieterwechsel und kein Website-Scraping.

Stand der Recherche: 13. Dezember 2026. Ausgewertet wurden ein vom Auftraggeber bereitgestellter HTML-Export der Startseite und ein sechsseitiger PDF-Ausdruck. Sie zeigen Momentaufnahmen vom 13. Dezember 2026 um 20:50 beziehungsweise 20:51 Uhr; sie sind nicht im Repository enthalten. Die Live-Seite und Original-API-Dokumentationen waren in dieser Umgebung nicht direkt abrufbar. Weitere Aussagen beruhen auf indexierten Ausschnitten der [Methodikseite](https://stromnetz-live.de/info) und von Anbieterdokumentationen. Verfügbarkeit, aktuelle Bedingungen und konkrete Antwortdaten müssen vor einer Implementierung direkt geprüft werden.

Der HTML-Export verweist auf separate Dateien `anlagen.js` und `home.js`; diese wurden nicht mitgeliefert. Deshalb belegen die Unterlagen weder konkrete Netzwerkaufrufe noch, welche Endpunkte die Website tatsächlich verwendet. Unterseiten, Karteninteraktionen und dynamische Zustände sind nicht vollständig erfasst.

## Beobachtete Kategorien

Die Startseite zeigt Netzfrequenz mit 30-Minuten-Verlauf, Verbrauch, Anteile erneuerbarer Erzeugung und Last, Strommix nach Energieträger, Export, aktuelle Börsenpreise und einen Preisplaner für ein bis drei Stunden mit Viertelstundenpreisen. Genannt werden außerdem Auslastung und eine Karte von Großanlagen. Der sichtbare Preis ist ein Börsenpreis **ohne Steuern, Umlagen und Netzentgelte**, kein vollständiger Haushaltsstrompreis; ein günstiges Börsenpreisfenster ist nicht automatisch das günstigste Tarifzeitfenster.

Die Startseite beschreibt alle Offshore-Windparks, Solarparks, Kraftwerke und Speicher ab 10 MW sowie Onshore-Wind nach Gemeinde ab 50 MW. Dicht stehende Anlagen werden räumlich auseinandergerückt; die angezeigte aktuelle Leistung ist eine **Schätzung** anhand der bundesweiten Auslastung je Energiequelle, keine Messung an der einzelnen Anlage. Für Großbatterien werden keine Echtzeitdaten ausgewiesen. Die indexierte Methodik erwähnt zusätzlich die Berücksichtigung lokalen Wetters bei einzelnen Wind- und Solarstandorten; ob und wo dies über die Startseite hinaus angewendet wird, ist anhand der Exporte nicht überprüfbar.

Die indexierte Methodik beschreibt darüber hinaus Grenzflüsse, Regelzonen, CO₂-Intensität und -Tagesbilanz, Strompreisbestandteile, Wetterwarnungen sowie modellierte Pumpspeicher- und Gasspeicherstände. Eine vollständige Inventur weiterer Ansichten, Prognosen und Interaktionen steht weiterhin aus. Weitere Kategorien im Entitätenmodell sind Projektziele, keine Behauptung über die Website.

### Quellenangaben im Export der Startseite

Die folgende Zuordnung gibt die Angaben der Website wieder; sie bestätigt weder die tatsächlichen Endpunkte noch die Rechte für eine eigene Nutzung.

| Quelle laut Startseite | Genannte Verwendung | Genannte Rechte |
|---|---|---|
| Energy-Charts, Fraunhofer ISE | Erzeugung, Verbrauch, Preise, Stromampel | CC BY 4.0 |
| SMARD, Bundesnetzagentur | Strommarktdaten | im Export nicht einzeln angegeben |
| netzfrequenz.info | Netzfrequenz | im Export nicht angegeben |
| DWD / Bright Sky | Wind, Bewölkung, Temperatur, amtliche Warnungen | CC BY 4.0 / GeoNutzV; Zuordnung zum konkreten Datensatz prüfen |
| Bundesnetzagentur: Marktstammdatenregister und Kraftwerksliste | Anlagen; Daten verändert | dl-de/by-2-0; konkrete Datensätze gesondert prüfen |
| Wikidata | einzelne Anlagenlagen | CC0 für Wikidata-Daten |
| GeoBasis-DE / BKG | Karten; Daten verändert | dl-de/by-2-0; konkretes Kartenprodukt prüfen |

Die Startseite nennt für Erzeugungsdaten häufig **1 bis 3 Stunden Verzögerung**, für manche andere Werte wenige Minuten. Der Export zeigt beispielsweise einen Mix-Zeitstempel von 18:45 Uhr bei einer Seitenzeit von 20:50 Uhr. Diese Beobachtung beschreibt das Datenalter der Momentaufnahme und keinen Veröffentlichungstakt des Anbieters.

Die Methodik nennt für die **Website** etwa 3 Sekunden für Netzfrequenz, 2 Minuten für Strommix und Grenzflüsse, 5 Minuten für Wetterwarnungen und 10–15 Minuten für Börsenpreis, Wetter und Regelzonen. Für Gasspeicher nennt sie täglich. Dies sind keine geprüften Veröffentlichungstakte, keine garantierte Datenaktualität und keine zulässigen Pollingintervalle für dieses Projekt.

## Quellen und Kandidaten

### Stromnetz Live – Referenz

- **Beschreibung/Herkunft:** Darstellung und Methodik der Zielplattform; keine eigene Primärdatenquelle des Projekts.
- **URL:** [Startseite](https://stromnetz-live.de/), [Methodik](https://stromnetz-live.de/info).
- **Nutzen:** Funktionsinventar, Terminologie und Vergleich der Darstellung. Die Methodik nennt unter anderem Energy-Charts/ISE, ENTSO-E, SMARD, StromGedacht, netzfrequenz.info, DWD/Bright Sky und GIE AGSI+.
- **Intervall:** Angaben der Website siehe oben; technische Bereitstellung und Nutzungsgrenzen eines eigenen APIs sind nicht verifiziert.
- **Risiken/Lizenz:** Keine belastbare Freigabe zur Übernahme von Website-Code, Bildern, Gestaltungselementen oder einem internen API ermittelt. Eigenständige Gestaltung und direkte, erlaubte Datenquellen bevorzugen. Kein offizieller Zusammenhang oder Anspruch auf vollständige Übereinstimmung.

### Energy-Charts – Fraunhofer ISE

- **Beschreibung/Herkunft:** Stromerzeugung, Last, Erneuerbare, grenzüberschreitender Austausch, Preise, Prognosen und Frequenz; Daten und Definitionen unterscheiden sich je Endpunkt.
- **URL:** [API-Dokumentation](https://api.energy-charts.info/), [OpenAPI](https://api.energy-charts.info/openapi.json).
- **Nutzen:** Kandidat für Mix, Last, Preis, Prognose und Frequenz; laut indexierter Methodik eine Quelle der Referenzseite.
- **Intervall:** API-Dokumentation nennt Frequenzdaten in Sekundenauflösung. Auflösung ist kein Abrufrecht und keine Garantie für Echtzeit. Der indexierte Stand nennt standardmäßig 2 Anfragen pro Minute mit Burst 4 und für `/price` 2 pro Minute mit Burst 2. Die Limits gelten laut Anbieter je Client-IP und Endpunkt, können lastabhängig sinken und gelten auch für die entsprechenden v2-Endpunkte; aktuelle Limits vor Nutzung prüfen. Mehrere Installationen hinter derselben öffentlichen IP teilen sich daher möglicherweise ein Limit.
- **Risiken/Lizenz:** Laut Anbieter grundsätzlich CC BY 4.0 mit Namensnennung von Energy-Charts.info, sofern nichts anderes angegeben ist; insbesondere Preisantworten können je Gebotszone abweichende Lizenzen oder Einschränkungen enthalten. `license` und aktuelle Bedingungen pro Datensatz prüfen. Messort, Verzögerung und Revisionen beachten.
- **Kandidaten für Endpunkte:** Laut indexierter [Anbieterdokumentation](https://api.energy-charts.info/) `/v2/frequency`, `/v2/public_power_forecast`, `/v2/ren_share_forecast`, `/v2/signal`, `/v2/price_current` und `/v2/price_next_day`; `/public_power` und `/price` sind ebenfalls genannt. Parameter, Versionen und Rückgaben vor Verwendung direkt prüfen.
- **Authentifizierung:** Eine Drittquelle beschreibt den Zugang ohne Authentifizierung; dies wurde beim Anbieter nicht direkt verifiziert und ist keine Freigabe.
- **Unterschied zur Frequenzquelle der Zielseite:** Eine [Drittbeschreibung des Endpunkts](https://skmtc.dev/energy-charts/apis/energy-charts-api/docs/v2/frequency/get) nennt eine ISE-Messung in Freiburg. Messort, Verzögerung und Messverfahren können von netzfrequenz.info abweichen; kein transparenter 1:1-Ersatz. Die Angabe beim Anbieter überprüfen.

### SMARD – Bundesnetzagentur

- **Beschreibung/Herkunft:** Amtliche Strommarktdaten, unter anderem Erzeugung, Last und Preise; Website-Methodik nennt 15-Minuten-Daten für Regelzonen.
- **URL:** [SMARD](https://www.smard.de/), [Datennutzung](https://www.smard.de/home/datennutzung), [Diagrammdaten](https://www.smard.de/app/chart_data/).
- **Nutzen:** Kandidat für deutsche Marktzeitreihen und Zonendaten.
- **Intervall:** Auflösung und Veröffentlichung sind reihenabhängig; 15 Minuten in der Website-Methodik sind kein zugesichertes Abrufintervall. Verzögerungen und Korrekturen möglich.
- **Risiken/Lizenz:** Laut Bundesnetzagentur stehen Daten aus „Marktdaten visualisieren“ und den entsprechenden Downloads unter CC BY 4.0; Namensnennung „Bundesnetzagentur | SMARD.de“. Die [Datennutzungsseite](https://www.smard.de/home/datennutzung) weist zugleich auf eine laufende Prüfung der Lizenzierung von Großhandelspreisen im Verfahren HEDWIG hin. Nicht pauschal auf alle anderen Inhalte übertragen; vor Preisnutzung den aktuellen Stand prüfen. Schnittstellenstabilität und erlaubte Nutzung vorab prüfen.
- **Kandidaten für Endpunkte:** Nach [bundesAPI](https://github.com/bundesAPI/smard-api) `https://www.smard.de/app/chart_data/{filter}/{region}/index_{resolution}.json` und `https://www.smard.de/app/chart_data/{filter}/{region}/{filter}_{region}_{resolution}_{timestamp}.json`. Filter-IDs, Zeitstempel und Einheiten müssen pro Reihe überprüft werden; die Dokumentation ist nicht als offizielle API-Zusage gekennzeichnet.
- **Authentifizierung und Beschränkungen:** Die Drittbeschreibung zeigt einfache GET-Anfragen ohne Authentifizierung. Verbindliche Limits und dauerhafte Freigabe des maschinellen Zugriffs sind nicht direkt beim Anbieter bestätigt.

### ENTSO-E Transparency Platform

- **Beschreibung/Herkunft:** Europäische Transparenzplattform für Strommarkt- und Netzdatensätze; in der Website-Methodik im Zusammenhang mit Grenzflüssen genannt.
- **URL:** [Plattform](https://transparency.entsoe.eu/), [API-Leitfaden](https://transparencyplatform.zendesk.com/hc/en-us/articles/15727773247124-ETP-API-Guidelines), [Nutzungsbedingungen](https://transparencyplatform.zendesk.com/hc/en-us/articles/40921911218961-Legal-Terms-and-Conditions).
- **Nutzen:** Optionaler Quelladapter für physikalische Grenzflüsse (A11); kommerzielle Handelspläne werden nicht als Messfluss dargestellt.
- **Intervall:** Je Datensatz unterschiedlich; keine generelle Frequenz verifiziert.
- **Risiken/Lizenz:** Zugang und API-Token, Nutzungsbedingungen und Freigabe des konkreten A11-Datensatzes prüfen; nicht alle Daten sind automatisch frei weiterverwendbar. Handels- und physikalische Flüsse nicht vermischen; Gebietsgrenzen, Einheiten und Meldeverzug beachten. Der Adapter ist opt-in; Live-Semantik und Nutzungsfreigabe bleiben vor Release zu bestätigen.
- **Endpunkt und Authentifizierung:** Die indexierte [Anbieterdokumentation](https://transparencyplatform.zendesk.com/hc/en-us/articles/12783463360532-Request-Rejections) zeigt `https://web-api.tp.entsoe.eu/api` mit `securityToken` und datenabhängigen Parametern. Ein persönlicher Token und dessen Zugangsvoraussetzungen sind vor Nutzung zu prüfen; Tokens dürfen nicht in Logs oder URLs von Fehlerberichten gelangen.
- **Limit:** Die indexierte [Anbieterangabe](https://transparencyplatform.zendesk.com/hc/en-us/articles/12783148966036-API-Rate-Limit-Part-1) nennt 400 Anfragen pro Minute pro Token mit möglicher temporärer Sperre; keine Empfehlung, dieses Maximum auszuschöpfen. Andere, ältere Beschreibungen nennen zusätzlich IP-Limits; aktuelle Bedingungen direkt verifizieren.

### StromGedacht – TransnetBW

- **Beschreibung/Herkunft:** Regionale Netzsituationsanzeige und Prognose; laut Website-Methodik für die Netzampel verwendet.
- **URL:** [API-Dokumentation](https://api.stromgedacht.de/), [Anbieterinformationen](https://www.stromgedacht.de/api).
- **Nutzen:** Kandidat für regionale Ampel und Vorhersage bei unterstützten Postleitzahlen.
- **Intervall:** Die Website nennt 10–15 Minuten für eine Gruppe von Daten; Veröffentlichungstakt und erlaubtes Abrufintervall der konkreten API sind separat zu prüfen.
- **Risiken/Lizenz:** API-Bedingungen beachten. Laut Anbieter sind Baden-Württemberg und Teile Niedersachsens abgedeckt; aktuelle PLZ-Abdeckung prüfen. Eine regionale Ampel darf nicht als bundesweite Netzstabilität ausgegeben werden.
- **Endpunkte und Authentifizierung:** Indexierte [API-Dokumentation](https://api.stromgedacht.de/) nennt `/v1/now`, `/v1/states` und `/v1/statesRelative`, jeweils mit regionsbezogenen Parametern. Ein technischer Schlüsselbedarf ist nicht direkt verifiziert. Die indexierten [Nutzungsbedingungen](https://stromgedacht.de/api-info/nutzungsbedingungen) beschreiben einen gesonderten Vertragsschluss über die Anbieterwebsite; fehlende technische Authentifizierung wäre keine Zustimmung.
- **Nutzungsbeschränkung:** Die indexierten Bedingungen gestatten ausschließlich private, nicht kommerzielle Nutzung und nennen maximal sechs Lesezugriffe pro Minute sowie Quellenangabe und weitere Bedingungen bei Weitergabe. Sie sind keine allgemeine Open-Data-Lizenz. Für eine Veröffentlichung insbesondere Zustimmung, Benutzerhinweis und Vereinbarkeit mit den Nutzungsbedingungen direkt klären.

### Netzfrequenz.info

- **Beschreibung/Herkunft:** Netzfrequenzmessung; die Website-Methodik nennt diese Quelle für Frequenz.
- **URL:** [netzfrequenz.info](https://netzfrequenz.info/).
- **Nutzen:** Möglicher Vergleich oder Kandidat für Frequenzwerte.
- **Intervall:** Die Website nennt 3 Sekunden für ihre Anzeige; erlaubte Abrufrate und Verfügbarkeit einer zur Weiterverwendung freigegebenen Schnittstelle sind nicht verifiziert.
- **Risiken/Lizenz:** Die indexierte [Anbieterseite](https://www.netzfrequenz.info/verlauf-3-minuten) nennt Hamburg als Messort. API-Bedingungen, Weiterverwendung und Rate-Limits vor Einsatz klären. Alternative Messquellen sind nicht automatisch identisch.
- **Endpunkt und Authentifizierung:** Ein [Drittprojekt](https://github.com/AlexEe/Netzfrequenz) nennt `https://www.netzfrequenz.info/act/json`; dessen Existenz und Nutzbarkeit wurden hier nicht beim Anbieter geprüft. Schlüsselbedarf, Lizenz und Abrufbeschränkungen sind unbekannt. Die Nennung eines Endpunkts ist keine Nutzungserlaubnis.

### DWD und Bright Sky

- **Beschreibung/Herkunft:** Wetterdaten beziehungsweise ein möglicher Vermittlungsdienst; die Website-Methodik nennt DWD/Bright Sky für Wetterwarnungen.
- **URL:** [DWD Open Data](https://www.dwd.de/DE/leistungen/opendata/opendata.html), [Bright Sky](https://brightsky.dev/).
- **Nutzen:** Kandidaten für Warnungen und Wetterkontext bei Erzeugungsprognosen.
- **Intervall:** Website-Angabe für Warnungen: 5 Minuten; Aktualisierung und Abrufregeln hängen vom Produkt und Dienst ab.
- **Risiken/Lizenz:** Produktbezogene DWD-Nutzungsbedingungen und Bedingungen des Vermittlers prüfen; Standortübermittlung und Datenschutz beachten. Wetterwerte sind keine Erzeugungsmessung.
- **Endpunkte und Authentifizierung:** Die indexierte [Bright-Sky-Dokumentation](https://brightsky.dev/docs/) nennt `https://api.brightsky.dev/alerts` und `/current_weather` und keinen erforderlichen API-Schlüssel für die öffentliche Instanz; für die Daten gelten laut Dokumentation die DWD-Nutzungsbedingungen. Als Originalquellen nennt sie `https://opendata.dwd.de/weather/alerts/cap/COMMUNEUNION_DWD_STAT/` für Warnungen und `https://opendata.dwd.de/weather/weather_reports/synoptic/germany/json/` für aktuelle Beobachtungen. Konkrete Produkte und Datenzugang vor Umsetzung prüfen.
- **Unterschied:** DWD-Direktdaten vermeiden die zusätzliche Bright-Sky-Abhängigkeit, können aber andere Datenformate, Regionszuordnung und eigene Verarbeitung erfordern. Für die Verarbeitung und Veröffentlichung gelten die jeweiligen DWD-Bedingungen; Abruflimits sind nicht verifiziert.

### GIE AGSI+

- **Beschreibung/Herkunft:** Europäische Gasspeicherdaten; laut Website-Methodik Quelle für Gasspeicherstände.
- **URL:** [AGSI](https://agsi.gie.eu/).
- **Nutzen:** Optionaler Kontext zur Energieversorgung, kein Stromnetz-Messwert.
- **Intervall:** Website-Methodik nennt täglich; Veröffentlichungsverzug und Korrekturen prüfen.
- **Risiken/Lizenz:** Konkrete API-Zugangsbedingungen und Weiterverwendung nicht verifiziert; ein zusätzlicher Dienst erhöht Abhängigkeiten und Umfang.
- **Endpunkt und Authentifizierung:** Eine [Drittbeschreibung](https://signal-lab.qdt.ai/datasets/gie-agsi) nennt `https://agsi.gie.eu/api` und einen persönlichen Schlüssel im `x-key`-Header. Registrierung, Schlüssel, Nutzungsbedingungen und das dort genannte Limit von 60 Anfragen pro Minute sind beim Anbieter direkt zu bestätigen.

### Marktstammdatenregister

- **Beschreibung/Herkunft:** Öffentliches Anlagenregister der Bundesnetzagentur. Die indexierte Methodik der Zielseite nennt es als Quelle der Übersichtskarte.
- **URL:** [Marktstammdatenregister](https://www.marktstammdatenregister.de/), [Informationen zum Webdienst](https://www.marktstammdatenregister.de/MaStRHilfe/subpages/webdienst.html).
- **Nutzen:** Anlagenstandorte und Stammdaten; keine aktuellen Messwerte einzelner Anlagen.
- **Endpunkt und Authentifizierung:** Der [Datendownload](https://www.marktstammdatenregister.de/MaStR/Datendownload) stellt laut indexierter Anbieterseite öffentliche Daten als XML-Gesamtexport bereit. Eine [Drittdokumentation](https://open-mastr.readthedocs.io/en/develop/reference/advanced/) beschreibt außerdem einen SOAP-Webdienst mit registriertem Konto und Rollen-Token. Konkrete Downloadadressen, maschinellen Zugriff, Produktionsendpunkte und Berechtigungen beim Anbieter prüfen; Download und Webdienst nicht gleichsetzen.
- **Intervall und Beschränkungen:** Laut indexierter [Anbieterhilfe](https://www.marktstammdatenregister.de/MaStRHilfe/subpages/datenexport.html) wird der Gesamtexport in der Regel täglich um 5 Uhr aktualisiert und die Zahl gleichzeitiger Downloads begrenzt. Die Downloadseite nennt für die aufgeführten Exporte dl-de/by-2-0. Die konkrete Fassung und Namensnennung sind vor Verwendung direkt zu prüfen. Der dort indexierte Gesamtauszug umfasst über 3 GB komprimiert; wiederholte Vollimporte pro Home-Assistant-Installation können Bandbreite, Speicher und CPU stark belasten und den Anbieter beanspruchen.

### Kraftwerksliste der Bundesnetzagentur

- **Beschreibung/Herkunft:** Ergänzende amtliche Liste von Erzeugungsanlagen; im Startseitenexport neben dem Marktstammdatenregister genannt.
- **URL und Endpunkt:** [Kraftwerksliste](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/Versorgungssicherheit/Erzeugungskapazitaeten/Kraftwerksliste/artikel.html); die indexierte Anbieterseite nennt CSV- und XLSX-Downloads. Stabile Downloadadressen und Authentifizierung sind nicht direkt geprüft.
- **Nutzen:** Ergänzung oder Abgleich von Stammdaten; keine Echtzeitmessung.
- **Intervall und Beschränkungen:** Veröffentlichungsrhythmus, maschineller Zugriff und Weiterverwendung des konkreten Downloads sind nicht direkt verifiziert.
- **Risiken/Lizenz:** Die Startseite schreibt der Liste dl-de/by-2-0 zu; die Bedingungen der konkreten Originaldatei sind unabhängig zu prüfen. Datensatzabgrenzung, Doppelzählungen und abweichende Datenstände gegenüber dem Register beachten.

### Wikidata

- **Beschreibung/Herkunft:** Die Startseite nennt Wikidata für einzelne Anlagenlagen.
- **URL und Endpunkt:** [Wikidata](https://www.wikidata.org/), [SPARQL-Dienst](https://query.wikidata.org/sparql).
- **Nutzen:** Kandidat zur Ergänzung fehlender Geokoordinaten; konkrete Datensätze und Zuordnung der Website sind unbekannt.
- **Intervall und Authentifizierung:** Daten ändern sich laufend; ein Veröffentlichungstakt der konkret verwendeten Objekte, Schlüsselbedarf und maschinelle Nutzungsgrenzen sind hier nicht direkt geprüft.
- **Risiken/Lizenz:** Laut indexierter [Wikidata-Dokumentation](https://www.wikidata.org/wiki/Wikidata:SPARQL_query_service/Copyright) sind Wikidata-Daten CC0; für eingebundene Medien oder externe Daten gelten gegebenenfalls andere Rechte. Koordinaten und Objektzuordnungen können ungenau oder veraltet sein.

### GeoBasis-DE / BKG

- **Beschreibung/Herkunft:** Die Startseite nennt BKG-Geodaten als Kartengrundlage und weist auf Veränderungen hin.
- **URL und Endpunkt:** [BKG](https://www.bkg.bund.de/); der Export verlinkt eine [Quellenübersicht für Verwaltungs- und NUTS-Gebiete](https://sgx.geodatenzentrum.de/web_public/gdz/datenquellen/datenquellen_vg_nuts.pdf). Das konkret eingesetzte Produkt und ein API- oder Download-Endpunkt sind nicht identifiziert.
- **Nutzen:** Kandidat für Verwaltungsgrenzen und geographischen Kontext.
- **Intervall und Authentifizierung:** Produktabhängig; für die konkret verwendete Karte nicht verifiziert.
- **Risiken/Lizenz:** Die Startseite nennt dl-de/by-2-0 und veränderte Daten. Die indexierte [BKG-Produktbeschreibung für NUTS5000](https://gdz.bkg.bund.de/index.php/default/digitale-geodaten/verwaltungsgebiete/nuts-gebiete-1-5-000-000-stand-31-12-nuts5000-31-12.html) fordert einen sichtbaren Quellen- und Änderungshinweis; sie belegt nicht, dass die Website genau dieses Produkt nutzt. Je Produkt Lizenz, Datenurheber, Namensnennung und Aktualität separat prüfen.

### Emissionsfaktoren

- **Beschreibung/Herkunft:** Die Referenz beschreibt Lebenszyklus-Emissionsfaktoren nach UBA/IPCC; die konkreten Originalpublikationen und Versionen sind anhand der Ausschnitte nicht eindeutig identifiziert.
- **URL:** [Umweltbundesamt](https://www.umweltbundesamt.de/), [IPCC](https://www.ipcc.ch/).
- **Nutzen:** Kandidaten für eine transparente Emissionsmethodik; keine Live-Messung.
- **Endpunkt und Authentifizierung:** Für die konkreten Faktoren ist keine API oder Authentifizierung verifiziert; Veröffentlichungen müssen einzeln identifiziert und überprüft werden.
- **Intervall:** Faktoren ändern sich unabhängig von Live-Marktzeitreihen; Aktualisierungszyklen vor Verwendung prüfen.
- **Risiken/Lizenz:** Datensatz, räumliche Genauigkeit, Weiterverwendung, Lizenz und Version der Faktoren prüfen. Eine berechnete CO₂eq-Intensität ist eine Schätzung, nicht die direkte Messung persönlicher Emissionen. Aufsummierte Tageswerte hängen von Abgrenzung und Zeitauflösung ab.

## Entscheidung vor Implementierung

Die Identifikation sämtlicher Quellen ist **nicht abgeschlossen**. Eine vollständige Direktanalyse der Website und die Überprüfung ihrer Originalquellen bleiben ausdrücklich Voraussetzung für Implementierungscode. Startseitenexport, indexierte Ausschnitte und Drittbeschreibungen erlauben keine Aussage, dass alle Quellen oder Bedingungen erfasst sind. Zusätzlich sind das konkret eingesetzte BKG-Kartenprodukt, Daten für Anlagen außerhalb Deutschlands und alle weiteren bei der Direktanalyse sichtbaren Funktionen auf ihre Herkunft zu untersuchen.

Je tatsächlich genutztem Datensatz sind Endpunkt, Dateninhalt, Lizenz und Namensnennung, Zugang, Rate-Limits, Aktualität, Fehlerverhalten und Datenschutz anhand aktueller Originalquellen zu dokumentieren. Ungeprüfte Quellen sind nicht freigegeben. Keine API-Schlüssel oder fremden Datensätze im Repository ablegen.
