# Changelog

## Unreleased

- Rechenmodelle für grünes Zeitfenster, Energy Weather, physikalische Flüsse
  und Grid Stress vorbereitet; keine neuen Livequellen angeschlossen.
- Inaktive Prognose-/Wetter-/Gasspeicher-Entities und Dashboardansichten,
  getrennte Wetter-Vormerkung und optionale AGSI+-Schlüsselverwaltung.
  SMARD und AGSI+ bleiben deaktiviert; bestehender Stressindex unverändert.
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
