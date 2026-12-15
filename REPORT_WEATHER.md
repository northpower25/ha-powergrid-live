# Quellenbericht: Wetter und Warnungen

**Prüfstand:** 15. Dezember 2026. **Ergebnis:** DWD-Datenprodukte und
Bright-Sky-API sind dokumentiert; direkte Live-Antworten und die Abdeckung
wurden hier wegen DNS-Fehlern nicht verifiziert. Besonders der Wunsch nach
einem einzelnen „globalen“ Wert für ein gewähltes Land ist semantisch nicht
definiert.

**Beschluss nach dieser Recherche:** Ein solcher Landesmittelwert ist nicht
gewünscht. Stattdessen gelten Energy Weather und ein separat opt-in-fähiger
lokaler Kontext gemäß den
[aktualisierten Entscheidungen](docs/DECISIONS.md#2026-12-15-energy-weather-und-technischer-umsetzungsbeginn).
Nachfolgende ältere Vorschläge zu Referenzorten werden dadurch ersetzt.

## DWD-Direktzugriff

Der DWD stellt Open Data als Dateien und Produktverzeichnisse bereit, nicht
als ein einzelnes universelles Wetter-REST-API. Produkte haben eigene
Formate, Stationen/Gebiete, Laufzeiten und Aktualisierungspläne. MOSMIX
Station-Forecasts und aktuelle Stationsbeobachtungen sind getrennte Produkte;
Warnungen werden unter anderem als CAP-Daten veröffentlicht. Direkte Nutzung
verlangt Dateilisten/Stationen, Parser und produktspezifische
Aktualisierungslogik. Einen stabilen direkten Zugriff auf einzelne aktuelle
Werte und Produktverträge konnten wir nicht live feststellen.

Der DWD nennt viele frei zugängliche Wetter- und Klimainformationen. Seine
Open-Data-Seite verweist auf Nutzungsbedingungen und auf CC BY 4.0 für
entsprechende Datensätze; Produktlizenz und vorgeschriebene Attribution sind
für jedes konkrete Produkt zu kontrollieren (übliche DWD-Nennung:
`Quelle: Deutscher Wetterdienst`). Direkte Wetterdaten sind kein
PV-/Wind-Leistungsforecast.

## Bright Sky

[Bright Sky Dokumentation](https://brightsky.dev/docs/) und
[OpenAPI-Spezifikation](https://api.brightsky.dev/openapi.json) beschreiben
eine offene API über DWD-Daten. Die öffentliche Instanz benötigt laut
Dokumentation keinen API-Key und ist kostenlos nutzbar; die DWD-
Nutzungsbedingungen gelten für die Daten weiter. Ein belastbares, fixes
öffentliches Request-Limit wurde in den ausgewerteten Dokumenten nicht
gefunden. Daher konservativ pollen und die aktuelle Betreiberregel vor
Freigabe erfragen.

Dokumentierte Funktionen umfassen Stationsbeobachtungen, Wetterwerte für
einen Zeitraum sowie Warnungen (`/alerts`). Für Stationsbeobachtungen sollen
Koordinaten oder Stations-IDs verwendet werden; die API-Dokumentation nennt
für SYNOP-Beobachtungen einen begrenzten Rückblick von rund 30 Stunden.
Forecasts basieren auf DWD-Vorhersageprodukten/MOSMIX; Zeitraum,
Variablenabdeckung, Vorhersagealter und Updatefrequenz müssen für die jeweils
verwendeten Endpunkte und Standorte live belegt werden. Eine API-Antwort von
Bright Sky ist nicht mit einem dauerhaften Verfügbarkeits- oder
SLA-Versprechen gleichzusetzen.

Bright Sky verwendet DWD-Daten und ist daher keine unabhängige
meteorologische Zweitquelle. Es gibt keinen automatischen Failover: Der
Nutzer muss die Quelle ausdrücklich auswählen. Datenabruf über Bright Sky
übermittelt Ortsangaben an diesen Dienst; lokale Koordinaten dürfen nicht
ohne das lokale Wetter-Opt-in übertragen werden.

## Warnungen

Die DWD-Warnübersicht dokumentiert die Warnstufen 1 bis 4 (amtliche Warnung,
markante Warnung, Unwetterwarnung, Warnung vor extremem Unwetter) und
zusätzliche Vorabinformationen. Das sind offizielle Gefahrenwarnungen, keine
vollständige Wettervorhersage. Eine DWD-Warnung gilt räumlich für ihre
Warngebiete und Zeiträume. „Keine Warnung“ darf nur für eine erfolgreich
abgefragte und abgedeckte Region angezeigt werden; API-Fehler, fehlende
Abdeckung und leere Antwort müssen davon unterscheidbar bleiben. CAP-
Warngebietsschlüssel zu Home-Assistant-Land/Region und die genaue
Bright-Sky-Abbildung der Warnstufe sind vor Umsetzung zu testen.

Der Auftrag verlangt Warnstufen 1–4 nach DWD. Vor einem Sensor ist festzulegen,
ob mehrere aktive Warnungen als höchste Stufe, pro Ereignis oder pro
Warngebiet ausgegeben werden. Vorwarnungen dürfen nicht als Stufe 1
umetikettiert werden.

## Standortmodell und Konfigurationsfluss

„Globales Wetter für das gewählte Land“ ist noch kein berechenbarer
Datenvertrag: Ein Land kann mehrere Klimazonen und Warngebiete umfassen;
Temperatur/Wind sind keine skalaren Landeswerte. DWD MOSMIX kann
Stationsprognosen auch außerhalb Deutschlands enthalten, aber das belegt
weder ein passendes Länderaggregat noch flächendeckende aktuelle Messungen
oder Wetterwarnungen weltweit. Bright Sky ist DWD-basiert und löst diese
Länderabdeckung nicht. Ein „Länderwert“ kann erst nach Auswahl eines
repräsentativen Ortes/einer Hauptstadt oder einer ausdrücklich definierten
Aggregation umgesetzt werden.

Vorgeschlagene Config-Flow-Optionen, ohne bestehende Einträge zu ändern:

1. `global_weather_enabled` (Opt-in) plus Land und ein fachlich definierter
   Referenzort/Stationsmodell. Ein Länder-Durchschnitt wird nicht still
   angenommen.
2. `local_weather_enabled` (separates Opt-in). Bei aktivierter lokaler
   Abfrage Standort aus Home Assistant nur nach transparenter Zustimmung
   verwenden; bei Bright Sky wird die Anfrage an einen externen Dienst
   übermittelt.
3. Quelle ausdrücklich wählen: DWD direkt oder Bright Sky. Kein
   automatischer Quellenwechsel. Schlüssel sind laut den geprüften
   Dokumenten nicht erforderlich.
4. Opt-ins und Quellenauswahl später in den Integrationsoptionen ändern und
   deaktivieren können. Standortänderungen müssen die lokale Anfrage
   aktualisieren; keine Koordinaten in Diagnoseausgaben protokollieren.

## Status

**Teilweise implementierbar für explizite DWD-Stationen innerhalb
verifizierter Produktabdeckung.** Eine generische Länder-Wetterentität,
weltweite Warnungen und ein nationaler Einzelwert sind **nicht
implementierbar**, bis Definition und Abdeckung geklärt sind. Wetter-
Dashboard muss den Ort/das Warngebiet sowie Quelle, Mess-/Forecastzeit,
Abrufzeit, Alter und Nichtverfügbarkeit sichtbar unterscheiden.

## Quellen

- [DWD Open Data](https://www.dwd.de/DE/leistungen/opendata/opendata.html)
- [DWD Open-Data-Hilfe](https://www.dwd.de/DE/leistungen/opendata/hilfe.html)
- [DWD Warnstufen](https://www.dwd.de/DE/wetter/warnungen_aktuell/kriterien/warnstufen.html)
- [DWD Warnkriterien](https://www.wettergefahren.de/warnungen/wetterwarnkriterien.html)
- [Bright Sky API-Dokumentation](https://brightsky.dev/docs/)
- [Bright Sky OpenAPI](https://api.brightsky.dev/openapi.json)
- [DWD MOSMIX / aktuelle Stationsdaten / CAP-Verzeichnisse](https://opendata.dwd.de/)
- Ergänzende Produktübersicht, nicht DWD-Vertrag: [wetterdienst DWD-Provider-Dokumentation](https://wetterdienst.readthedocs.io/en/latest/data/provider/dwd/index.html)

## Technischer Umsetzungsstand

Bright Sky ist für lokales Wetter nach explizitem Opt-in und expliziter
Quellenauswahl fixturebasiert angeschlossen. Der Adapter liest aktuelle
Beobachtungen und Alerts aus `/current_weather` und `/alerts`; Koordinaten
aus der HA-Konfiguration werden bei dieser Option an Bright Sky gesendet.
Temperatur, Niederschlag, Wind, Windrichtung, Bewölkung, Condition,
Warnungszahl und eine ausdrücklich gelieferte Warnstufe werden ausgegeben.
Fehlende Felder bleiben unbekannt, Beobachtungen über 90 Minuten oder in der
Zukunft werden nicht als aktuell ausgegeben. Ein Severity-Text wird nicht
auf eine DWD-Stufe umgedeutet; Solarstrahlung wird nicht geschätzt.

Dieser Implementierungsstand ist kein Live-, Lizenz- oder
Warnungssemantiknachweis. DWD-direkte Abfragen, landesweite Warnungen und
produktives Global Energy Weather besitzen weiterhin keinen aktiven Adapter.
Wird DWD direkt gewählt, erfolgen derzeit keine lokalen Wetterabrufe; Bright
Sky ist kein automatischer Fallback. Das Config-Flow-Label weist auf die
Opt-in-Standortübertragung hin.
