# Changelog

## Unreleased

- Energy-Charts-Forecast- und CBPF-Flusspfade fixture-basiert angeschlossen;
  neue Forecast-Entities, Best Green Window, Fluss- und
  Importabhängigkeitswerte ergänzt. Endpoint-Semantik und Lizenz sind nicht
  live verifiziert; fehlende oder ersetzte Forecast-Reihen bleiben unbekannt.
- Grid Stress v2 an Last, Frequenz, Residuallast und physikalische Flüsse
  angeschlossen. Zeitversetzte oder unvollständige Eingänge ergeben
  `unknown`; für Deutschland gilt die Referenzlast 75 GW. Die vorhandene
  Entity-ID bleibt, die Recorder-Historie ist semantisch nicht rückwirkend
  vergleichbar.
- Bright-Sky-Adapter für Opt-in-lokales Wetter und Wetter-Entities ergänzt.
  HA-Koordinaten werden nur bei aktiviertem lokalen Wetter übermittelt.
  Fehlende Felder bleiben unbekannt; direkte DWD-Warnstufen werden nur
  übernommen, wenn der Anbieter sie ausdrücklich als Stufe 1–4 liefert.
- Forecast-, Stromfluss-, Wetter-, Nachhaltigkeits- und Energy-Weather-
  Dashboardansichten ergänzt. Energy Weather und DWD direkt bleiben mangels
  Datenadapter unbekannt; AGSI+ und SMARD bleiben deaktiviert.
- Einrichtung um Land, Flussquelle und Wetterquelle erweitert. Bestehende
  Preis-Entity-IDs bleiben unverändert; es gibt keine Alias-Entities und
  keinen automatischen Quellenwechsel.
- Sensoren und Forecast, Stromfluss, Wetter, Datenschutz und
  Aktualitätsgrenzen dokumentiert; nicht live validierte Datenverträge sind
  ausdrücklich als solche markiert.
- CO₂-Intensität der klassifizierten öffentlichen Erzeugung mit Diagnose
  ungeklärter Kategorien und Confidence-Begrenzung; Importe ausgeschlossen.
- Neue berechnete EE-Lastquote und Differenz zur Anbieterquote mit abgestufter
  Confidence, zeitgleichen Eingaben und Dashboardanzeige. Bestehende
  Sensoren und deren IDs bleiben unverändert.
- Nutzerentscheidungen zu Quellen, Phasen und späteren Analysemodellen
  dokumentiert; neue Quellen sind noch nicht angebunden.
- Neues Modul `analysis.py` und Analyse-Sensoren für Preis-Rang, Tagesminimum/-maximum, günstigste/teuerste Stunde, günstigste 3 Stunden und negatives Preisfenster (`binary_sensor`). Nur Analysewerte, keine Empfehlungen; die Recommendation Engine bleibt deaktiviert.
- Marktansicht des Panels um diese Werte erweitert.

## v0.1.0-rc1

Erster testbarer Release Candidate der Home-Assistant-Integration.

### Enthalten

- Energy-Charts-v2-Abfrage für Netzfrequenz, öffentliche Erzeugung/Anteile, Last und DE-LU-Day-Ahead-Preise.
- Unabhängiger Coordinator-Status pro Datenbereich; erfolgreiche Werte bleiben bei Teilausfällen erhalten.
- MVP-Sensoren und Diagnosewerte gemäß [RELEASE_NOTES.md](RELEASE_NOTES.md).
- Konfigurationsflow ohne Zugangsdaten, Fehlerbehandlung, Herkunfts-/Zeitstempel und redigierte Diagnosen.

### Einschränkungen

- Keine Empfehlungen, Prognosen, Import-/Export-Sensoren oder ausgelieferten Dashboards.
- Siehe [bekannte Einschränkungen](RELEASE_NOTES.md#bekannte-einschränkungen).
