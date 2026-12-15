# Projektentscheidungen

## 2026-12-15: Methodik und Migration

Diese Entscheidungen ersetzen ältere, widersprechende Pläne, nicht bereits
implementierte Funktionalität. Preis-Entities bleiben unverändert; keine
Aliase und keine automatischen Quellenwechsel.

**Reihenfolge:** A Foundation/Release, B Stromflüsse, C Prognosen,
D Nachhaltigkeit, E Wetter, F Grid Stress Index, G Gasspeicher,
H Energiemärkte. Jede Phase benötigt Adapter, Sensoren, Tests, Dashboard,
Dokumentation, Migrationsbetrachtung und Changelog. Nicht verifizierbare
neue Quellen bleiben deaktiviert und sollen als `not configured` erkennbar
sein; dies ändert nicht nachträglich die bestehenden Quelleneinstellungen.

**Stromflüsse:** Energy-Charts ist als primäre Quelle vorgesehen; nur
physikalische Flüsse. Bei Neueinrichtungen Energy-Charts vorwählen und eine
explizite Quellenwahl anbieten; existierende ENTSO-E-Konfigurationen und
deren Entitäten bleiben unverändert. Kein automatischer Wechsel.
`net_import = max(import - export, 0)`, Importabhängigkeit
`net_import / load * 100`. Der Energy-Charts-Adapter ist noch nicht umgesetzt.

**Prognosen:** ausschließlich Energy-Charts-Forecast, niemals Istwerte als
Prognose. Das geplante „Best Green Window“ ist das vollständige dreistündige
Fenster mit dem höchsten prognostizierten EE-Anteil an der Last. Das
existierende günstigste Preisfenster bleibt davon getrennt.

**Nachhaltigkeit:** Implementierungsreihenfolge CO₂-Intensität, berechnete
EE-Lastquote, fossile Abhängigkeit, Importabhängigkeit, Eco Score. Die
EE-Lastquote und eine auf klassifizierte Erzeugung beschränkte CO₂-Intensität
verwenden bereits vorhandene Daten. Faktoren in
gCO₂eq/kWh: Wind 12, Solar 45, Wasser 4, Biomasse 230, Gas 490,
Steinkohle 820, Braunkohle 1100, Sonstige 500. Geplante CO₂-Intensität:
Summe aus Energieträgeranteil mal Faktor. Für bekannten Importmix dessen
gewichtete Intensität berücksichtigen; bei unbekannter Herkunft Importe
ausklammern und Confidence auf maximal 50 begrenzen. Das umgesetzte Modell
schließt Importe stets aus, da kein Importmix verfügbar ist; es beschreibt
klassifizierte öffentliche Erzeugung, nicht den Verbrauchsmix. Quellenseitige
Bilanzgrenzen und Vollständigkeit sind weiterhin nicht live verifiziert.

Für die CO₂-Berechnung erhalten Abfall, Sonstige, Öl, Kohlegas,
Pumpspeicher und Kernkraft keine pauschale Zuordnung zum Faktor „Sonstige“.
Wenn die Summe nicht zugeordneter Kategorien mehr als 1 % der Gesamterzeugung
ausmacht, ist der Wert `unknown`, die Confidence 0 und
`diagnostic_reason` gleich `unmapped_generation_categories`. Andernfalls ist
die Berechnung `Summe(Leistung * Faktor) / klassifizierte Erzeugung`
mit maximaler Confidence 75 zulässig. Die Attribute
`classified_generation_mw`, `unmapped_generation_mw` und
`unmapped_generation_share` legen die Abdeckung offen;
`calculation_method` ist `classified_generation_only`. Bei unbekannter
Importherkunft gilt zusätzlich die strengere Obergrenze 50. Für Version 1.0
ist eine gesonderte Methodikentscheidung zu diesen Kategorien erforderlich.
Weitere nicht zugeordnete Kategorien wie Geothermie bleiben ebenfalls ohne
Faktor und zählen zum ungeklärten Anteil.

Die bestehende Anbieterentität `renewables_share_load` bleibt unverändert.
Neu: `calculated_renewables_share_load` = `generation_total *
(renewables_share_generation / 100) / load * 100`. Die Eingänge müssen aus
dem gleichen Intervall stammen und die Last positiv sein. Die Erzeugungsquote
muss vom Anbieter stammen, nicht aus Kategorien rekonstruiert sein. Die
Differenz `renewables_share_load_delta` ist die berechnete Quote minus
Anbieter-Lastquote, in Prozentpunkten und nur bei gleichem Zeitstempel.
Fehlende Eingaben ergeben `unknown`. Keine neuen API-Abrufe.

**Geplanter Eco Score:** Fossilabhängigkeit = `(Gas + Braunkohle +
Steinkohle) / Last * 100`. Teilwerte werden zwischen den Stützstellen linear
interpoliert und außerhalb begrenzt:

| Teilwert | Eingabe → Score |
|---|---|
| Carbon | 100 → 100, 300 → 75, 500 → 50, 700 → 25, 900 → 0 gCO₂eq/kWh |
| Erneuerbare | 0 → 0, 25 → 25, 50 → 50, 75 → 75, 100 → 100 % |
| Fossil | 0 → 100, 25 → 75, 50 → 50, 75 → 25, 100 → 0 % |
| Import | 0 → 100, 10 → 75, 20 → 50, 40 → 25, 60 → 0 % |

`round(0.40 * Carbon + 0.25 * Erneuerbare + 0.20 * Fossil + 0.15 * Import)`,
auf ganze Zahlen. Der Score verwendet die **berechnete** EE-Lastquote.
Last, erneuerbare Erzeugung, Gas, Braun- und Steinkohle sind Pflicht; zudem
müssen für die vollständige Formel auch CO₂- und Importteilwert vorhanden
sein. Fehlende Eingaben sind kein Nullwert. Der Eco Score ist noch nicht
implementiert.

**Grid Stress:** Die Umstellung der bestehenden Entität auf ein neues Modell
wurde ausdrücklich als Semantikänderung freigegeben. Bestehende Recorder-
Werte und bisherige Optionen müssen vor Umsetzung migriert bzw. als nicht
vergleichbar gekennzeichnet werden. Gewichte: 40 % Last, 25 %
Importabhängigkeit, 20 % Frequenzabweichung, 15 % Residuallast.
Lastkomponente `clip(Last / 75 GW * 100)`. Die ursprünglich angegebenen
Import-, Frequenz- und Residuallast-Scores sind umzukehren, sodass höhere
Belastung den Index erhöht: Import `100 - ImportScore`, Frequenz `100 -
FrequencyScore` mit Stützstellen 0 mHz → 100, 50 mHz → 50, 200 mHz → 0;
Residual `clip(ResidualLoad / Load * 100)`. Ergebnis 0–100,
„Analyseindikator. Keine amtliche Netzbewertung. Keine Netzampel.“
Das neue Modell ist noch nicht implementiert.

**Confidence:** Minimum aus Vollständigkeit (alle Pflichtwerte 100, sonst 0)
und stufenweiser Frische: Datenalter bis einschließlich 1/2/4/8 erwarteter
Updateintervalle → 100/75/50/25; darüber 0. Keine Interpolation. Für die
neuen EE-Entitäten wird das Fünf-Minuten-Coordinatorintervall verwendet;
ab mehr als 40 Minuten ist die Berechnung unbekannt. Das kann bei
verzögert veröffentlichten Daten häufig vorkommen. Confidence ist ein grober
Qualitätsindikator, keine Wahrscheinlichkeit.

**Wetter:** globaler Kontext für ein ausgewähltes Land und lokaler Kontext,
jeweils Opt-in; DWD primär, Bright Sky sekundär, aber kein automatischer
Quellenwechsel. Warnstufen 1–4 nach bestätigter DWD-Semantik; räumliche
Abdeckung und Definition landesweiter Werte vor Umsetzung klären.

## 2026-12-14: Energy-Charts-Last im MVP

Für `sensor.stromnetz_live_load` wird die aktuell in `/v2/public_power?country=de` verfügbare Reihe `load` akzeptiert. Sie ist von der Lastprognose getrennt und erfüllt den gewünschten praktischen Anwendungsfall. Die Entscheidung erlaubt eine spätere Umstellung auf eine andere explizit gewählte Quelle; ein automatischer Quellenwechsel ist nicht implementiert.

Die fachlichen Einschränkungen aus [LOAD_VERIFICATION.md](LOAD_VERIFICATION.md) bleiben bestehen: Die genaue Bilanzabgrenzung und ein maximaler Datenverzug sind im bereitgestellten API-Vertrag nicht ausreichend dokumentiert. Die Entscheidung ist eine bewusste Akzeptanz dieser Unsicherheit, keine neue Anbieterbestätigung. Der Wert ist eine bundesweite, gegebenenfalls verzögert veröffentlichte Last in MW und weder ein Haushaltswert noch eine lokale Netzlast. `residual_load` und Forecast sind kein Ersatz.

Der Adapter verwendet den bestehenden Erzeugungsabruf und erzeugt keinen zusätzlichen Netzwerkaufruf. Herkunft, Zeitstempel, Datenalter und separater Laststatus bleiben nachvollziehbar. Fehlende, ungültige oder veraltete Last wird nicht durch Null oder eine Prognose ersetzt.
