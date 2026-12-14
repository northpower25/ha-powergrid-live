# Fossilklassifikation

Stand: 14. Dezember 2026. Grundlage sind der Integrationscode, die lokale
Testantwort und veröffentlichte Energy-Charts-Darstellungen. Die reale Antwort
der Home-Assistant-Installation lag bei dieser Analyse nicht vor. Ein direkter
Abruf von `https://api.energy-charts.info/v2/public_power?country=de` scheiterte
hier an der DNS-Auflösung. Die folgenden Listen sind deshalb **kein Nachweis**,
welche Serien gerade auf dieser Installation eintreffen.

## Eingangsdaten und beobachtete Kategorien

Der Adapter fragt `/v2/public_power` für Deutschland, vom Vortag bis zum
aktuellen Tag in der Zeitzone Europe/Berlin, ab. Er übernimmt die IDs der
gelieferten `series` dynamisch; `load`, `residual_load`,
`cross_border_electricity_trading`, `hydro_pumped_storage_consumption`,
`renewable_share_of_load` und `renewable_share_of_generation` sind keine
Erzeugungsreihen und werden separat behandelt oder ausgeschlossen. Fehlt bei
einer Erzeugungsserie der letzte Wert, ist er nicht automatisch null.

Die **synthetische, unvollständige** Testdatei
`tests/sample_responses/generation.json` enthält als Erzeugung nur
`wind_onshore`, `wind_offshore`, `solar`, `fossil_gas` und `biomass`, außerdem
`load` und `renewable_share_of_generation`. Sie belegt weder das aktuelle
Produktionsschema noch ist sie vollständig genug für einen Sensorwert.

Die über einen Suchindex zugängliche [Energy-Charts-Darstellung der öffentlichen
Erzeugung](https://www.energy-charts.info/charts/energy/chart.htm?l=en&c=DE&interval=year&source=public)
listete für Deutschland unter anderem Wasserkraft, Biomasse, Braun- und
Steinkohle, Öl, Kohlegas, Erdgas, Geothermie, Pumpspeicher, Sonstige,
erneuerbaren und nicht erneuerbaren Abfall sowie Wind und Solar. Diese
Jahresgrafik ist kein API-Payload und belegt weder die exakten API-IDs noch
die zum Screenshotzeitpunkt gelieferten Werte. Die
[API-Dokumentation](https://skmtc.dev/energy-charts/apis/energy-charts-api/docs/v2/public_power/get)
beschreibt dynamische Produktionsreihen in MW.

Die vom Anwender bereitgestellte Live-Antwort vom 14. Dezember 2026 enthält
für den letzten Datenpunkt um 15:45 Uhr MEZ die folgenden Erzeugungsreihen:

| Kategorie | MW |
|---|---:|
| Pumpspeicherverbrauch | -537,4 |
| Saldo Stromhandel | 5687,1 |
| Laufwasser | 1685,2 |
| Biomasse | 4619,5 |
| Braunkohle | 11093,9 |
| Steinkohle | 6561,8 |
| Öl | 471,7 |
| Kohlegas | 265,3 |
| Erdgas | 16960,9 |
| Geothermie | 13,2 |
| Speicherwasser | 25,6 |
| Pumpspeicherkraftwerke | 1091,8 |
| Sonstige | 221,9 |
| Abfall | 1506,0 |
| Wind Offshore | 3731,8 |
| Wind Onshore | 13150,7 |
| Solar | 179,2 |
| Systemlast | 71816,6 |
| Residuallast | 54754,9 |

Pumpspeicherverbrauch, Saldo Stromhandel, Last, Residuallast und beide
Erneuerbare-Anteilreihen werden nicht in die Erzeugungssumme aufgenommen.
Der Integrationscode bildet die Summe aus den 15 Produktionsreihen
`Laufwasser` bis `Solar`. Damit beträgt die Gesamterzeugung
**61.578,5 MW**. Die fünf eindeutig fossilen Reihen summieren sich zu
**35.353,6 MW**. Daraus folgt für diesen Datenpunkt eine Fossil-Untergrenze von
**57,41 %**.

Die Kategorien `others` und `waste` bleiben in der Gesamterzeugung enthalten,
werden aber nicht fossil gezählt. Bei `waste` kann die öffentlich gelieferte
Reihe erneuerbaren und nicht erneuerbaren Abfall enthalten; bei `others` ist
die Zusammensetzung nicht als eindeutig fossil oder erneuerbar auflösbar.
Deshalb kann die tatsächliche fossile Gesamtquote diesen Wert überschreiten.

Die erweiterte Integrationsdiagnose enthält unter `generation.series` die
tatsächlich vom Adapter zuletzt empfangenen Erzeugungs-IDs mit jeweils letztem
Wert und Zeitstempel, außerdem Abrufzeit, Quellenerzeugungszeit und Einheit.
Sie ist über **Einstellungen → Geräte & Dienste → Stromnetz Live → ⋮ →
Diagnose herunterladen** erhältlich. Sie enthält ausschließlich den letzten
Punkt jeder Reihe, keine Rohhistorie; unterschiedliche Zeitstempel dürfen nicht
für die gleiche Berechnung zusammengezogen werden. Die Daten stammen aus dem
letzten erfolgreichen Abruf, der bei Quellenausfall älter sein kann; der
Quellenstatus steht ebenfalls in der Diagnose. Persönliche Angaben vor dem
Weitergeben prüfen.

## Einordnung der IDs

| Gruppe | IDs | Behandlung |
|---|---|---|
| Erneuerbar | `hydro_run_of_river`, `biomass`, `geothermal`, `hydro_water_reservoir`, `wind_offshore`, `wind_onshore`, `solar`, `others_renewable`, `waste_renewable` | Erneuerbare Reihen; Wind und Solar sind Teil davon. |
| Eindeutig fossil | `fossil_brown_coal_lignite`, `fossil_hard_coal`, `fossil_oil`, `fossil_coal_derived_gas`, `fossil_gas` | Einzige Reihen im Zähler der Fossil-Untergrenze. |
| Unklar / gemischt | `others`, `waste`, `others_conventional`, `waste_non_renewable` | Nicht automatisch fossil. Nicht erneuerbar bedeutet nicht zwingend fossil. |
| Sonstige bekannte Erzeugung | `hydro_pumped_storage`, `nuclear` | Teil des Gesamtwerts, aber nicht fossil im Zähler. |
| Unbekannte ID | Jede nicht aufgeführte Erzeugungs-ID | Sperrt derzeit den gesamten Wert und alle Anteile, statt geraten oder weggelassen zu werden. |

Die Tabelle beschreibt die im Code bekannten Namen, **nicht** das aktuell
beobachtete Schema. Die Integrationsvalidierung verlangt zurzeit die
aggregierten Reihen `waste` und `others`; gemischte und aufgeschlüsselte
Varianten gleichzeitig werden wegen möglicher Doppelzählung zurückgewiesen.
Eine ausschließlich aufgeschlüsselte Antwort ist noch nicht freigegeben.

## Ursache der Nichtverfügbarkeit

Vor der Änderung setzte die gemeinsame Berechnung vollständige, bekannte,
gleichzeitige, nichtnegative und höchstens drei Stunden alte Reihen voraus.
Danach wurde der Fossilwert zusätzlich verworfen, sobald `waste` oder `others`
ungleich null war. Der Screenshot mit verfügbaren Wind-, Solar- und
EE-Werten ist mit dieser zusätzlichen Sperre vereinbar; sofern alle Werte auf
demselben Coordinator-Stand beruhen, ist mindestens eine der beiden Reihen
ungleich null. Ohne die tatsächliche Antwort oder Diagnose lässt sich nicht
belegen, welche Reihe und welcher Wert es war. Fehlende, unbekannte,
überlappende, nicht zeitgleiche oder veraltete Reihen sind weitere allgemeine
Gründe für Nichtverfügbarkeit.

## Berechnung und Probe

Die neue Berechnung verwendet ausschließlich die fünf explizit fossilen IDs:

```text
Fossil-Untergrenze [%] = 100 × Summe(eindeutig fossile Erzeugung)
                        / Summe(aller validierten Erzeugungsreihen)
```

Der Nenner enthält auch `waste` und `others`; diese werden nicht dem Zähler
zugeschlagen. Ein Ergebnis ist nur mit vollständigen, nicht überlappenden,
gleichzeitigen, nichtnegativen und frischen Werten sowie positivem Nenner
zulässig. Diese Regel liefert eine **Untergrenze**, keinen vollständigen
Fossilanteil: unklare Kategorien können fossile Anteile enthalten. Der Wert
ist nicht als `100 − EE-Anteil` zu verstehen.

Reproduzierbares **synthetisches** Beispiel aus dem Sensortest: Die 13
erforderlichen, eindeutig zugeordneten Reihen haben je 1 MW; zusätzlich
enthalten `waste` und `others` je 1 MW. Die fünf fossilen Reihen ergeben
5 MW, die Gesamterzeugung 15 MW und damit **33,33 %**. Vor der Änderung wäre
der Sensor wegen der beiden gemischten Reihen nicht verfügbar gewesen.
Das Beispiel ist kein Istwert der Nutzerinstallation.

Entity-ID, Einheit und State Class bleiben unverändert. Der angezeigte Name,
die Dashboard-Kachel und das Attribut `classification` kennzeichnen die
Untergrenze; `included_series` und `excluded_ambiguous_series` dokumentieren
die Einordnung. Bestehende Langzeitstatistiken werden nicht neu berechnet:
ältere Werte können wegen der geänderten Klassifikation anders definiert sein.

Erst anhand der erweiterten Diagnose oder einer vollständigen, zeitgleichen
API-Antwort lässt sich der konkrete aktuelle Wert der Installation nachrechnen.
