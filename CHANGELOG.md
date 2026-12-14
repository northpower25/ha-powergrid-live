# Changelog

## Unreleased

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
