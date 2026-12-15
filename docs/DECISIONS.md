# Projektentscheidungen

## 2026-12-15: Fixturebasierte Implementierung Phase A–F

Die folgende Implementierung setzt die vorangegangene fachliche Freigabe um,
ohne eine Live- oder Rechtsprüfung vorzutäuschen:

- Grid Stress v2 ersetzt die Berechnungssemantik des bestehenden
  `grid_stress_index` ohne Entity-ID-Wechsel. Er benötigt Deutschland,
  positive Last, Residuallast und Nettoimport, zeitlich passende Last-/Flow-
  Daten (höchstens ein größeres Intervall auseinander) und Frequenz höchstens
  fünf Minuten alt. Unpassende Zeitstempel ergeben `unknown`, Confidence 0
  und `incompatible_input_age`; für andere Länder `country_reference_missing`.
  Die 75-GW-Referenz und Komponenten stehen als Attribute bereit. Alte
  Recorder-Werte sind nicht rückwirkend mit v2 vergleichbar.
- Forecast-Abrufe verwenden ausschließlich die Energy-Charts-Forecast-
  Endpunkte. Die Parser- und Fixture-Schnittstelle erwartet explizite
  Metadaten einschließlich `substitute`; eine unbekannte, fehlende oder
  ersetzte Forecast-Reihe wird nicht als gültig ausgegeben. Es gibt keinen
  Istwert-Fallback. Vier Requests je Aktualisierung können das erste Setup
  spürbar verzögern. Endpunkte, Antwortvertrag, Reihenabdeckung und Rechte
  sind nicht live verifiziert.
- CBPF wird ausschließlich als physikalischer Fluss interpretiert; keine
  kommerziellen Handelspläne und kein Quellenwechsel. Energy-Charts ist
  Standard bei neuen Setups; vorhandene ENTSO-E-Optionen bleiben bestehen.
  Vollständige Grenzwerte und gemeinsame Zeitstempel sind Pflicht. Live-
  Gebiete, Vorzeichen, Einheit und Rechte sind nicht bestätigt.
- Lokales Wetter über Bright Sky ist nur bei explizitem Opt-in und Auswahl
  dieser Quelle aktiv. Dabei werden die HA-Koordinaten an Bright Sky
  übertragen. Fehlende Messwerte bleiben leer; Messwerte älter als 90 Minuten
  erscheinen nicht als aktuell. Warnstufen werden nicht aus Severity-Text
  abgeleitet. Bright Sky/DWD-Datenvertrag, Lizenz und Limits sind nicht live
  verifiziert. DWD direkt sowie globales Energy Weather haben noch keinen
  aktiven Adapter und bleiben unbekannt.
- Die feste deutsche installierte Leistung im Energy-Weather-Modul ist ein
  vom Nutzer vorgegebener Referenzwert (Onshore 72,8 GW, Offshore 11,8 GW,
  Solar 122,7 GW), kein dynamischer Energy-Charts-Messwert. Die
  Energy-Weather-Berechnung bleibt bis zu Forecast- und Warnungsadapter
  unbekannt.
- Neue Views und Quellen-/Aktualitätsattribute sind ergänzt. AGSI+ und SMARD
  bleiben deaktiviert; bestehende Preis-Entities, IDs und historische
  Konfigurationen werden nicht umbenannt oder automatisch umgeschaltet.

## 2026-12-15: Energy Weather und technischer Umsetzungsbeginn

Fachlich freigegeben sind Prognosen, globales und lokales Wetter,
DWD-Warnungen, physikalische Stromflüsse, Importabhängigkeit, Grid Stress,
Dashboardansichten und Diagnosen. Fehlende Live-Antworten verhindern ihre
technische Vorbereitung nicht. AGSI+- und SMARD-Livezugriff sowie Live-
Lizenz- und DNS-Prüfung bleiben technisch blockiert; Adapter dürfen nicht
aktiviert werden. Fixtures sind keine echten Antworten oder Messwerte.

Globales Wetter ist **Energy Weather**, keine Temperatur-/Niederschlags-
Mittelung eines Landes und kein Hauptstadtwert. Es wird getrennt vom lokalen
HA-Wetter und mit eigenem Opt-in vorbereitet. `energy_weather_state` bewertet
Warnungen anhand ihrer Ereigniskategorie: Wind ab Stufe 3 oder ab Stufe 2 in
mindestens drei Bundesländern, Wasser (Dauer-/Starkregen oder Hochwasser)
ab Stufe 3 oder ab Stufe 2 in mindestens fünf Regionen; Schnee und Eis je
ab Stufe 3. Mehrere gleichzeitig aktive Risikokategorien ergeben
`multi_event`. Priorität: `multi_event`, `storm_risk`, `flood_risk`,
`snow_risk`, `ice_risk`, `dark_doldrum`, `high_wind`, `solar_high`,
`solar_low`, `normal`; Dürre bleibt mangels Pegeldaten unberechnet.

`dark_doldrum` verlangt für mindestens sechs Stunden unterbrechungsfrei EE-
Lastanteil < 25 %, Windleistung < 25 % und Solarleistung < 10 % der jeweils
installierten Leistung. Das vorbereitete Modell prüft diese Dauer ab dem
aktuellen Zeitpunkt; fehlen dafür Daten, bleibt dieser Zustand unbekannt.
`high_wind` gilt ab 60 % installierter Windleistung, `solar_high` ab 50 %
und `solar_low` unter 10 % nur von 08:00 bis vor 16:00 lokaler Zeit.
Eine bestätigte Risikolage höherer Priorität benötigt keine Dunkelflaute-
Prognose. Nicht zuordenbare Warnereignisse oder fehlende Warngebietsangaben
dürfen nicht als Entwarnung behandelt werden.

Der `energy_weather_score` ist `round(0.4 * wind + 0.4 * solar +
0.2 * warnung)`; zwischen Stützstellen wird linear interpoliert und an den
Enden begrenzt. Wind: 0/20/40/60/80 % → 0/25/50/75/100; Solar:
0/10/25/50/75 % → 0/25/50/75/100. Warnung: keine/Stufe 1/2/3/4 →
100/75/50/25/0. Alle erforderlichen Eingaben müssen vorliegen. Der Indikator
ist keine Wettervorhersage, Netzbewertung oder Verbrauchsempfehlung.

**Umsetzungsstand:** Analysefunktionen für das grüne Fenster, Energy Weather,
physikalische Flusssummen und das neue Stressmodell sind isoliert getestet,
aber noch nicht mit einer aktiven neuen Datenquelle verbunden. Inaktive
Vorbereitungs-Entities bleiben `unknown`; ihre Quelldiagnosen zeigen
`not_configured` oder `validation_required`. Globales/lokales Wetter lässt
sich getrennt vormerken. Ein optionaler AGSI+-Schlüssel kann hinterlegt,
geändert oder entfernt werden, aktiviert jedoch keinen Abruf. SMARD bleibt
ebenfalls inaktiv. Der bestehende Stressindex nutzt weiterhin Modell 1;
Umstellung und Kennzeichnung der Recorder-Historie sind noch offen.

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
