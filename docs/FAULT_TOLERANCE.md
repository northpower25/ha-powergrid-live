# Fehlertoleranz des Coordinators

## Unabhängige Quellenaktualisierung

Der Coordinator aktualisiert Frequenz, öffentliche Erzeugung und Day-Ahead-Preis parallel, behandelt ihre Fehler aber getrennt. Ein HTTP-, Rate-Limit-, Verbindungs-, Timeout- oder Antwortvalidierungsfehler einer Quelle bricht die beiden anderen Abrufe nicht ab.

Für jede Quelle wird der jüngste Versuch als `SourceStatus` geführt:

| Feld | Bedeutung |
|---|---|
| `available` | Der letzte Abruf und die Validierung waren erfolgreich. |
| `last_attempt` | Zeitpunkt des letzten Versuchs. |
| `last_success` | Zeitpunkt des letzten erfolgreichen Abrufs; bleibt bei Fehlern erhalten. |
| `last_error` | Fehler des letzten Versuchs oder `None` bei Erfolg. |

Der Status ist Bestandteil des aktuellen `EnergyChartsData` und wird zusätzlich am Coordinator gehalten, damit auch ein vollständig fehlgeschlagener Zyklus in den Diagnosen sichtbar bleibt.

## Letzte gültige Daten und Coordinator-Fehler

Bei erfolgreichem Abruf wird nur der jeweilige Quellenwert ersetzt. Bei einem Fehler bleiben die letzten gültigen Daten dieser Quelle erhalten. Ist noch kein erfolgreicher Wert vorhanden, bleibt das betreffende Feld (`frequency`, `generation` oder `price`) `None`. Verbraucher müssen daher sowohl den optionalen Datenwert als auch `source_status[quelle].available` berücksichtigen: Ein vorhandener Wert kann veraltet sein, wenn der jüngste Abruf fehlgeschlagen ist.

Sobald mindestens eine der drei Quellen im aktuellen Zyklus erfolgreich aktualisiert wurde, liefert der Coordinator ein Update. Nur wenn alle drei Quellen im selben Zyklus fehlschlagen, meldet er `UpdateFailed`. In diesem Fall bleiben alle Messdaten des vorherigen Coordinator-Datenobjekts erhalten; dessen Quellenstatus wird auf die drei jüngsten fehlgeschlagenen Versuche aktualisiert. Beim initialen Setup bleiben Coordinator und Status außerdem vor dem ersten Refresh am Config Entry verfügbar, auch wenn dieser Versuch vollständig scheitert.

Unerwartete Programmierfehler werden nicht als gewöhnlicher Quellenausfall verschluckt, sondern weiterhin sichtbar weitergereicht.

## Diagnose und Betrieb

Die Diagnose enthält je Quelle Verfügbarkeit, letzten Versuch, letzten Erfolg und eine knappe Fehlermeldung. Sie enthält weiterhin keine Config-Entry-Daten oder API-Antwortkörper. Fehlertext stammt aus den strukturierten Adapterfehlern und wird nicht mit kompletten Rohantworten angereichert.

Die drei GET-Aufrufe bleiben parallel und verwenden weiterhin das endpoint-spezifische Rate-Limit sowie begrenzte Wiederholungen des Clients. Ein Teilausfall erhöht nicht die Pollingrate; der Coordinator aktualisiert weiterhin im Fünf-Minuten-Intervall. Eine ausgefallene Quelle kann dadurch bis zum nächsten Zyklus alte Daten behalten. `last_success` und der letzte Fehler machen diese Einschränkung erkennbar, ersetzen aber keine Aktualitätsgrenze in späteren Sensoren.

Die Lastreihe wird aus demselben `public_power`-Abruf wie die Erzeugung extrahiert und hat einen eigenen Status. Fehlt sie oder ist sie ungültig, bleiben Erzeugung und der letzte Lastwert erhalten; Last-Forecast wird nicht als Ersatz verwendet. Die fachlichen Grenzen stehen in der [Projektentscheidung](DECISIONS.md).
