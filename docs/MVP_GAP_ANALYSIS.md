# MVP-Gap-Analyse: Ist-Last

**Nachtrag:** Die in dieser historischen Analyse offene Produktentscheidung wurde inzwischen getroffen: siehe [Projektentscheidungen](DECISIONS.md). Die Unsicherheit über die Bilanzdefinition bleibt bestehen.

Stand: 14. Dezember 2026. Diese Analyse ändert weder den Adapter noch das MVP. Der bereitgestellte Energy-Charts-v2-OpenAPI-Vertrag, der aktuelle Repository-Stand und die unten verlinkten Anbieterinformationen sind die Grundlage. Ein direkter Live-Abruf aus der Entwicklungsumgebung war nicht möglich; die aktuelle Antwort des offiziellen Endpunkts war über den Suchindex sichtbar und muss vor einer Implementierungsentscheidung direkt reproduziert werden.

## Kurzbefund

Der MVP-Gap besteht sicher **im aktuellen Integrationsverhalten**, aber nicht sicher im Fehlen jeglicher Energy-Charts-Lastdaten:

- v0.1 verlangt laut [MVP](../MVP.md#entscheidung) einen Sensor `load`, Energy-Charts als einzige Quelle und eine Energy-Charts-Last mit dokumentierter Definition. Das Entitätenmodell sieht den Wert als Leistung in MW vor.
- Der bereitgestellte OpenAPI-Vertrag führt keinen eigenen Endpunkt für gemessene Last auf. `/v2/public_power` ist als öffentliche Nettoerzeugung nach Produktionstyp beschrieben, spezifiziert aber im Antwortschema keine garantierte `load`-Reihe mit eigener fachlicher Definition.
- Zugleich zeigt eine über den Suchindex sichtbare aktuelle Antwort des offiziellen [`/v2/public_power`-Endpunkts](https://api.energy-charts.info/v2/public_power) die Reihe `load` (neben `residual_load`) in MW. Auch die [Energy-Charts-Produktionsgrafik](https://energy-charts.info/charts/power/chart.htm?l=en&c=DE&source=public) führt „Load“ getrennt von „Load forecast“. Das ist ein starker Hinweis auf eine verfügbare Ist-/Realisierungsreihe, ersetzt aber weder eine reproduzierbare Live-Antwort noch eine normative Definition und Verfügbarkeitszusage im API-Vertrag.
- Zum Zeitpunkt dieser Analyse veröffentlichte der Adapter die Reihe nicht als Last: `EnergyChartsData.load` wurde im Coordinator fest auf `None` gesetzt. Der damalige Status-/Begründungsdatensatz war keine API-Antwort und kein Beleg dafür, dass der Anbieter keine Lastreihe liefert.

**Folgerung:** Die Lastanforderung ist aktuell nicht erfüllt. Der belastbare Grund ist zunächst die fehlende Implementierung und Validierung des Lastvertrags. Ob auch die Quelle selbst ungeeignet ist, bleibt offen. Die bisherige Aussage „Energy-Charts liefert keine Lastreihe“ ist zu absolut; korrekt ist: „Der bereitgestellte Vertrag garantiert keine separat definierte Ist-Lastreihe, obwohl der aktuelle öffentliche `public_power`-Datensatz eine `load`-Reihe ausweist.“

## Erwartete Lastdaten

Für den MVP muss `load` mindestens folgende fachliche Eigenschaften haben:

1. **Ist-/Realisierungswert**, nicht Prognose, Schätzung für einen zukünftigen Zeitpunkt oder aus Erzeugung abgeleitete Ersatzgröße.
2. **Systemebene und Gebiet klar benannt**, voraussichtlich Deutschland; keine Haushalts- oder lokale Netzlast.
3. **Definition und Abgrenzung** einschließlich Umgang mit Importen, Exporten, Netzverlusten, Pumpspeichern und nicht erfassten Verbrauchsgruppen.
4. **Zeitstempel und Intervallsemantik**: Intervallbeginn, Dauer, Zeitzone, Auflösung und Datenverzug.
5. **Einheit für die vorgesehene Entität**: Das aktuelle ENTITY_MODEL sieht MW vor. Intervallenergie in MWh darf nicht als MW ausgegeben werden; eine Umrechnung benötigt ein bekanntes Intervall.
6. **Quellenherkunft, Aktualität und Verfügbarkeit** müssen für den Wert separat nachvollziehbar sein.

„Ist“ bedeutet hier realisierte, nachträglich verfügbare Systemzeitreihe. Es bedeutet nicht, dass die Gesamtlast an jedem Verbrauchspunkt direkt gemessen wird. Eine aggregierte Netzlast kann aus Bilanzdaten berechnet werden.

## Verfügbare Energy-Charts-Daten

| Endpunkt / Reihe | Was dokumentiert oder beobachtet ist | Bewertung für MVP-`load` |
|---|---|---|
| `/v2/public_power` | Der bereitgestellte Vertrag beschreibt öffentliche Nettoerzeugung nach Produktionstyp und eine dynamische Serienliste. Eine über den Suchindex sichtbare aktuelle Antwort weist zusätzlich `load` und `residual_load` aus; die Antwort nennt MW, 15-Minuten-Intervalle und Zeitstempel. | **Kandidat, nicht abschließend freigegeben.** Kein separater Lastendpunkt und keine ausdrückliche Garantie/Definition der `load`-Reihe im bereitgestellten OpenAPI. Aktuelle Anbieterantwort und Definition müssen direkt verifiziert werden. |
| `/v2/public_power_forecast?production_type=load` | Der Vertrag beschreibt Prognose der öffentlichen Nettoerzeugung oder Last. `load` unterstützt dort nur `forecast_type=day-ahead`. | Keine Ist-Last. Geeignet für ein späteres Prognosefeature, nicht für die v0.1-Entität `load`. |
| `/v2/total_power` | Gesamte Nettoerzeugung einschließlich industrieller Eigenerzeugung; die Spezifikation nennt Erzeugung nach Produktionstyp. | Keine Last. „Total“ bezieht sich auf Erzeugung, nicht Gesamtverbrauch. |
| `/v2/ren_share_forecast` und weitere Anteil-/Prognosewerte | Kennzahlen oder Prognosen mit eigenem Nenner und eigener Zeitsemantik. | Kein Ersatz für eine absolute realisierte Lastreihe in MW. |

Der aktuelle `/v2/public_power`-Datensatz mit `load` könnte die bestehende Einquellen-Vorgabe erfüllen, wenn Fraunhofer ISE bestätigt oder die API-Dokumentation eindeutig belegt, dass die Reihe ein realisierter Wert mit passender Definition ist, und die Reihe stabil abrufbar ist. Eine einzelne dynamische Antwort ist noch kein Verfügbarkeits- oder Stabilitätsversprechen.

## Prognosen sind keine Messwerte

Die Energy-Charts-Operation `/v2/public_power_forecast` kennzeichnet die Daten ausdrücklich als **Forecast**; der Lastzweig ist Day-Ahead. Eine Prognose beschreibt einen erwarteten künftigen Wert zum Prognosezeitpunkt. Ein realisierter Lastwert beschreibt dagegen eine nach dem Intervall verfügbare Beobachtung beziehungsweise Bilanz. Diese Werte unterscheiden sich in Zeitbezug, Fehlerprofil, Aktualisierung, späteren Revisionen und zulässiger Interpretation.

Eine Prognose als `load` auszugeben würde:

- Zukunftswerte als bereits eingetretenen Verbrauch darstellen;
- Trends, Diagramme, Vergleiche mit Erzeugung und spätere Verbrauchskennzahlen verfälschen;
- den tatsächlichen Vorlauf und Prognosefehler verbergen;
- Herkunft und Unsicherheit in Home Assistant falsch beschreiben.

Daher muss die Prognose als eigene, ausdrücklich benannte Entität wie `forecast_load` mit Prognosezeit, Zielintervall und eigener Herkunft geführt werden. Sie darf `load` nicht auffüllen, wenn der Istwert fehlt.

## SMARD als mögliche Ist-Lastquelle

Die Bundesnetzagentur beschreibt auf [SMARD – Stromverbrauch](https://www.smard.de/page/home/wiki-article/594/2556/stromverbrauch) „Gesamt (Netzlast)“ als realisierten Stromverbrauch in 15-Minuten-Mittelwerten. Die Seite beschreibt die Netzlast als Nettostromerzeugung abzüglich Export, zuzüglich Import und abzüglich Einspeicherleistung von Pumpspeichern; die Datenlieferung erfolgt laut Anbieter mit höchstens einer Stunde Verzögerung und basiert auf ENTSO-E. Das ist eine dokumentierte aggregierte Ist-/Realisierungsreihe, aber nicht notwendigerweise dieselbe Bilanzdefinition wie Energy-Charts.

Die [offizielle SMARD-Datennutzung](https://www.smard.de/home/datennutzung) stellt Marktdaten und herunterladbare Marktdaten unter CC BY 4.0 zur freien Nutzung bereit. Für die spätere Umsetzung sind aktuelle Lizenzfassung, Attribution „Bundesnetzagentur | SMARD.de“, Datenkorrekturen und die konkreten Produktbedingungen zu prüfen. SMARD weist zusätzlich auf eine rechtliche Prüfung von Großhandelspreisen hin; das ist für die hier betrachtete Lastreihe nicht automatisch gleichbedeutend mit einer Sperre, muss aber bei einer gemeinsamen SMARD-Preisnutzung getrennt bewertet werden.

Technisch beschreibt die Dritt-Dokumentation [bundesAPI/smard-api](https://github.com/bundesAPI/smard-api) für Gesamt-Netzlast Filter `410` und öffentliche GET-Pfade unter `/app/chart_data/`. Das Repository ist keine offizielle API-Zusage der Bundesnetzagentur. Die offizielle [Downloadseite für Marktdaten](https://www.smard.de/home/downloadcenter/download-marktdaten/) bestätigt Download und Weiterverwendung unter CC BY 4.0; sie garantiert nicht, dass ein bestimmter interner Diagramm-Endpunkt dauerhaft als API unterstützt wird.

**Einheitenhinweis:** SMARD beschreibt den realisierten Verbrauch als MWh je Viertelstunde, während das aktuelle Entity Model MW erwartet. Für einen Viertelstunden-Energiewert entspräche die mittlere Leistung rechnerisch `MWh / 0,25 h` (also Faktor 4), sofern genau diese Intervallenergie geliefert wird. Vor Umsetzung müssen die Einheit der konkreten API-/Downloadantwort und die Umrechnung bestätigt werden; Werte dürfen nicht ungeprüft übernommen oder als momentane Leistung bezeichnet werden.

## Variantenbewertung

| Variante | Technisches Risiko | Rechtliches Risiko | Wartungsaufwand | Komplexität | Auswirkungen auf das MVP |
|---|---|---|---|---|---|
| **1. Anderen dokumentierten Energy-Charts-Endpunkt verwenden** | In der bereitgestellten v2-Spezifikation gibt es keinen dedizierten Ist-Last-Endpunkt. `/v2/total_power` ist Erzeugung; `/v2/public_power_forecast` ist Prognose. Der aktuelle `/v2/public_power`-Payload enthält offenbar `load`, aber die bereitgestellte Spezifikation garantiert weder dessen Semantik noch dauerhafte Verfügbarkeit. | Gering bis mittel: Anbieterattribution und Antwortlizenz prüfen; allgemeine Energy-Charts-Lizenzbedingungen gelten, sofern die Antwort keine abweichende Lizenz nennt. | Niedrig, wenn die `public_power`-Reihe bestätigt wird, da kein neuer Adapter nötig wäre. Höher bei unerwarteten Schemaänderungen oder unklarer Reihenverfügbarkeit. | Niedrig bis mittel: `load`-Serie separat validieren, aus Erzeugungsreihen ausgliedern und Status/Frische erhalten. | Idealer Weg: Single-Source-Vorgabe bleibt bestehen und MVP-Last kann erfüllt werden. Bis zur Definition-/Vertragsprüfung bleibt die Freigabe offen. |
| **2. SMARD-Reihe für Last aufnehmen** | Fachliche Definition ist dokumentiert, aber `chart_data`-API ist nur drittseitig beschrieben und nicht als dauerhaft unterstützte API bestätigt. Datenverzug bis zu einer Stunde, Zeitumstellungen, Revisionen, Filter-/Gebietssemantik und Umrechnung MWh je Intervall zu MW sind zu behandeln. | Niedrig bis mittel für die SMARD-Lastreihe: Marktdaten werden auf der offiziellen Seite unter CC BY 4.0 bereitgestellt; Attribution und aktuelle Bedingungen einhalten. Rechtliche Verfügbarkeit des Zugangswegs/API ist gesondert von der Datenlizenz zu klären. HEDWIG-Prüfung für Großhandelspreise ist separat relevant. | Mittel: zusätzlicher Adapter, eigene Rate-/Fehler-/Frischebehandlung, Schemaüberwachung und langfristige Tests. | Mittel bis hoch: Zwei Quellen, unterschiedliche Verfügbarkeit und Datenstände; keine automatische Gleichsetzung oder stille Fallbacks. | Technisch wahrscheinlich schließbar, aber ändert „Energy-Charts als einzige Quelle“ explizit. SMARD-Last muss als einzige Quelle der Lastentität und Herkunft sichtbar werden. |
| **3. Energy-Charts und SMARD kombinieren** | Vereint die Risiken beider Quellen. Daten können wegen unterschiedlicher Bilanzierung, Datenverzug, Zeitstempeln und Einheiten voneinander abweichen; ein Abgleich oder Austausch zwischen ihnen wäre fachlich riskant. | Beide Attributions-/Lizenzregime müssen korrekt umgesetzt werden. Mehrere Quellen im selben Produkt sind kein automatischer Rechteverstoß, brauchen aber klare Herkunft und genaue Prüfung der jeweiligen Bedingungen. | Hoch gegenüber nur Energy-Charts: zweiter Adapter, Regressionstests, Fehlerzustände und fortlaufende Überwachung. | Hoch: Datenverträge und Status sind pro Bereich zu trennen; weder Mittelwertbildung noch stiller Quellwechsel. | Erfüllt den Funktionsumfang, aber verändert die Einquellen-Architektur des v0.1-MVP. SMARD sollte zunächst nur ausdrücklich als Lastquelle genutzt werden, nicht als generischer Fallback für Frequenz, Erzeugung oder Preise. |
| **4. MVP anpassen** | Niedrig: keine neue Lastquelle. Es muss klar festgelegt werden, ob `load` aus v0.1 entfernt, deaktiviert oder in eine spätere Version verschoben wird. | Niedrig: keine neuen Datenrechte oder Anbieterabhängigkeit. | Niedrig: keine zusätzliche Integration. Dokumentation, Abnahmekriterien, Roadmap und Entitätenliste müssen konsistent angepasst werden. | Niedrig. | Das v0.1-Release wird ohne Lastsensor möglich, verliert aber den ausdrücklich geforderten Verbrauchskontext. Es ist eine Produktentscheidung und darf nicht stillschweigend umgesetzt werden. |
| **5. Weiter nach geeigneter Quelle suchen** | Unbestimmte Suchdauer; mögliche Quellen haben eigene Definitionen und technische Zugriffsbeschränkungen. Vor weiterer Suche sollte der vorhandene Energy-Charts-`load`-Kandidat verifiziert werden, sonst wird bereits verfügbare Datenlage übersehen. | Für jede neue Quelle wären Rechte, Attribution und Zugang neu zu prüfen. | Unbestimmt und potenziell hoch; neue Kandidaten erhöhen die Entscheidungs- und Pflegekosten. | Mittel bis hoch, insbesondere bei neuen Anbietern oder zusätzlichem Authentifizierungsbedarf. | Hält das MVP zunächst unverändert und verschiebt die Entscheidung. Verhindert aber keinen Release-Blocker, bis eine geeignete Quelle bestätigt oder das MVP angepasst wird. |

## Empfehlung

**Option C – Quelle weiter qualifizieren, aber zuerst die bereits sichtbare Energy-Charts-`load`-Reihe prüfen.** Die aktuelle Evidenz spricht gegen die pauschale Annahme, Energy-Charts liefere überhaupt keine Lastreihe. Vor einer Scope-Änderung oder Aufnahme eines zweiten Anbieters sollte eine Live-Antwort von `/v2/public_power` für Deutschland gesichert und die Bedeutung, Bilanzdefinition, Aktualisierung und Lizenz der `load`-Reihe anhand einer Anbieterquelle bestätigt werden.

Entscheidungspfad:

1. Wenn Energy-Charts die aktuelle `load`-Reihe als realisierte Last mit zur MVP-Definition passender Bilanz bestätigt und deren Verfügbarkeit dokumentiert, kann sie die v0.1-Anforderung als Datenreihe derselben Quelle erfüllen; die nötige Adapteränderung wäre ein separater Implementierungsauftrag.
2. Wenn die Reihe nicht zugesichert oder fachlich inkompatibel ist, ist **Option B** (SMARD ausschließlich für Last) der bevorzugte Weg, sofern der maschinelle Zugangsweg samt Bedingungen bestätigt wird und die Produktentscheidung die bisherige Einquellen-Vorgabe ändert.
3. Wenn weder Vertrag noch Zugang belastbar geklärt werden können, bleibt **Option A** eine bewusste Produktentscheidung: `load` aus v0.1 entfernen oder verschieben. Forecast bleibt in jedem Fall eine eigene Datenart und ersetzt keine Ist-Last.

Bis zu einer dieser Entscheidungen bleibt das MVP-Release-Gate für `load` offen. Es wurde in dieser Phase keine Implementierung, Sensorplattform, Adapteränderung oder stille Anpassung der MVP-Kriterien vorgenommen.

## Quellen

- [Energy-Charts API und OpenAPI](https://api.energy-charts.info/) – der für die Implementierung bereitgestellte v2-Vertrag; direkte API-/Live-Verifikation in dieser Entwicklungsumgebung nicht möglich.
- [Energy-Charts v2 public_power](https://api.energy-charts.info/v2/public_power) – aktueller, über den Suchindex sichtbarer Antwortinhalt weist `load` und `residual_load` aus; keine hier selbst abgerufene Live-Fixture.
- [Energy-Charts v2 public_power_forecast](https://api.energy-charts.info/v2/public_power_forecast) – Forecast-Operation und Forecast-Typen.
- [Energy-Charts Electricity Production](https://energy-charts.info/charts/power/chart.htm?l=en&c=DE&source=public) – Anbieteransicht mit getrennten Reihen „Load“ und „Load forecast“.
- [SMARD Stromverbrauch](https://www.smard.de/page/home/wiki-article/594/2556/stromverbrauch) – Definition und zeitliche Bereitstellung realisierten Stromverbrauchs.
- [SMARD Datennutzung](https://www.smard.de/home/datennutzung) und [Downloadcenter](https://www.smard.de/home/downloadcenter/download-marktdaten/) – offizielle Angaben zu öffentlicher Nutzung und CC BY 4.0.
- [bundesAPI SMARD API-Dokumentation](https://github.com/bundesAPI/smard-api) – Dritt-Dokumentation der Chart-Data-Pfade und Filter; keine offizielle API-Zusage.
