# v0.1.0-rc1 – Release Candidate

Dieser Release Candidate dient dem Test der ersten Energy-Charts-basierten Home-Assistant-Integration. Die API-Aufrufe und fachlichen Reihen wurden mit lokalen repräsentativen Fixtures getestet; ein Live-Abruf gegen den Anbieter wurde nicht verifiziert. Der Stand ist daher kein stabiler Produktions- oder Netzsicherheitsdienst.

## Enthaltene Entitäten

### Messwerte

- `sensor.stromnetz_live_grid_frequency` – Netzfrequenz in Hz, Messung bei Fraunhofer ISE in Freiburg.
- `sensor.stromnetz_live_grid_frequency_deviation` – Abweichung zur Nennfrequenz 50 Hz.
- `sensor.stromnetz_live_grid_frequency_updated` – Zeitstempel des letzten Frequenzmesspunkts (Diagnosekategorie).
- `sensor.stromnetz_live_generation_total` – Summe vollständig klassifizierter, zeitgleicher Erzeugungsreihen in MW.
- `sensor.stromnetz_live_renewables_share_generation` – EE-Anteil; bevorzugt die vom Anbieter gelieferte, zeitgleiche Anteilreihe, andernfalls sichere Berechnung.
- `sensor.stromnetz_live_wind_share_generation` – Windanteil an der Erzeugung.
- `sensor.stromnetz_live_solar_share_generation` – Solar-Anteil an der Erzeugung.
- `sensor.stromnetz_live_fossil_share_generation` – Untergrenze des Fossilanteils aus fünf eindeutig fossilen Kategorien. `others` und `waste` werden nicht automatisch fossil klassifiziert.
- `sensor.stromnetz_live_load` – aggregierte deutsche Lastreihe `load` in MW.
- `sensor.stromnetz_live_day_ahead_price` – aktueller DE-LU-Day-Ahead-Preis in EUR/MWh.
- `sensor.stromnetz_live_day_ahead_price_next_interval` – Preis des unmittelbar folgenden Intervalls in EUR/MWh.

### Diagnoseentitäten

Für `frequency`, `generation`, `load` und `price` werden jeweils Quellenstatus sowie letzter erfolgreicher Abruf bereitgestellt:

- `sensor.stromnetz_live_<quelle>_status`
- `sensor.stromnetz_live_<quelle>_last_success`

Diese acht Entitäten sind als Diagnose kategorisiert. Zusätzlich enthalten die Integrationsdiagnosen Quellenstatus, Fehler, Lastzeitstempel und Herkunft. Config-Entry-Daten und Antwortkörper werden nicht ausgegeben.

## Bekannte Einschränkungen

- **Keine Empfehlungen.** Die Integration schaltet keine Geräte und gibt keine Handlungsempfehlungen.
- **Keine Prognosen.** Insbesondere wird `forecast_load` nicht als Ist-Last ausgegeben.
- **Keine Import-/Export-Sensoren.** Grenzhandel und physikalische Flüsse sind nicht Teil dieses RC.
- **Fossilanteil als Untergrenze.** Die Entität zählt ausschließlich Braunkohle, Steinkohle, Öl, Kohlegas und Erdgas. `waste` und `others` bleiben im Nenner, werden aber nicht fossil gezählt. Die Anzeige kann daher unter der vollständigen fossilen Quote liegen. Vollständigkeitsschutz sperrt weiterhin den Wert bei fehlenden oder nicht zeitgleichen Erzeugungsreihen.
- **Vorläufige Frischegrenzen:** Frequenz höchstens 10 Minuten, Last und Erzeugung höchstens 3 Stunden, Preise nur innerhalb des Lieferintervalls. Das sind Integrationsgrenzen, keine Energy-Charts-SLAs; Daten können durch den Fünf-Minuten-Poll bis zum nächsten Coordinator-Lauf als veraltet fortbestehen.
- `load` wird auf Projektentscheidung aus der aktuell verfügbaren `/v2/public_power`-Reihe akzeptiert. Eine vollständige Bilanzdefinition und maximaler Veröffentlichungsverzug sind nicht vertraglich belegt. Gebiet ist Deutschland, nicht Haushalt oder lokales Verteilnetz.
- Der Coordinator aktualisiert Frequenz, Erzeugung/Last und Preis unabhängig. Ein Bereichsausfall lässt andere Daten gültig; bei vollständigem Ausfall schlägt der Zyklus fehl. Der letzte gültige Messwert bleibt intern erhalten, Sensoren blenden abgelaufene Werte aus.
- Day-Ahead-Preise sind Börsenpreise, keine Haushalts-Endpreise. Lizenz und Attribution müssen aus den API-Antworten stammen; tatsächliche Live-Lizenzantworten sind für diesen RC nicht geprüft.
- Die Beispielantworten sind repräsentative Testfixtures und keine live erhobenen Daten. Reale Serienabdeckung, Verfügbarkeit, Antwortlizenzen und Verhalten unter Anbieterlimits müssen Anwender testen.
- Es gibt kein mitgeliefertes Dashboard. Die Sensoren können in Home-Assistant-Standardkarten verwendet werden.

## Offene Punkte vor einem stabilen Release

- Live-Verifikation von Antwortschema, `load`-Definition, Frische, Serienabdeckung und Lizenz-/Attributionsfeldern.
- Prüfung der Übersetzungen, Entity-IDs und Wiederherstellung in der tatsächlich unterstützten Home-Assistant-Version.
- Anwenderfeedback zu Einrichtungsflow, Sensorverfügbarkeit und Diagnose.
- Vollständige HACS- und Home-Assistant-Releaseprüfungen.
