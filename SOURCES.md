# Datenquellenanalyse

Stand der Recherche: 13. Dezember 2026. Die Zielseite und Original-API-Dokumentationen waren in dieser Umgebung nicht direkt abrufbar. Die Aussagen zur Zielseite stammen aus von der Websuche indexierten Ausschnitten ihrer [Methodikseite](https://stromnetz-live.de/info); sie sind keine vollständige Sichtprüfung. Anbieterangaben beruhen ebenfalls auf indexierten Dokumentationsausschnitten. Verfügbarkeit, aktuelle Bedingungen und konkrete Antwortdaten müssen vor einer Implementierung direkt geprüft werden.

## Beobachtete Kategorien

Die indexierte Methodik beschreibt Netzfrequenz, Strommix und Erneuerbarenquoten, Erzeugung und Last, Grenzflüsse, Regelzonen, CO₂-Intensität und -Tagesbilanz, Strompreisbestandteile, Kraftwerkskarte, Wetterwarnungen sowie modellierte Pumpspeicher- und Gasspeicherstände. Die Übersichtskarte zeigt laut indexiertem Text unter anderem Anlagen ab 10 MW und gebündelte Onshore-Windstandorte aus dem Marktstammdatenregister; kleinere Einzelstandorte sind über einen Schalter zugänglich. Die Leistung einzelner Wind- und Solarstandorte wird laut Methodik anhand nationaler Auslastung und lokalen Wetters **geschätzt**, nicht vor Ort gemessen. Eine vollständige Inventur sichtbarer Ansichten, Prognosen und Interaktionen steht wegen der fehlenden Direktansicht noch aus. Weitere Kategorien im Entitätenmodell sind Projektziele, keine Behauptung über die Website.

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
- **Intervall:** API-Dokumentation nennt Frequenzdaten in Sekundenauflösung. Auflösung ist kein Abrufrecht und keine Garantie für Echtzeit. Der indexierte Stand nennt standardmäßig 2 Anfragen pro Minute mit Burst 4 und für `/price` 2 pro Minute mit Burst 2; aktuelle Limits je Endpunkt vor Nutzung prüfen.
- **Risiken/Lizenz:** Laut Anbieter grundsätzlich CC BY 4.0 mit Namensnennung von Energy-Charts.info, sofern nichts anderes angegeben ist; insbesondere Preisantworten können je Gebotszone abweichende Lizenzen oder Einschränkungen enthalten. `license` und aktuelle Bedingungen pro Datensatz prüfen. Messort, Verzögerung und Revisionen beachten.
- **Kandidaten für Endpunkte:** Laut indexierter [Anbieterdokumentation](https://api.energy-charts.info/) `/v2/frequency`, `/v2/public_power_forecast`, `/v2/ren_share_forecast`, `/v2/signal`, `/v2/price_current` und `/v2/price_next_day`; `/public_power` und `/price` sind ebenfalls genannt. Parameter, Versionen und Rückgaben vor Verwendung direkt prüfen.
- **Authentifizierung:** Eine Drittquelle beschreibt den Zugang ohne Authentifizierung; dies wurde beim Anbieter nicht direkt verifiziert und ist keine Freigabe.
- **Unterschied zur Frequenzquelle der Zielseite:** Eine [Drittbeschreibung des Endpunkts](https://skmtc.dev/energy-charts/apis/energy-charts-api/docs/v2/frequency/get) nennt eine ISE-Messung in Freiburg. Messort, Verzögerung und Messverfahren können von netzfrequenz.info abweichen; kein transparenter 1:1-Ersatz. Die Angabe beim Anbieter überprüfen.

### SMARD – Bundesnetzagentur

- **Beschreibung/Herkunft:** Amtliche Strommarktdaten, unter anderem Erzeugung, Last und Preise; Website-Methodik nennt 15-Minuten-Daten für Regelzonen.
- **URL:** [SMARD](https://www.smard.de/), [Datennutzung](https://www.smard.de/home/datennutzung), [Diagrammdaten](https://www.smard.de/app/chart_data/).
- **Nutzen:** Kandidat für deutsche Marktzeitreihen und Zonendaten.
- **Intervall:** Auflösung und Veröffentlichung sind reihenabhängig; 15 Minuten in der Website-Methodik sind kein zugesichertes Abrufintervall. Verzögerungen und Korrekturen möglich.
- **Risiken/Lizenz:** Laut Bundesnetzagentur stehen Daten aus „Marktdaten visualisieren“ und den entsprechenden Downloads unter CC BY 4.0; Namensnennung „Bundesnetzagentur | SMARD.de“. Nicht pauschal auf alle anderen Inhalte übertragen. Schnittstellenstabilität und erlaubte Nutzung vorab prüfen.
- **Kandidaten für Endpunkte:** Nach [bundesAPI](https://github.com/bundesAPI/smard-api) `https://www.smard.de/app/chart_data/{filter}/{region}/index_{resolution}.json` und `https://www.smard.de/app/chart_data/{filter}/{region}/{filter}_{region}_{resolution}_{timestamp}.json`. Filter-IDs, Zeitstempel und Einheiten müssen pro Reihe überprüft werden; die Dokumentation ist nicht als offizielle API-Zusage gekennzeichnet.
- **Authentifizierung und Beschränkungen:** Die Drittbeschreibung zeigt einfache GET-Anfragen ohne Authentifizierung. Verbindliche Limits und dauerhafte Freigabe des maschinellen Zugriffs sind nicht direkt beim Anbieter bestätigt.

### ENTSO-E Transparency Platform

- **Beschreibung/Herkunft:** Europäische Transparenzplattform für Strommarkt- und Netzdatensätze; in der Website-Methodik im Zusammenhang mit Grenzflüssen genannt.
- **URL:** [Plattform](https://transparency.entsoe.eu/), [API-Leitfaden](https://transparencyplatform.zendesk.com/hc/en-us/articles/15727773247124-ETP-API-Guidelines), [Nutzungsbedingungen](https://transparencyplatform.zendesk.com/hc/en-us/articles/40921911218961-Legal-Terms-and-Conditions).
- **Nutzen:** Kandidat für grenzüberschreitenden Austausch und ergänzende Markt- und Erzeugungsdaten.
- **Intervall:** Je Datensatz unterschiedlich; keine generelle Frequenz verifiziert.
- **Risiken/Lizenz:** Zugang und API-Token, Nutzungsbedingungen und Freigabe jedes Datensatzes prüfen; nicht alle Daten sind automatisch frei weiterverwendbar. Handels- und physikalische Flüsse nicht vermischen; Gebietsgrenzen und Meldeverzug beachten.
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
- **Risiken/Lizenz:** Messort, API-Bedingungen, Weiterverwendung und Rate-Limits vor Einsatz klären. Alternative Messquellen sind nicht automatisch identisch.
- **Endpunkt und Authentifizierung:** Ein [Drittprojekt](https://github.com/AlexEe/Netzfrequenz) nennt `https://www.netzfrequenz.info/act/json`; dessen Existenz und Nutzbarkeit wurden hier nicht beim Anbieter geprüft. Schlüsselbedarf, Lizenz und Abrufbeschränkungen sind unbekannt. Die Nennung eines Endpunkts ist keine Nutzungserlaubnis.

### DWD und Bright Sky

- **Beschreibung/Herkunft:** Wetterdaten beziehungsweise ein möglicher Vermittlungsdienst; die Website-Methodik nennt DWD/Bright Sky für Wetterwarnungen.
- **URL:** [DWD Open Data](https://www.dwd.de/DE/leistungen/opendata/opendata.html), [Bright Sky](https://brightsky.dev/).
- **Nutzen:** Kandidaten für Warnungen und Wetterkontext bei Erzeugungsprognosen.
- **Intervall:** Website-Angabe für Warnungen: 5 Minuten; Aktualisierung und Abrufregeln hängen vom Produkt und Dienst ab.
- **Risiken/Lizenz:** Produktbezogene DWD-Nutzungsbedingungen und Bedingungen des Vermittlers prüfen; Standortübermittlung und Datenschutz beachten. Wetterwerte sind keine Erzeugungsmessung.
- **Endpunkte und Authentifizierung:** Die indexierte [Bright-Sky-Dokumentation](https://brightsky.dev/docs/) nennt `https://api.brightsky.dev/alerts` und keinen erforderlichen API-Schlüssel für die öffentliche Instanz. Als Originalquelle für Warnungen nennt sie `https://opendata.dwd.de/weather/alerts/cap/COMMUNEUNION_DWD_STAT/`; konkrete DWD-Produkte und Datenzugang vor Umsetzung prüfen.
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
- **Endpunkt und Authentifizierung:** Eine [Drittdokumentation](https://open-mastr.readthedocs.io/en/develop/reference/advanced/) beschreibt einen SOAP-Webdienst mit registriertem Konto und Rollen-Token. Die exakten Produktionsendpunkte und Berechtigungen müssen beim Anbieter geprüft werden; ein öffentlicher Download kann andere Bedingungen haben.
- **Intervall und Beschränkungen:** Veröffentlichungs- und Aktualisierungstakt, Lizenz, maschineller Abruf und Weiterverwendung sind nicht direkt verifiziert. Große Registerdaten können Netz, Speicher und Verarbeitung belasten.

### Emissionsfaktoren

- **Beschreibung/Herkunft:** Die Referenz beschreibt Lebenszyklus-Emissionsfaktoren nach UBA/IPCC; die konkreten Originalpublikationen und Versionen sind anhand der Ausschnitte nicht eindeutig identifiziert.
- **URL:** [Umweltbundesamt](https://www.umweltbundesamt.de/), [IPCC](https://www.ipcc.ch/).
- **Nutzen:** Kandidaten für eine transparente Emissionsmethodik; keine Live-Messung.
- **Endpunkt und Authentifizierung:** Für die konkreten Faktoren ist keine API oder Authentifizierung verifiziert; Veröffentlichungen müssen einzeln identifiziert und überprüft werden.
- **Intervall:** Faktoren ändern sich unabhängig von Live-Marktzeitreihen; Aktualisierungszyklen vor Verwendung prüfen.
- **Risiken/Lizenz:** Datensatz, räumliche Genauigkeit, Weiterverwendung, Lizenz und Version der Faktoren prüfen. Eine berechnete CO₂eq-Intensität ist eine Schätzung, nicht die direkte Messung persönlicher Emissionen. Aufsummierte Tageswerte hängen von Abgrenzung und Zeitauflösung ab.

## Entscheidung vor Implementierung

Die Identifikation sämtlicher Quellen ist **nicht abgeschlossen**. Eine vollständige Direktanalyse der Website und die Überprüfung ihrer Originalquellen bleiben ausdrücklich Voraussetzung für Implementierungscode. Indexierte Ausschnitte und Drittbeschreibungen erlauben keine Aussage, dass alle Quellen oder Bedingungen erfasst sind. Zusätzlich sind nicht identifizierte Kartenhintergründe, Daten für Anlagen außerhalb Deutschlands und alle weiteren bei der Direktanalyse sichtbaren Funktionen auf ihre Herkunft zu untersuchen.

Je tatsächlich genutztem Datensatz sind Endpunkt, Dateninhalt, Lizenz und Namensnennung, Zugang, Rate-Limits, Aktualität, Fehlerverhalten und Datenschutz anhand aktueller Originalquellen zu dokumentieren. Ungeprüfte Quellen sind nicht freigegeben. Keine API-Schlüssel oder fremden Datensätze im Repository ablegen.
