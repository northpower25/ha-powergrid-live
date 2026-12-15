# Home-Assistant-Langzeitstatistik

## Ergebnis

Die zehn numerischen MVP-Entitäten verwenden bereits `state_class: measurement`
mit stabiler Einheit; eine Änderung ihrer Metadaten ist nicht erforderlich.
Zeitstempel und Textdiagnosen erhalten absichtlich **keine** State Class: Eine
numerische Statistik für sie wäre fachlich falsch. Die zusätzlich für das
Dashboard bereitgestellte Coordinator-Diagnose ist ebenfalls ein Textsensor.
Das Prüfergebnis betrifft die unten vorgeschlagenen Entity-IDs; Home Assistant
kann IDs bei Konflikten oder nach Umbenennung ändern.
Die Tabelle beschreibt den MVP-Stand; die zusätzlichen Mix-Sensoren und ihre
Statistikeigenschaften sind in [Historie und Langzeitstatistik](HISTORY_AND_STATISTICS.md)
aufgeführt.

| Entity-ID (`sensor.stromnetz_live_…`) | state_class | device_class | unit_of_measurement | Recorder¹ | Langzeitstatistik² |
|---|---|---|---|---|---|
| `grid_frequency` | `measurement` | `frequency` | `Hz` | Ja | Ja |
| `grid_frequency_deviation` | `measurement` | `frequency` | `Hz` | Ja | Ja |
| `grid_frequency_updated` | – | `timestamp` | – | Ja | Nein |
| `generation_total` | `measurement` | `power` | `MW` | Ja | Ja |
| `renewables_share_generation` | `measurement` | – | `%` | Ja | Ja |
| `renewables_share_load` | `measurement` | – | `%` | Ja | Ja |
| `wind_share_generation` | `measurement` | – | `%` | Ja | Ja |
| `solar_share_generation` | `measurement` | – | `%` | Ja | Ja |
| `fossil_share_generation` | `measurement` | – | `%` | Ja | Ja |
| `load` | `measurement` | `power` | `MW` | Ja | Ja |
| `day_ahead_price` | `measurement` | – | `EUR/MWh` | Ja | Ja |
| `day_ahead_price_next_interval` | `measurement` | – | `EUR/MWh` | Ja | Ja³ |
| `frequency_status` | – | – | – | Ja | Nein |
| `frequency_last_success` | – | `timestamp` | – | Ja | Nein |
| `generation_status` | – | – | – | Ja | Nein |
| `generation_last_success` | – | `timestamp` | – | Ja | Nein |
| `load_status` | – | – | – | Ja | Nein |
| `load_last_success` | – | `timestamp` | – | Ja | Nein |
| `price_status` | – | – | – | Ja | Nein |
| `price_last_success` | – | `timestamp` | – | Ja | Nein |
| `coordinator_status` | – | – | – | Ja | Nein |

¹ Bei aktiviertem Recorder und sofern die Entität nicht durch dessen Filter
ausgeschlossen ist. Ein eingeschlossener Text- oder Zeitstempelsensor hat
Zustandsverlauf, aber keine numerischen Statistiken.
² Nur bei gültigen numerischen Zuständen und kompatiblen, unveränderten
Statistik-Metadaten. `unknown`/`unavailable` erzeugen keine Nullwerte.
³ Der Verlauf beschreibt jeweils den **damals nächsten** bekannten
Preisintervallwert; er ist keine Historie bereits gelieferter Preise und keine
vollständige Zukunftskurve.

Für `fossil_share_generation` gilt seit der Umstellung auf eindeutig fossile
Reihen eine Untergrenze. Ältere aufgezeichnete Werte können auf einer anderen
Klassifikation beruhen; bestehende Statistiken werden nicht neu berechnet.

`measurement` erzeugt Min/Max/Mittelwerte, keinen Energiezähler und keine
Summenstatistik. Negative Preise und Frequenzabweichungen sind zulässig;
`total_increasing` wäre falsch. `monetary` ist für einen Preis **pro MWh** keine
passende Währungseinheit; daher bleibt die Device Class der Preise leer. Ein
Preis in `EUR/MWh` darf nicht als Haushaltstarif verstanden werden.

Home Assistant berechnet Kurzzeitstatistiken normalerweise alle fünf Minuten
und Langzeitstatistiken stündlich. Rohe Zustandsverläufe werden standardmäßig
nach zehn Tagen bereinigt, Langzeitstatistiken bleiben länger erhalten. Diese
Einstellungen können lokal abweichen. Fehlende Messwerte und spätere
Einheitenänderungen können Lücken beziehungsweise Statistikprobleme erzeugen;
bestehende Statistiken werden nicht gelöscht oder umgeschrieben.

Der automatisierte Recorder-Test kompiliert echte HA-Sensorzustände,
einschließlich eines negativen Preises; die Metadatentests prüfen alle zehn
numerischen Sensoren. Die tatsächliche Datenqualität, Recorder-Filter und
Langzeitspeicherung sind zusätzlich auf der Zielinstallation zu prüfen.

Referenzen: [Sensor State Class](https://developers.home-assistant.io/docs/core/entity/sensor/#available-state-classes),
[Langzeitstatistiken](https://www.home-assistant.io/docs/configuration/long-term-statistics/),
[Recorder](https://www.home-assistant.io/integrations/recorder/).
