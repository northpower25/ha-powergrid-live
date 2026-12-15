# Energy-Charts-Datenanbindung

## Grundlage und Betriebsgrenzen

Die Implementierung orientiert sich an der vom Auftraggeber am 14. Dezember 2026 bereitgestellten Energy-Charts-OpenAPI-Spezifikation 2.0. Diese Spezifikation ist die verifizierte Grundlage dieses Adapterstands; ein Live-Abruf war aus der Entwicklungsumgebung wegen DNS-Auflösung nicht möglich. Die Beispieldateien unter `tests/sample_responses/` sind deshalb repräsentative, bereinigte v2-Antworten, keine live gespeicherten Messreihen.

API-Basis: `https://api.energy-charts.info`. Es werden ausschließlich die v2-Endpunkte verwendet; weder Website-Interna noch Scraping oder eine zweite Datenquelle werden angesprochen.

### Live-Prüfstand

Am 14. Dezember 2026 wurden die drei verwendeten v2-Endpunkte angefragt:
`/v2/frequency`, `/v2/public_power` und `/v2/price` (Gebotszone `DE-LU`).
Keiner der Abrufe erreichte den Server: Die DNS-Auflösung von
`api.energy-charts.info` schlug fehl (`curl: (6) Could not resolve host`).
Daher wurden bei dieser Prüfung weder HTTP-Status noch Live-Daten, Aktualität,
Lizenzfelder oder tatsächlich gelieferte Intervalle/Serien beobachtet. Die
folgenden Verträge und Quellenangaben beschreiben die bereitgestellte
OpenAPI-Spezifikation, nicht einen erfolgreichen Live-Nachweis. Vor der
Release-Freigabe müssen die Abrufe in einer Umgebung mit funktionierendem DNS
wiederholt und die tatsächlichen Antworten einschließlich Lizenz/Attribution,
Datenalter, Intervall und Reihenabdeckung dokumentiert werden.

- Rate-Limits gelten laut Spezifikation je öffentlicher Client-IP **und je Endpunkt**. Standard: 2 Anfragen pro Minute, Burst 4; Grenzwerte können dynamisch sinken. HTTP 429 liefert `Retry-After`. Der Client hält mindestens 31 Sekunden Abstand je Endpunkt, respektiert `Retry-After`, versucht bei temporären Fehlern begrenzt erneut und begrenzt die Laufzeit je HTTP-Versuch auf 20 Sekunden. HA aktualisiert den Coordinator alle fünf Minuten. Mehrere Installationen hinter derselben NAT-Adresse teilen möglicherweise Limits.
- Alle Antwortzeitstempel sind ISO-8601 mit explizitem Offset und bezeichnen den Beginn des jeweiligen Intervalls. `generated_at` kennzeichnet die Antworterzeugung, nicht zwingend den Messzeitpunkt. `available_from`/`available_until` kennzeichnen verfügbare Daten. Zeitstempel müssen offset-aware sein; unbekannte Zeitzonen, unsortierte oder doppelte Zeilen und nicht endliche Zahlen werden abgelehnt.
- `null` ist eine Datenlücke und wird nicht in null Watt/Hertz/Euro umgewandelt. Vollständig leere Antworten sind ein strukturierter Fehler. Null und negative **Messwerte** bleiben gültige Werte, soweit die Kennzahl sie zulässt.
- Jede v2-Antwort führt `deprecated`. Der Adapter lehnt einen als stillgelegt markierten Endpunkt ab, statt veraltete Verträge unbemerkt weiterzuverwenden.
- Preiszugriffe sind fest auf die Gebotszone `DE-LU` beschränkt und werden nur akzeptiert, wenn die API-Antwort `CC BY 4.0` ausweist. Bei dieser Zone nennt die Spezifikation als Attribution `Bundesnetzagentur | SMARD.de`; allgemeine Energy-Charts-Reihen werden `Energy-Charts.info` zugeordnet. Antworten mit abweichender oder fehlender Preis-Lizenz setzen den Preisstatus auf Fehler; andere Bereiche können weiter aktualisieren.

## Endpunkte und Antwortverträge

Alle Aufrufe sind GET mit Query-Parametern; kein API-Schlüssel ist im OpenAPI-Vertrag für diese Operationen vorgesehen. Abfrageintervalle sind bei jedem Update begrenzt.

| Bereich | Tatsächlich verwendeter Endpunkt und Parameter | Antwort und Verarbeitung |
|---|---|---|
| Netzfrequenz | `/v2/frequency?region=DE-Freiburg&start=<ISO-8601>&end=<ISO-8601>`; letzter Fünf-Minuten-Zeitraum. | Einheit Hz, ISE-Messung in Freiburg, kontinentaleuropäische Regelzone; 1-s-Auflösung, laut Vertrag maximal drei angefragte Tage. V2-Time-Series-Envelope, eine beschriebene Frequenzreihe, Datenpunkte `{timestamp, values}`. Messort ist keine individuelle lokale Netzfrequenz. |
| Erzeugung | `/v2/public_power?country=de&start=<Vortag lokal>&end=<heutiges lokales Datum>`. | Öffentlich ausgewiesene Nettoerzeugung in MW, nach dynamisch gelieferten Produktionsreihen. V2-Time-Series-Envelope. Reihen werden anhand ihrer stabilen `series[].id` erhalten; Kategorienamen oder Einheiten werden nicht geraten. |
| Last | `/v2/public_power` liefert aktuell die Reihe `load`; die vollständige Bilanzdefinition ist im bereitgestellten Vertrag nicht spezifiziert. | Die Reihe wird bei Vorhandensein separat validiert und als `LoadData` bereitgestellt. Die [Projektentscheidung](DECISIONS.md) akzeptiert diese Einschränkung für das MVP. `/v2/public_power_forecast` wird nicht als Ist-Last verwendet. |
| Day-Ahead-Preis | `/v2/price?bzn=DE-LU&start=<heutiges lokales Datum>&end=<morgiges lokales Datum>`. | Einheit `EUR / MWh`, Zeitzone laut Antwort, üblicherweise Viertelstundenwerte. Aus sortierten Preisintervallen werden anhand von „jetzt“ der aktuelle und nächstfolgende verfügbare Intervallbeginn ausgewählt. `license` muss CC BY 4.0 nennen. Börsenpreis ist kein Haushaltsendpreis. |

Die v2-Preisdokumentation nennt zusätzlich `/v2/price_current` und `/v2/price_next_day`. Für die MVP-Entität „nächstes Preisintervall“ wird stattdessen `/v2/price` mit aktuellem und folgendem lokalen Tag verwendet: Die Tageskurve enthält unmittelbar folgende Intervalle und deckt den Tageswechsel ab. `/v2/price_next_day` bedeutet die vollständige Lieferung für morgen und ist nicht gleichbedeutend mit dem unmittelbar nächsten Viertelstundenintervall.

### V2-Envelope

Gemeinsame Antwortform:

```json
{
  "schema_version": "2.0",
  "endpoint": "public_power",
  "country": "de",
  "bidding_zone": null,
  "timezone": "Europe/Berlin",
  "resolution": "PT15M",
  "interval_minutes": 15,
  "unit": "MW",
  "generated_at": "2026-12-13T21:40:00+01:00",
  "available_from": "2026-12-13T21:00:00+01:00",
  "available_until": "2026-12-13T21:30:00+01:00",
  "series": [{"id": "wind_onshore", "name": "Wind onshore"}],
  "data": [
    {
      "timestamp": "2026-12-13T21:30:00+01:00",
      "values": {"wind_onshore": 8510.0}
    }
  ],
  "attributes": {},
  "license": "CC BY 4.0, attribution: Energy-Charts.info",
  "deprecated": false
}
```

In Preisen heißt die Reihe beispielsweise `day_ahead_price`; sie trägt eine Preis-Lizenz und Einheit `EUR / MWh`. Bei Frequenz liegt die Zeitachse laut Vertrag in UTC und die Reihe in Hz. `series[].unit` kann die Standard-`unit` überschreiben. Ein `values`-Eintrag darf JSON-Zahl oder `null` sein. Erzeugungsreihen und `load` werden getrennt gespeichert; Hilfs- und Prozentreihen nicht als Erzeugung gezählt. `series[].name` dient der Beschreibung und nicht als unstabiler Schlüssel.

## Datenmodelle

| Modell | Inhalt |
|---|---|
| `DataPoint` | Offset-aware Intervallbeginn und endliche numerische Beobachtung. |
| `SourceInfo` | Anbieter, verwendeter API-Pfad, Abrufzeit, Attribution und zurückgemeldete Lizenz, sofern vorhanden. |
| `FrequencyData` | Messregion, Hz, Antwortzeitzone, `generated_at`, geordnete Frequenzpunkte und Herkunft. |
| `GenerationData` | Land, MW, Auflösung, Zeitzone, Zeitreihen nach stabiler API-Reihen-ID und Herkunft. |
| `LoadData` | Validierte `load`-Reihe mit Zeitstempeln, Land, Einheit und Herkunft. Bei fehlender oder fehlerhafter Reihe bleibt der letzte gültige Wert erhalten und der Laststatus meldet den Fehler. |
| `PriceData` | DE-LU, `EUR / MWh`, Intervallauflösung, `generated_at`, aktuell/nächstes verfügbares Intervall, Lizenz und Herkunft. |
| `EnergyChartsData` | Coordinator-Ergebnis mit Frequenz, Erzeugung, `load: LoadData \| None` und Preisen. |

Validierung verlangt den v2-Vertrag, erwarteten Pfad und nicht deprecated Status, Metadaten, gültige IANA-Zeitzone, eindeutig steigende Zeitstempel, bekannte Series-IDs, passende Einheiten sowie endliche Zahlen. Preise erfordern DE-LU, eine positive Intervalllänge und eine von der Antwort ausgewiesene CC-BY-4.0-Lizenz. Fehler enthalten Pfad, Feld und Grund; HTTP-Fehler enthalten Status, bei 429 zusätzlich Retry-After. Rohdaten, Tokens und komplette Antwortkörper werden nicht protokolliert.

## Abbildung auf das MVP-Entitätenmodell

Die Sensorplattform stellt die folgenden MVP-Werte bereit, sofern die jeweils erforderlichen Daten verfügbar und gültig sind.

| MVP-Entität(en) | Rohdatenbasis / Grenze |
|---|---|
| `grid_frequency` | `FrequencyData.points[-1]`, Hz, mit Messzeit und `DE-Freiburg`. |
| `grid_frequency_deviation` | Frequenz minus 50 Hz, nur aus demselben gültigen Frequenzmesspunkt. |
| `grid_frequency_updated` | Zeitstempel des letzten nutzbaren Frequenz-Datenpunkts, nicht `generated_at`. |
| `generation_total` | Nur aus vollständigen, nicht überlappenden und kompatiblen Erzeugungskategorien berechenbar. Der Adapter summiert nicht ungeprüfte Kategorien. |
| `renewables_share_generation`, `wind_share_generation`, `solar_share_generation`, `fossil_share_generation` | Anteile mit gemeinsamem gültigem Gesamterzeugungsnenner. Fossil ist die explizit gekennzeichnete Untergrenze der eindeutig fossilen Reihen, keine vollständige fossile Summe; siehe [Fossilklassifikation](FOSSIL_CLASSIFICATION.md). |
| `renewables_share_load` | Vom Anbieter veröffentlichter `renewable_share_of_load` in Prozent, nicht selbst aus Last und Erzeugung berechnet. Die genaue Lastbilanz ist nicht vollständig dokumentiert; die Kennzahl ist kein Haushaltsstrommix und kann über 100 % liegen. Fehlende, negative, nicht endliche, falsch bezeichnete oder veraltete Werte werden nicht ausgegeben. Kein zusätzlicher Abruf. |
| `day_ahead_price` | Aktueller Preis-Datenpunkt in `PriceData.current`; Gebotszone DE-LU und aktueller Intervallbeginn verpflichtend. |
| `day_ahead_price_next_interval` | `PriceData.next_interval`, sofern vorhanden. Kein Preis aus einem zukünftigen Tages- oder Prognose-Endpunkt fehlinterpretieren. |
| `load` | `LoadData.points[-1]`, sofern gültig und nicht veraltet. Die Akzeptanz trotz eingeschränkter Bilanzdefinition ist in [DECISIONS.md](DECISIONS.md) dokumentiert. |

## Bekannte Einschränkungen und Betriebswirkung

- `load` wird aus dem bestehenden `public_power`-Abruf extrahiert. Dessen genaue Last-Bilanzgrenzen und maximaler Verzug sind nicht zugesichert. Die Entscheidung für den MVP-Einsatz ist dokumentiert; es wird keine weitere Quelle eingebaut.
- `/v2/public_power` sagt Nettoerzeugung nach Produktionstyp zu, nicht eine vollständige Verbrauchs- oder Lastreihe. `generation_total` und Anteile dürfen nur bei vollständiger, semantisch kompatibler Abdeckung berechnet werden. Das Modell bewahrt Quelldaten, statt fehlende fachliche Klassifikation zu erfinden.
- Frequency liefert Sekundenauflösung; der Adapter fragt nur ein begrenztes Fünf-Minuten-Fenster ab, aktualisiert aber frühestens alle fünf Minuten. Das vermeidet einen sekündlichen Polling-/Recorder-Anspruch und hält Abstand zum Standardlimit. API-Limits sind IP-geteilt und dynamisch.
- Day-Ahead-Preise enthalten negative Werte. Der aktuelle/nächste Intervallwert kann während Auktion, Lücke oder Tagesgrenze fehlen; er wird dann nicht verfügbar, nicht 0. Nur wenn alle drei Abrufe scheitern, wird die gesamte Aktualisierung als `UpdateFailed` sichtbar.
- Energie-Charts-Reihen sind teils verzögert und revidierbar; die Differenz zwischen Messzeit und Antworterzeugung bleibt im Datenmodell erkennbar. Ein Coordinator-Update alle fünf Minuten garantiert keine fünfminütige Datenaktualität.
- Der Quellzugriff wurde hier nicht live verifiziert. Vor einem Release bleiben ein Abruf mit unterstützter HA-Version, aktuelle Lizenzantworten, reale Kategorieabdeckung, Grenzwerte und HACS-/HA-Prüfungen Pflicht.

## Sensorqualität und Frische

Frequenzwerte werden höchstens zehn Minuten, Last und Erzeugung höchstens drei Stunden nach ihrem Intervallbeginn als gültig betrachtet. Da der Zustand bei Coordinator-Updates neu berechnet wird, kann die Anzeige nach Ablauf bis zum nächsten Update fortbestehen. Dies sind vorläufige Integrationsgrenzen, **keine** Anbieter-SLAs; Daten können dadurch bei längerem Rückstand nicht verfügbar sein. Der Frequenz-Diagnosesensor zeigt den letzten Messzeitpunkt. Ein Preis ist nur während seines Intervalls aktuell; der nächste Preis muss unmittelbar anschließen.

Erzeugungssumme und Anteile setzen vollständige, nichtnegative, gleichzeitig vorliegende und explizit bekannte Erzeugungsreihen voraus. Last, Handel, Pumpspeicherverbrauch und Prozentreihen werden nicht summiert. Unbekannte oder fehlende Kategorien sperren die Summen und Anteile. Der EE-Anteil verwendet, sofern vorhanden und zeitgleich, die validierte Energy-Charts-Reihe `renewable_share_of_generation`. Ohne diese Reihe wird er nur berechnet, wenn `waste` und `others` null sind. Der Fossilwert zählt ausschließlich die fünf explizit fossilen Reihen und ist bei unklaren Kategorien eine **Untergrenze**, kein vollständiger Fossilanteil. Wind- und Solaranteile benötigen einen gültigen vollständigen Gesamtwert.
