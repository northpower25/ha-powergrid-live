# Datenquellenanalyse

Stand der Recherche: 13. Dezember 2026. Die Zielseite und Original-API-Dokumentationen waren in dieser Umgebung nicht direkt abrufbar. Die Aussagen zur Zielseite stammen aus von der Websuche indexierten Ausschnitten ihrer [Methodikseite](https://stromnetz-live.de/info); sie sind keine vollständige Sichtprüfung. Anbieterangaben beruhen ebenfalls auf indexierten Dokumentationsausschnitten. Verfügbarkeit, aktuelle Bedingungen und konkrete Antwortdaten müssen vor einer Implementierung direkt geprüft werden.

## Beobachtete Kategorien

Die indexierte Methodik beschreibt Netzfrequenz, Strommix und Erneuerbarenquoten, Erzeugung und Last, Grenzflüsse, Regelzonen, CO₂-Intensität und -Tagesbilanz, Strompreisbestandteile, Kraftwerkskarte, Wetterwarnungen sowie modellierte Pumpspeicher- und Gasspeicherstände. Eine vollständige Inventur sichtbarer Ansichten, Prognosen und Interaktionen steht wegen der fehlenden Direktansicht noch aus. Weitere Kategorien im Entitätenmodell sind Projektziele, keine Behauptung über die Website.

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

### SMARD – Bundesnetzagentur

- **Beschreibung/Herkunft:** Amtliche Strommarktdaten, unter anderem Erzeugung, Last und Preise; Website-Methodik nennt 15-Minuten-Daten für Regelzonen.
- **URL:** [SMARD](https://www.smard.de/), [Datennutzung](https://www.smard.de/home/datennutzung), [Diagrammdaten](https://www.smard.de/app/chart_data/).
- **Nutzen:** Kandidat für deutsche Marktzeitreihen und Zonendaten.
- **Intervall:** Auflösung und Veröffentlichung sind reihenabhängig; 15 Minuten in der Website-Methodik sind kein zugesichertes Abrufintervall. Verzögerungen und Korrekturen möglich.
- **Risiken/Lizenz:** Laut Bundesnetzagentur stehen Daten aus „Marktdaten visualisieren“ und den entsprechenden Downloads unter CC BY 4.0; Namensnennung „Bundesnetzagentur | SMARD.de“. Nicht pauschal auf alle anderen Inhalte übertragen. Schnittstellenstabilität und erlaubte Nutzung vorab prüfen.

### ENTSO-E Transparency Platform

- **Beschreibung/Herkunft:** Europäische Transparenzplattform für Strommarkt- und Netzdatensätze; in der Website-Methodik im Zusammenhang mit Grenzflüssen genannt.
- **URL:** [Plattform](https://transparency.entsoe.eu/), [API-Leitfaden](https://transparencyplatform.zendesk.com/hc/en-us/articles/15727773247124-ETP-API-Guidelines), [Nutzungsbedingungen](https://transparencyplatform.zendesk.com/hc/en-us/articles/40921911218961-Legal-Terms-and-Conditions).
- **Nutzen:** Kandidat für grenzüberschreitenden Austausch und ergänzende Markt- und Erzeugungsdaten.
- **Intervall:** Je Datensatz unterschiedlich; keine generelle Frequenz verifiziert.
- **Risiken/Lizenz:** Zugang und API-Token, Nutzungsbedingungen und Freigabe jedes Datensatzes prüfen; nicht alle Daten sind automatisch frei weiterverwendbar. Handels- und physikalische Flüsse nicht vermischen; Gebietsgrenzen und Meldeverzug beachten.

### StromGedacht – TransnetBW

- **Beschreibung/Herkunft:** Regionale Netzsituationsanzeige und Prognose; laut Website-Methodik für die Netzampel verwendet.
- **URL:** [API-Dokumentation](https://api.stromgedacht.de/), [Anbieterinformationen](https://www.stromgedacht.de/api).
- **Nutzen:** Kandidat für regionale Ampel und Vorhersage bei unterstützten Postleitzahlen.
- **Intervall:** Die Website nennt 10–15 Minuten für eine Gruppe von Daten; Veröffentlichungstakt und erlaubtes Abrufintervall der konkreten API sind separat zu prüfen.
- **Risiken/Lizenz:** API-Bedingungen beachten. Laut Anbieter sind Baden-Württemberg und Teile Niedersachsens abgedeckt; aktuelle PLZ-Abdeckung prüfen. Eine regionale Ampel darf nicht als bundesweite Netzstabilität ausgegeben werden.

### Netzfrequenz.info

- **Beschreibung/Herkunft:** Netzfrequenzmessung; die Website-Methodik nennt diese Quelle für Frequenz.
- **URL:** [netzfrequenz.info](https://netzfrequenz.info/).
- **Nutzen:** Möglicher Vergleich oder Kandidat für Frequenzwerte.
- **Intervall:** Die Website nennt 3 Sekunden für ihre Anzeige; erlaubte Abrufrate und Verfügbarkeit einer zur Weiterverwendung freigegebenen Schnittstelle sind nicht verifiziert.
- **Risiken/Lizenz:** Messort, API-Bedingungen, Weiterverwendung und Rate-Limits vor Einsatz klären. Alternative Messquellen sind nicht automatisch identisch.

### DWD und Bright Sky

- **Beschreibung/Herkunft:** Wetterdaten beziehungsweise ein möglicher Vermittlungsdienst; die Website-Methodik nennt DWD/Bright Sky für Wetterwarnungen.
- **URL:** [DWD Open Data](https://www.dwd.de/DE/leistungen/opendata/opendata.html), [Bright Sky](https://brightsky.dev/).
- **Nutzen:** Kandidaten für Warnungen und Wetterkontext bei Erzeugungsprognosen.
- **Intervall:** Website-Angabe für Warnungen: 5 Minuten; Aktualisierung und Abrufregeln hängen vom Produkt und Dienst ab.
- **Risiken/Lizenz:** Produktbezogene DWD-Nutzungsbedingungen und Bedingungen des Vermittlers prüfen; Standortübermittlung und Datenschutz beachten. Wetterwerte sind keine Erzeugungsmessung.

### GIE AGSI+

- **Beschreibung/Herkunft:** Europäische Gasspeicherdaten; laut Website-Methodik Quelle für Gasspeicherstände.
- **URL:** [AGSI](https://agsi.gie.eu/).
- **Nutzen:** Optionaler Kontext zur Energieversorgung, kein Stromnetz-Messwert.
- **Intervall:** Website-Methodik nennt täglich; Veröffentlichungsverzug und Korrekturen prüfen.
- **Risiken/Lizenz:** Konkrete API-Zugangsbedingungen und Weiterverwendung nicht verifiziert; ein zusätzlicher Dienst erhöht Abhängigkeiten und Umfang.

### Anlagenregister und Emissionsfaktoren

- **Beschreibung/Herkunft:** Die Referenz beschreibt eine Anlagenkarte und Lebenszyklus-Emissionsfaktoren nach UBA/IPCC. Ein konkretes Anlagenregister als Quelle der Zielseite ist anhand der verfügbaren Ausschnitte nicht bestätigt.
- **URL:** [Marktstammdatenregister](https://www.marktstammdatenregister.de/), [Umweltbundesamt](https://www.umweltbundesamt.de/), [IPCC](https://www.ipcc.ch/).
- **Nutzen:** Kandidaten für Anlagenstammdaten und transparente Emissionsmethodik; keine Live-Messung einer Einzelanlage.
- **Intervall:** Register und Faktoren ändern sich unabhängig von Live-Marktzeitreihen; Aktualisierungszyklen vor Verwendung prüfen.
- **Risiken/Lizenz:** Datensatz, räumliche Genauigkeit, Weiterverwendung, Lizenz und Version der Faktoren prüfen. Eine berechnete CO₂eq-Intensität ist eine Schätzung, nicht die direkte Messung persönlicher Emissionen. Aufsummierte Tageswerte hängen von Abgrenzung und Zeitauflösung ab.

## Entscheidung vor Implementierung

Je tatsächlich genutztem Datensatz sind Endpunkt, Dateninhalt, Lizenz und Namensnennung, Zugang, Rate-Limits, Aktualität, Fehlerverhalten und Datenschutz anhand aktueller Originalquellen zu dokumentieren. Ungeprüfte Quellen sind nicht freigegeben. Keine API-Schlüssel oder fremden Datensätze im Repository ablegen.
