# Feature-Gap-Analyse

**Stand:** 15. Dezember 2026

**Grundlage:** `main` nach dem Merge der optionalen ENTSO-E-Stromflüsse und
der Entwurfs-Branch von [PR #12](https://github.com/northpower25/ha-powergrid-live/pull/12).
Der EE-Anteil an der Last ist zum Prüfzeitpunkt nur in diesem offenen PR
enthalten, noch nicht in `main`. Zukunftsziele und die folgenden Vorschläge
sind keine Implementierungs- oder Releasezusage.

## Aktueller Stand

Energy-Charts liefert Frequenz, öffentliche Erzeugung, Last und
Day-Ahead-Preise. Preisanalyse, Diagnose und ein eigenes Sidebar-Panel sind
implementiert. Der Fossilanteil ist eine Untergrenze der **Erzeugung**.
Die separate Anbieterreihe `renewable_share_of_load` wird in PR #12 als
`sensor.stromnetz_live_renewables_share_load` angezeigt; ihre Bilanzgrenzen
sind nicht vollständig dokumentiert. Sie ist kein Haushaltsstrommix.

Optional sind ENTSO-E-A11-Stromflüsse mit persönlichem Token, Länderwerten,
Gesamt- und Nettoflüssen, Importabhängigkeit und Dashboard verfügbar. Das
Live-Antwortschema, die Gebietsabdeckung und die Rechte für A11 sind noch
nicht bestätigt. Eine vollständige Summe benötigt gemeinsame Daten für alle
abgefragten Grenzen; die Importabhängigkeit benötigt zusätzlich einen
zeitgleichen, positiven Lastwert.

## Fehlende Funktionen und Voraussetzungen

| Bereich | Offen |
|---|---|
| **Prognosen** | Wind-, Solar- und EE-Prognosen samt Ansicht fehlen. Antwortvertrag, Reihen, Einheiten, räumlicher Bezug, Prognosezeit und Rechte müssen vor der Aktivierung geprüft werden. Der Nutzer hat entschieden, für das gewünschte Zeitfenster die vorhandene günstigste 3-Stunden-**Preisanalyse** zu verwenden; sie ist weder eine EE-Prognose noch ein Haushaltsendpreis. |
| **Wetter und Warnungen** | Wetterdaten, Warnungen, Warnstufe, Anzahl und Ansicht fehlen. Nutzerentscheidung: HA-Standortkoordinaten dürfen nach ausdrücklichem Opt-in und Hinweis an den Wetterdienst übertragen werden. Anbieter, Warngebietsbezug, Lizenz, Datenschutz und Datenvertrag sind noch zu prüfen. |
| **Nachhaltigkeit** | CO₂-Intensität sowie fossile, Kohle- und Gasabhängigkeit am Verbrauch fehlen. Der vorhandene fossile Erzeugungsanteil ist dafür kein Ersatz. Der Eco Score bleibt auf Nutzerentscheidung bis zur fachlichen Definition ausgesetzt; Quelle, Bilanzgrenzen, Normalisierung und Umgang mit fehlenden Eingängen sind offen. |
| **Gasspeicher** | Füllstand, Änderung zum Vortag, Trend, Speichermenge, Aktualisierungszeit und Ansicht fehlen. Für GIE AGSI+ sind Zugang, Rechte, Einheiten, Veröffentlichung und Vergleichssemantik zu prüfen. Eine spätere Token-Einrichtung muss auch nachträgliche Änderungen ermöglichen und die Registrierung erklären. |
| **Energiemärkte** | Brent-, WTI- und Gaspreissensoren und Ansicht fehlen. Der Nutzer wünscht für Gas das europäische TTF, nicht Henry Hub. Anbieter, Lizenz, Kontrakt bzw. Preisart, Währung, Einheit und Verzug sind vor Umsetzung zu klären. |
| **Preis-Fallback** | Ein automatischer SMARD-Fallback ist vom Nutzer gewünscht, aber noch nicht implementiert. Zuerst müssen maschineller Zugang, aktuelle Rechte für Großhandelspreise, Gebotszone und Intervallsemantik geprüft werden. Bei Quellenwechsel sind Quelle und Datenstand sichtbar zu machen; keine stillschweigende Gleichsetzung. Die auf der Roadmap aufgeführten alternativen Preis-Entity-Namen sind keine vorhandenen Aliase. |
| **Dashboard und Herkunft** | Ansichten für Prognosen, Wetter, Nachhaltigkeit und Gasspeicher sowie eine durchgängige Anzeige von Quelle und Aktualität für alle Daten fehlen. Die Stromflussansicht ist dagegen bereits vorhanden. Für bestehende Preisanalyse-Eingaben ist der vollständige Nachweis laut README nicht in allen Fällen möglich. |

## Konkrete Umsetzungsvorschläge

Die folgenden Intervalle, Namen und Schwellwerte sind **Vorschläge**, keine
Anbieterzusicherungen. Recherche über indexierte Originaldokumentation vom
15. Dezember 2026; direkte Live-Anfragen waren in dieser Umgebung nicht
möglich. Vor Freigabe Ergebnisse mit Datum, API-Version, Tarif, Rechteumfang
und bereinigten Antwortbeispielen dokumentieren. Zugangsdaten nicht in
Tickets, Fixtures, Logs, Screenshots oder URLs veröffentlichen.

### 1. Wind-, Solar- und EE-Prognosen

1. **Quelle:** Den bestehenden Energy-Charts-Client um
   `/v2/public_power_forecast` erweitern. Für `country=de` getrennt
   `production_type=wind` und `production_type=solar` mit
   `forecast_type=current` prüfen. Der
   [API-Katalog](https://api.energy-charts.info/) beschreibt Prognoseleistung
   in MW; Parameter und tatsächlich gelieferte Reihen im
   [Endpunkt-Schema](https://skmtc.dev/energy-charts/apis/energy-charts-api/docs/v2/public_power_forecast/get)
   sowie per Live-Antwort bestätigen. `wind` nicht zusätzlich mit seinen
   Unterreihen addieren.
2. **Modell:** Je Reihe Quellgebiet, Einheit, Auflösung, Prognose-Ausgabezeit
   *falls vorhanden*, Abrufzeit, Zielintervall und Werte übernehmen. Eine
   Antwort-Generierungszeit nicht als gesicherte ursprüngliche
   Prognose-Ausgabezeit ausgeben. Geplante Sensoren:
   `forecast_wind`, `forecast_solar` und – nur bei verifizierter vollständiger
   Anbieterreihe – `forecast_renewables`. Andernfalls höchstens eine
   ausdrücklich als Wind-plus-Solar bezeichnete Summe synchroner Intervalle
   anzeigen; Biomasse und Wasser nicht stillschweigend dazurechnen.
3. **Betrieb und Anzeige:** Eigener Fehler-/Frischezustand, beispielsweise
   30-minütiger Abruf nach Prüfung des Limits und des Veröffentlichungsrhythmus;
   vorhandene Client-Sperren und `Retry-After` beachten. Datenlücken nicht
   auffüllen, Prognosen nicht als Istwerte darstellen. Dashboard mit Zeitpunkt,
   Quelle und Prognosehorizont ergänzen. Das vorhandene günstigste
   Drei-Stunden-**Preisfenster** bleibt unabhängig davon und wird nicht
   „grün“ genannt.
4. **Abnahme:** Live-Schema, Lizenz und Attribution je Reihe prüfen. Tests für
   Nullwerte, fehlende Reihen, unterschiedliche Zielintervalle, Zeitzonen und
   Sommerzeit, veraltete Prognosen, Providerfehler und Ausfall nur einer Reihe.
   Mehrere Abfragen desselben Endpunkts können durch die bestehende
   Endpunktsperre Updates verzögern; Abrufbudget und HA-Startzeit messen.

### 2. Wetter und Warnungen

1. **Quelle:** Als ersten, separat freizugebenden Kandidaten
   [Bright Sky](https://brightsky.dev/docs/) mit `/current_weather` und
   `/alerts` prüfen. Der öffentliche Dienst benötigt laut
   [OpenAPI](https://api.brightsky.dev/openapi.json) keinen API-Schlüssel,
   vermittelt DWD-Daten und unterliegt deren Bedingungen. Er ist ein
   zusätzlicher Dienstleister, kein direkter DWD-Zugriff. Alternativ die
   bestehende [HA-DWD-Warnungsintegration](https://www.home-assistant.io/integrations/dwd_weather_warnings/)
   als ausdrücklich ausgewählte Datenquelle untersuchen, ohne ihre internen
   Schnittstellen als stabil vorauszusetzen.
2. **Setup/Optionen:** `weather_enabled` standardmäßig aus; vor Aktivierung
   anzeigen, dass HA-Standortkoordinaten an Bright Sky übermittelt werden.
   Zustimmung und spätere Deaktivierung über Config-/Options-Flow; Link zu
   Anbieter, Datenbedingungen und Datenschutz ergänzen. Bei Deaktivierung keine
   weiteren Anfragen. Tokenfeld nur einführen, falls der ausgewählte Dienst
   tatsächlich eines benötigt.
3. **Entitäten:** Zunächst Temperatur und Wetterzustand sowie Anzahl und
   höchste Schwere aktiver Warnungen, jeweils mit Quellen-, Stations- bzw.
   Warngebiets- und Zeitangaben. Leere, erfolgreiche Warnungsantwort bedeutet
   null aktive Warnungen; Fehler, unbekannte Gebietszuordnung oder veralteter
   Datenstand bedeuten `unavailable`, nicht Entwarnung. Vorwarnungen und
   aktive Warnungen getrennt behandeln; Schweregrade erst nach belegtem Mapping
   darstellen.
4. **Betrieb/Abnahme:** Als Ausgangspunkt 15 Minuten zwischen Abrufen
   vorschlagen, Limits und Warnverzug vor Freigabe prüfen. Tests für Opt-in,
   Koordinatenänderung, ungültigen Standort, leere Warnliste, Mehrfachwarnung,
   Beginn/Ende, abgelaufene Daten, HTTP-Fehler und deaktivierte Quelle.
   Keine Warnungen als Sicherheitsgarantie ausgeben. Ein automatischer
   DWD/Bright-Sky-Fallback bleibt aus, bis Warngebiet, Zeiten und Schweregrade
   beider Wege fachlich gleichwertig belegt sind.

### 3. Gasspeicher

1. **Quelle und Zugang:** [GIE AGSI](https://agsi.gie.eu/) als optionalen
   Adapter vorsehen. Nach Registrierung persönlichen API-Schlüssel über den
   `x-key`-Header verwenden, nicht in der URL. Das
   [GIE-API-Handbuch](https://www.gie.eu/transparency-platform/GIE_API_documentation_v013.pdf)
   beschreibt Registrierung, Zugriff und Quellenhinweis. Vor Veröffentlichung
   aktuelle Bedingungen und erforderliche Attribution „GIE AGSI“ bestätigen.
2. **Setup/Optionen:** Opt-in, Passwortfeld und Registrierungslink; Wechsel
   und Deaktivierung später ermöglichen. Leeres Feld behält einen vorhandenen
   Schlüssel nur bei aktivierter Quelle, Deaktivierung entfernt ihn. Darauf
   hinweisen, dass HA-Optionsspeicher nicht zusätzlich verschlüsselt ist.
   Diagnose und Fehlerausgaben dürfen Schlüssel und rohe Antworten nicht
   enthalten.
3. **Datenvertrag:** Für Deutschland die letzten mindestens zwei Gastage
   laden; `gasDayStart`, `full` (%), `gasInStorage` (TWh) und ggf.
   `workingGasVolume` (TWh) nach Prüfung der Antwort übernehmen. Für
   `gas_storage_change_24h` ausdrücklich **Prozentpunkte**
   `full(letzter gemeldeter Gastag) - full(dessen Vortag)` verwenden, nur bei
   zwei aufeinanderfolgenden Gastagen; Trend aus diesem Unterschied ableiten.
   Die Wertbezeichnung muss den Vergleich der gemeldeten Tagesstände klar
   machen und darf keine Echtzeit-24-Stunden-Messung suggerieren. Fehlende Werte,
   einschließlich `-`, niemals als null interpretieren. Die Anzeige nennt den
   Gastag und Abrufzeitpunkt; sie suggeriert keine Echtzeitdaten.
4. **Betrieb/Abnahme:** Beispielsweise stündlich mit separatem Coordinator
   abrufen, nach Bestätigung von Veröffentlichung, Verzögerung und Limits.
   Tests für fehlenden Vortag, Revision, ungültigen Schlüssel einschließlich
   fehlerhafter Antwort mit HTTP 200, leere Daten, falsches Land, Ausfall,
   Frische und Token-Redaktion. Live-Test mit persönlichem Schlüssel und
   bereinigtem Beispiel ist Voraussetzung für die Freigabe.

### 4. Marktpreise Brent, WTI und TTF

1. **Quellenkandidat:** [OilPriceAPI](https://docs.oilpriceapi.com/) bietet
   laut Dokumentation `BRENT_CRUDE_USD`, `WTI_USD` und einen separaten
   [TTF-Futures-Endpunkt](https://docs.oilpriceapi.com/api-reference/futures/ttf-gas).
   TTF ist laut Dokumentation nicht generell im kostenlosen Tarif enthalten;
   Brent und WTI lassen sich laut Anbieter als Mehrfachabfrage bündeln.
   Konditionen können sich ändern; Account, Kosten und Zugriff vor Auswahl
   prüfen. Henry Hub ist **kein** Ersatz für das gewünschte europäische TTF.
2. **Vor Aktivierung:** Für private HA-Anzeige und gegebenenfalls gemeinsame
   Dashboard-Nutzung Nutzungsrechte des konkreten Tarifs und der
   ursprünglichen Börsendaten prüfen; die
   [Anbieterbedingungen](https://www.oilpriceapi.com/terms) unterscheiden
   ausdrücklich Datenzugang von Rechten zur Weitergabe/öffentlichen Anzeige.
   Bei ungeklärtem oder unzulässigem Nutzungsrecht keine Anbindung aktivieren.
3. **Setup/Modell:** Optionaler API-Schlüssel per Passwortfeld mit
   Registrierungs-, Tarif- und Bedingungslink; nachträglicher Wechsel und
   Löschung wie bei AGSI. Je Sensor Preisart, Börse/Quelle, Kontraktmonat,
   Währung, Einheit, Quellzeit und Abrufzeit anzeigen. Für TTF eine konkrete
   Kontraktregel, etwa den nächstfälligen handelbaren Monatskontrakt, und
   dessen Wechsel festlegen; keine kontinuierliche Reihe als Spotpreis
   ausgeben. Einheit und Zeitzone aus der echten Antwort verifizieren, keine
   stillschweigende Umrechnung oder Mischung von USD und EUR.
4. **Betrieb/Abnahme:** Separater Coordinator, Rate-Limits, Handelszeiten,
   Wochenenden und markierte verzögerte bzw. synthetische Daten beachten.
   Beispielsweise drei Einzelabrufe alle 5 Minuten wären 864 Anfragen pro Tag
   und überschreiten damit den dokumentierten kostenlosen Tarif von 50/Tag.
   Stattdessen Abrufplan je Tarif, Bündelung und Cache festlegen. Tests für
   402/403/429, Vertragswechsel, veraltete Daten, fehlende Einheit und
   Token-Redaktion; keine Kauf-/Verkaufsempfehlung.

### 5. Automatischer SMARD-Preisfallback

1. **Rechte und Zugang zuerst:** Die
   [SMARD-Datennutzung](https://www.smard.de/home/datennutzung) nennt CC BY
   4.0 und die Attribution „Bundesnetzagentur | SMARD.de“, weist aber auch
   auf die laufende Prüfung der Großhandelspreis-Lizenzierung hin. Eine
   ausdrückliche Prüfung genau dieser Preisreihe und ihrer vorgesehenen
   Nutzung bleibt erforderlich. Die drittseitig dokumentierte
   [Chart-Data-Schnittstelle](https://github.com/bundesAPI/smard-api) ist
   kein offizielles API-Stabilitätsversprechen.
2. **Datenvertrag prüfen:** Kandidat ist laut
   [Drittdokumentation](https://maschinenlesbar.org/smard-cli/usage/)
   Filter `4169`, Region `DE-LU`, Auflösung `quarterhour`. Live prüfen:
   Gebotszone, Preisart, EUR/MWh, Zeitstempel in Millisekunden,
   Intervallbeginn, 15-Minuten-Auflösung, Sommerzeit, Revisions- und
   Lizenzverhalten sowie Abruf heute/morgen. Stündliche Mittelwerte dürfen
   nicht als Viertelstundenwerte ausgegeben werden.
3. **Zustandsautomat:** Fallback nach Rechteprüfung in Setup/Optionen
   ausdrücklich aktivierbar machen, inklusive Quellen- und Rechtshinweis.
   Standard Energy-Charts; nur nach einem fehlgeschlagenen oder unbrauchbaren
   Preisabruf und nur bei freigegebenem, gültigem SMARD-Datensatz automatisch
   umschalten. Pro Aktualisierung **einen** validierten Quell-Snapshot für
   Sensoren, Analyse und WebSocket verwenden, keine Intervalle
   unterschiedlicher Quellen still mischen. Der Snapshot darf Lücken enthalten;
   davon abhängige Analysen müssen diese selbst berücksichtigen.
   Vorschlag für Rückwechsel: zwei aufeinanderfolgende erfolgreiche und für
   das aktuelle Intervall gültige Energy-Charts-Abrufe. Dabei Quellwechsel,
   Mess-/Intervallzeit, Abrufzeit, Lizenz und letzten Fehler sichtbar machen.
   Fehlen bei beiden Quellen gültige Werte, `unavailable`; fehlende Intervalle
   bleiben Lücken. Ein Token ist nach derzeitiger Drittbeschreibung nicht
   vorgesehen.
4. **Tests:** Ausfall, Timeout, 429/Backoff, veraltete und lückenhafte Reihen,
   negative Preise, Zeitumstellung, unvollständiger Folgetag, Rückwechsel,
   abweichende Einheiten/Regionen und Quellwechsel während einer laufenden
   Analyse. Abruf nur bei Fallback-Bedarf, um Last und Limits zu begrenzen.
   `PriceData.from_response` prüft derzeit die Energy-Charts-Antwort und
   erwartet einen Lizenztext mit `CC BY 4.0`. Daher einen gemeinsamen
   normalisierten Preisvertrag mit getrennten Quelladaptern schaffen,
   **ohne Abschwächung** der quellspezifischen Rechteprüfung schaffen.

### 6. CO₂, Abhängigkeiten und ausgesetzter Eco Score

- Für CO₂ als **separaten optionalen Kandidaten** die
  [Electricity-Maps-API](https://app.electricitymaps.com/docs) prüfen:
  `carbon-intensity/actuals/latest`, Zone Deutschland, Einheit,
  Bilanzgrenze und Verbrauchs-/Erzeugungsperspektive. Token, verfügbare
  Tarife, Namensnennung und Nutzungsrechte müssen vor Auswahl bestätigt
  werden. Setup mit Einwilligung, Tokenverwaltung und Links wie oben; keine
  nicht belegte Gleichsetzung von Lifecycle- und direkten Emissionen.
- Für Gas-/Kohle-/Fossil**abhängigkeit am Verbrauch** zunächst eine Quelle
  mit passender Verbrauchsbilanz einschließlich Importstrom suchen und
  validieren. Die vorhandenen deutschen Erzeugungsanteile sind kein Ersatz.
  Eingaben nur bei kompatibler Region und Zeitauflösung zusammenführen.
- Der Eco Score bleibt vereinbarungsgemäß **ausgesetzt**. Vor späterer
  Freigabe sind Referenzwerte, Normalisierung, vollständige Formel,
  Datenkompatibilität, fehlende Werte und Rundung gesondert festzulegen.
  Die Roadmap-Gewichte allein sind keine ausreichende Definition.

### 7. Reihenfolge und gemeinsame Abnahme

1. Zunächst Datenverträge und Rechte für jede Quelle dokumentieren; danach
   Prognosen und optional Wetter getrennt implementieren. Anschließend AGSI,
   Marktpreise und den SMARD-Fallback jeweils als eigenständige Änderung mit
   ihrem Einrichtungsflow umsetzen. CO₂ und Abhängigkeiten nur nach
   erfolgreicher fachlicher Prüfung ergänzen.
2. Je Phase Adapter, isolierten Fehlerstatus, Sensoren, Opt-in/Tokenverwaltung,
   Dashboard und Diagnosen gemeinsam liefern. Quelle, Datenzeit, Abrufzeit,
   Einheit und Verfügbarkeit je Wert zeigen; `confidence` unbekannt lassen,
   solange keine Qualitätsmetrik definiert ist. Unveränderte Entity-IDs und
   bestehende Automationen beibehalten.
3. Neben Fixture- und Fehlerfalltests auf einer unterstützten HA-Version
   Installation, Neustart, Optionsänderung, Deaktivierung, Recorder-Last und
   mobile Ansicht prüfen. Je Anbieter API-Limit, zusätzlicher Speicher- und
   Netzwerkbedarf sowie ein bereinigtes Live-Beispiel festhalten.

## Freigabe und Betriebsgrenzen

- Die Roadmap markiert Prüfungen für Energy-Charts, HA/HACS und mobile
  Darstellung als erledigt; andere Dokumente beschreiben sie weiterhin als
  nicht nachgewiesen. Konkrete Versionen, Ergebnisse und Quellenbelege sind
  konsistent nachzutragen, bevor daraus eine vollständige Release-Freigabe
  abgeleitet wird.
- Zusätzliche Quellen erhöhen Abruflast und Wartungsaufwand. ENTSO-E verursacht
  bei Opt-in bis zu 20 Anfragen je Fünf-Minuten-Zyklus. Dashboard-Verläufe
  nutzen HA Recorder/WebSocket und erzeugen keine zusätzlichen Anbieter-Polls.
- Die aktuelle Lastreihe wurde mit ausdrücklich akzeptierter Unsicherheit zur
  Bilanzdefinition übernommen. Fehlende Daten dürfen nicht als Null, Prognose
  oder aktuelle Messung ausgegeben werden.
- Das Projekt gibt keine Handlungsempfehlungen für Energiemärkte und schaltet
  keine Geräte automatisch. Das Panel ist kein Lovelace-Storage-Dashboard mit
  nativem Editor.

Details: [Roadmap](ROADMAP.md), [Energy-Charts](docs/ENERGY_CHARTS.md),
[ENTSO-E](docs/ENTSOE_PHYSICAL_FLOWS.md),
[Projektentscheidungen](docs/DECISIONS.md) und
[Dashboard-Implementierung](docs/DASHBOARD_IMPLEMENTATION.md).
