# Roadmap

Alle Meilensteine sind geplant; die vorhandenen Dokumente sind eine Arbeitsgrundlage und keine abgeschlossene Implementierung. Umfang und Reihenfolge können sich durch Rechte, Datenqualität und Home-Assistant-Vorgaben ändern.

| Meilenstein | Ergebnis und Abnahmekriterien |
|---|---|
| M1 Datenquellenanalyse | Zielseite direkt sichten und Kategorien inventarisieren; Datenreihen, räumliche Abdeckung, Herkunft, Zeitauflösung, Aktualität, API-Zugang, Limits und Lizenzen anhand aktueller Originalquellen verifizieren. Offene Punkte und nicht verfügbare Werte dokumentieren. |
| M2 Architektur | Quellenbezogene Datenverträge und Qualitätszustände, Datenfluss, Fehler- und Datenschutzkonzept sowie Entitäten und Entscheidungen überprüfen; Risiken und Kompatibilität mit Home Assistant festhalten. |
| M3 Basisintegration | Erst dann ein installierbares Integrationsgerüst mit Manifest, Einrichtung, Optionen, Koordination, Diagnose und angemessenen Reparaturhinweisen entwickeln und testen. Keine nicht freigegebenen Quellen anbinden. |
| M4 Sensoren | Freigegebene Datenquellen schrittweise anbinden; Entitäten mit korrekten Einheiten, Zeitstempeln, Verfügbarkeit und Zuordnung bereitstellen. Quellenausfälle und Korrekturen testen. |
| M5 Empfehlungssystem | Regeln, Eingaben, Grenzen und Erklärungen definieren; veraltete oder ungeeignete Daten ausschließen. Empfehlungen bleiben unverbindlich und schalten keine Geräte. |
| M6 Dashboard | Responsives Dashboard auf Basis verfügbarer Entitäten gestalten; Datenalter, Herkunft, Schätzungen und Barrierefreiheit prüfen. Keine geschützten Assets ohne Erlaubnis übernehmen. |
| M7 HACS Release | Manifest, Metadaten, Dokumentation, Lizenzen, Home-Assistant-Kompatibilität, CI und HACS-Prüfungen erfüllen; versioniertes GitHub-Release veröffentlichen. |
| M8 Langzeitpflege | API- und Lizenzänderungen, Kompatibilität, Abhängigkeiten, Fehlermeldungen, Sicherheit und Dokumentation fortlaufend überwachen und Releases pflegen. |

Ein erfolgreicher Meilenstein ersetzt keine fortlaufende Überprüfung der Quellenbedingungen. Die aktuelle Projektbasis erfüllt weder M3 noch die Installationsvoraussetzungen von M7.
