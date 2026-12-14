# Energy-Charts-Load: fachliche Verifikation

**Nachtrag:** Die nachstehende historische Bewertung wurde durch die bewusste [MVP-Projektentscheidung](DECISIONS.md) zur Nutzung der Lastreihe abgelöst; die benannten fachlichen Einschränkungen bleiben bestehen.

Stand: 14. Dezember 2026. Diese Prüfung bewertet die in `/v2/public_power` sichtbaren Reihen `load` und `residual_load` gegen den unveränderten v0.1-Anspruch. Sie ändert weder MVP noch Adapter und ergänzt keine Sensorplattform.

## Befund in Kürze

`/v2/public_power?country=de` liefert in einem aktuellen, über den Suchindex sichtbaren Antwortbeispiel die Reihen `load` und `residual_load`. Beide sind dort zusammen mit 15-Minuten-Zeitstempeln und der Standardeinheit MW ausgewiesen. Die Energy-Charts-Grafik unterscheidet „Load“ von „Load forecast“; damit ist die vorhandene `load`-Reihe als realisierte/historische Reihe und nicht als Forecast einzuordnen.

Die verfügbaren Belege reichen dennoch nicht aus, um die konkrete `public_power`-Reihe fachlich vollständig gegen das MVP freizugeben:

- Der bereitgestellte v2-OpenAPI-Vertrag beschreibt `/v2/public_power` als öffentliche Nettoerzeugung je Produktionstyp. Er garantiert keine `load`-Serie und legt deren Berechnung, Bilanzgrenzen und Einbezug von Eigenverbrauch nicht fest.
- Die Energy-Charts-Grafik benennt in einer anderen Ansicht „Load (incl. self-consumption)“. Es ist aus den zugänglichen Unterlagen nicht eindeutig belegt, ob diese Beschreibung vollständig und unverändert auf die `load`-Serie aus `public_power` zutrifft.
- Der Vertrag nennt keinen festen Aktualisierungsverzug oder Frische-SLA. `generated_at` und `available_until` zeigen Antworterzeugung und Datenabdeckung zum Erstellungszeitpunkt, garantieren aber keine maximale Verzögerung.

### Eindeutige Entscheidung

**B) Die vorhandene `load`-Reihe erfüllt die MVP-Anforderungen auf Basis der derzeit verifizierbaren Dokumentation nicht.**

Das ist eine Entscheidung über die **Freigabefähigkeit**, keine Feststellung, dass der Reihenwert falsch oder grundsätzlich unbrauchbar sei. Einheit, Gebiet, Intervall und Ist-/Prognose-Abgrenzung passen voraussichtlich. Ausschlaggebend ist, dass das MVP ausdrücklich eine Energy-Charts-Last **mit dokumentierter Definition** verlangt und der zugängliche API-Vertrag diese fachliche Definition für die beobachtete `public_power`-Reihe nicht bestätigt. Hinzu kommt, dass keine maximale Datenverzögerung zugesichert ist. Ein bloßer Reihenname und eine aktuelle Antwort erfüllen das Daten-Gate nicht belastbar.

## Bedeutung von `load` und `residual_load`

### `load`

Im v2-Antwortbeispiel ist `load` eine eigenständige Zeitreihe parallel zu den Erzeugungsarten. Energy-Charts stellt in seiner Produktionsgrafik realisierte „Load“-Werte getrennt von „Load forecast“ dar. Zusammen mit der Reihe in `/v2/public_power` spricht das dafür, dass es sich um realisierte, nachträglich verfügbare Systemlast handelt und nicht um eine Prognose.

Die sichtbare Bezeichnung dokumentiert jedoch nicht ausreichend, wie Energy-Charts diese Last bilanziert: insbesondere, welche Netz- und Verbrauchsbereiche enthalten sind, ob Eigenverbrauch einbezogen ist und wie Import, Export, Speicher und Netzverluste behandelt werden. Die Bezeichnung „Load“ darf deshalb nicht ohne weitere Bestätigung als Haushaltsverbrauch oder präzise definierte Gesamt-Netzlast interpretiert werden.

### `residual_load`

`residual_load` ist eine separate Kennzahl, keine alternative Bezeichnung für Gesamtlast. Fachlich bezeichnet Residual- bzw. Residuallast üblicherweise den nach Abzug bestimmter erneuerbarer Einspeisung verbleibenden Lastanteil. Der zugängliche Energy-Charts-v2-Vertrag definiert für die `residual_load`-Reihe jedoch weder die genaue Abzugsmenge noch die Behandlung fehlender/negativer Werte. Die genaue Energy-Charts-Berechnungsregel ist damit für diesen API-Vertrag ebenfalls nicht abschließend verifiziert.

Die Reihe ist daher für den MVP-Sensor `sensor.stromnetz_live_load` kein Ersatz: Sie ist per Begriff und separater Reihen-ID eine abgeleitete Restgröße. Ohne bestätigte Formel darf sie weder als Gesamtlast ausgegeben noch zur Rekonstruktion einer Gesamtlast verwendet werden.

## Verifizierte Dateneigenschaften und Grenzen

| Frage | Befund | Sicherheit / Einschränkung |
|---|---|---|
| Was bedeutet `load`? | Energy-Charts weist eine Reihe „Load“ aus; die Grafik trennt sie von „Load forecast“. Eine andere Energy-Charts-Ansicht verwendet die Bezeichnung „Load (incl. self-consumption)“. | Der Status als Lastreihe ist klar, die genaue Definition für `public_power` ist nicht dokumentiert genug. Die Selbstverbrauchsangabe darf nicht ungeprüft auf genau diesen Endpunkt übertragen werden. |
| Gebiet | Im sichtbaren v2-Antwortbeispiel steht `country: "de"`; die Reihe betrifft damit die deutsche, aggregierte Systemansicht, nicht einen individuellen Haushalt oder lokalen Netzabschnitt. | Deutschland ist für dieses Beispiel belegt. Der bereitgestellte Vertrag beschreibt `public_power` nach Land, gibt aber keine zusätzliche `load`-spezifische Gebietsabgrenzung an. |
| Istwert oder Prognose? | `load` steht in der tatsächlichen `/v2/public_power`-Antwort und Energy-Charts zeigt „Load“ getrennt von Forecast-Reihen. | Als realisierte/historische Reihe einzuordnen. Das bedeutet keine punktuelle Direktmessung jedes Verbrauchers: die Systemlast ist ein aggregierter, nachträglich verfügbarer Systemwert. |
| Einheit | `MW` in der gezeigten Antwort als Standard-`unit`; die `load`-Serie überschreibt die Einheit dort nicht. | Passt zur geplanten Sensor-Einheit MW. Eine spätere Antwort muss weiterhin je Serie auf abweichende Einheiten geprüft werden. |
| Zeitauflösung | Das gezeigte Envelope führt `resolution: "PT15M"` und `interval_minutes: 15`; Zeitstempel markieren laut v2-Vertrag den Anfang des Intervalls. | Passt zu einer mittleren Leistung je 15-Minuten-Intervall, nicht zu einem sekündlichen Momentanwert. |
| Dokumentierter Verzug | Kein fester maximaler Verzug und kein Frische-SLA in der bereitgestellten `/v2/public_power`-Spezifikation gefunden. `generated_at` und `available_until` ermöglichen, Antwortzeit und Ende der verfügbaren Messreihe zu vergleichen. | Ein über den Suchindex sichtbares Beispiel hatte `generated_at` 16:29:41 und `available_until` 14:30 (lokale Zeit), also knapp zwei Stunden Abstand. Das ist nur ein einzelner beobachteter Stand, kein allgemeiner oder zugesicherter Verzug. |
| Datenlücken und Revisionen | V2-Time-Series-Antworten können `null`-Werte und einen verfügbaren Zeitraum ausweisen; öffentliche Reihen können verspätet sein oder revidiert werden. | `available_until` muss laufend ausgewertet werden. Eine erfolgreiche HTTP-Antwort allein belegt nicht, dass der jüngste Lastwert frisch oder lückenlos ist. |
| Definition und Abgrenzung | Keine vollständige Definition der `load`-Bilanz im bereitgestellten API-Vertrag gefunden. | Zentrale offene Voraussetzung des MVP-Daten-Gates. Keine Gleichsetzung mit Haushaltsverbrauch, lokaler Netzlast oder einer abweichenden SMARD-/ENTSO-E-Bilanz. |
| Lizenz | Der Energy-Charts-Vertrag nennt grundsätzlich CC BY 4.0, sofern die konkrete Antwort nichts anderes angibt. | Die tatsächliche `license`-Angabe der für `load` genutzten Antwort und Attribution sind bei Implementierung zu prüfen und zu speichern. |

Der beobachtete Abstand zwischen `generated_at` und `available_until` ist keine garantierte Obergrenze. Da der Coordinator fünfminütlich pollt, aber die Daten selbst später eintreffen können, muss ein zukünftiger Sensor den Messzeitpunkt und ein Datenalter bzw. den Quellenstatus kenntlich machen. Ein fünfminütiger Abrufzyklus erzeugt keine fünfminütige Datenfrische.

## Vergleich mit `sensor.stromnetz_live_load`

Das [MVP](../MVP.md#entscheidung) bestimmt Energy-Charts als einzige Quelle in v0.1. Die Entitätenliste sieht `sensor.stromnetz_live_load` in MW vor; der MVP-Eintrag verlangt ausdrücklich eine Energy-Charts-Last mit dokumentierter Definition sowie Frische- und Definitionspflege.

| MVP-Anforderung | Reihe `load` | Bewertung |
|---|---|---|
| Energy-Charts als Quelle | Reihe wird in der Energy-Charts-API-Antwort veröffentlicht. | Erfüllt, wenn die konkrete Antwortlizenz geprüft wird. |
| Last und nicht Erzeugung | Der Payload enthält ein separates stabiles Reihen-ID `load`. | Als Lastreihe plausibel erfüllt; nicht aus Erzeugung abgeleitet vom Adapter. |
| Realisierter Wert, nicht Forecast | API-Reihe und Anbieteransicht „Load“ sind von „Load forecast“ getrennt. | Erfüllt nach derzeitiger Evidenz als historische/realisierte Reihe. |
| Deutschland | Die sichtbare Antwort ist für `country=de`. | Für den deutschen MVP erfüllt. |
| Einheit passend zum Entity Model | MW. | Erfüllt für diese Antwort; Laufzeitvalidierung erforderlich. |
| Zeitliche Bedeutung | Viertelstundenwerte, Zeitstempel am Intervallbeginn. | Technisch verwendbar; der Sensor ist als Intervallmittelwert zu dokumentieren, nicht als Instantanleistung. |
| Dokumentierte Lastdefinition | API-Vertrag beschreibt `/v2/public_power` als Erzeugungsreihen und definiert die beobachtete `load`-Reihe nicht fachlich vollständig. | **Nicht erfüllt / nicht hinreichend belegt.** |
| Frische bzw. Datenverzug | Keine maximale Verzögerung garantiert; einzelne Antwort zeigt rund zwei Stunden Datenrückstand. | Ohne Frischegrenze und Statusbehandlung nicht freigabefähig. Das MVP legt selbst keine konkrete maximale Verzögerung fest, verlangt aber Frischepflege. |
| Unabhängiger Quellenstatus | Der bestehende Coordinator führt Status für Frequenz, Erzeugung und Preis; keine separate Lastquelle/-statusgruppe. | Für eine `load`-Reihe im selben `public_power`-Abruf müsste die Verfügbarkeit dennoch separat ausgewiesen werden. Adapteränderung erforderlich, aber nicht Teil dieser Verifikation. |

Die Lastanforderung wird also **nicht** deshalb abgelehnt, weil Werte fehlen oder weil eine Prognose vorliegt. Sie scheitert an der geforderten fachlich dokumentierten Definition und der fehlenden abgesicherten Aktualitätszusage. Sollte Energy-Charts diese beiden Punkte für genau die `public_power`-Reihe bestätigen, wäre eine erneute Bewertung zugunsten der MVP-Freigabe möglich, ohne eine neue Datenquelle aufzunehmen.

## Bekannte Einschränkungen

- Die API-Reihenliste ist dynamisch. Eine aktuell enthaltene `load`-ID garantiert nicht ausdrücklich deren zukünftige Verfügbarkeit in jedem Antwortzeitraum.
- Das Schema beschreibt primär Produktionsreihen; der beobachtete `load`-Wert besitzt im bereitgestellten OpenAPI keine separat dokumentierte fachliche Datenbeschreibung.
- Die Bezeichnungen `load`, `residual_load` und `renewable_share_of_load` erlauben keine sichere Rekonstruktion aller Bilanzgrenzen oder Rechenregeln.
- Die Reihe ist aggregiert und nicht lokal; sie sagt nichts über Last in einem bestimmten Verteilnetz oder Haushalt aus.
- Datenabdeckung (`available_from`/`available_until`), Messzeit und Antworterzeugung sind verschiedene Zeitangaben. Polling-Intervall und Datenaktualität sind nicht dasselbe.
- Öffentliche Antwortbeispiele aus Suchindizes sind keine reproduzierbare Freigabeprüfung. Vor einer fachlichen Freigabe müssen Originalantworten mit Abrufzeit, Quellmetadaten und Antwortlizenz archiviert sowie die Reihenbeschreibung anhand einer Anbieterquelle bestätigt werden.
- Die Sensor-Einheit MW steht für Leistung. Sollte eine Quelle künftig Intervallenergie in MWh liefern, ist eine Umrechnung nur mit bekannter Dauer und klarer Intervallsemantik zulässig.

## Umsetzungsvorschlag

Da die Entscheidung **B** lautet, wird hier kein Implementierungsvorschlag für eine MVP-Freigabe erstellt. Vor einem separaten Implementierungsauftrag wären zunächst die fehlende `load`-Definition, ihre Gültigkeit für `/v2/public_power` und eine akzeptable Aktualitätsregel fachlich zu bestätigen. Sollte die Reihe danach freigegeben werden, wären zusätzlich ein eigenes Lastmodell und eine getrennte Verfügbarkeits-/Frischebehandlung nötig; dies erfordert eine neue, explizite Umsetzungsentscheidung.

## Quellen und Beleggrenzen

- [Energy-Charts API / OpenAPI](https://api.energy-charts.info/) – maßgeblicher v2-Vertrag; direkte API-Auflösung war in dieser Entwicklungsumgebung nicht möglich.
- [Energy-Charts v2 `/public_power`](https://api.energy-charts.info/v2/public_power) – über den Suchindex sichtbares Antwortbeispiel mit `load`, `residual_load`, `unit: MW`, `resolution: PT15M`, `country: de`, `generated_at` und `available_until`; keine hier live abgerufene oder gespeicherte API-Antwort.
- [Energy-Charts v2 `/public_power_forecast`](https://api.energy-charts.info/v2/public_power_forecast) – beschreibt explizit Prognosedaten; Lastprognose ist nicht die Ist-Reihe.
- [Energy-Charts Produktionsgrafik](https://energy-charts.info/charts/power/chart.htm?l=en&c=DE&source=public) – Anbieteransicht mit einer getrennten „Load“-Reihe.
- [Energy-Charts Erläuterungen](https://energy-charts.info/explanations.html?l=en&c=DE) – allgemeine Erklärungsseite; sie konnte hier nicht direkt geladen werden und belegt daher keine fehlende oder vorhandene spezielle Berechnungsformel der `public_power`-Reihe.
- [MVP-Definition](../MVP.md#entscheidung) und [Entity Model – Verbrauch](../ENTITY_MODEL.md#verbrauch) – verbindlicher Sollumfang und MW-Einheit.
