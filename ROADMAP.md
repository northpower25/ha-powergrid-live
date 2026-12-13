# Roadmap

Die [Quellenanalyse](SOURCES.md) ist für die aktuelle Projektphase ausreichend abgeschlossen; unbekannte Website-Interna oder eine vollständige Direktanalyse der Website sind keine Voraussetzung für die Architektur oder die Implementierung. Die gegenteilige pauschale Bedingung im Abschnitt „Entscheidung vor Implementierung“ der Quellenanalyse ist durch diese Projektentscheidung überholt. Für **jede konkret anzubindende Quelle und Datenreihe** bleiben aktuelle Originalprüfung und Freigabe Pflicht. Einzelne gesperrte Datenreihen blockieren nicht andere, unabhängig freigegebene Funktionen.

| Meilenstein | Ergebnis und Abnahmekriterien |
|---|---|
| M1 Grundlagen und Quellenanalyse – für diese Phase ausreichend | Fachliche Kategorien und Kandidaten in `SOURCES.md` dokumentiert; unbekannte Website-Endpunkte und -Berechnungen sind kein Hindernis. Rechte, technische Nutzbarkeit und Datenqualität sind damit nicht pauschal bestätigt. |
| M2 Fach- und Architekturkonzept – dokumentiert | Tier-1-/Tier-2-Rollen, Datenverträge und Qualitätszustände, globale und lokale Empfehlungen, Entitäten und Dashboard in den zugehörigen Konzeptdokumenten beschrieben. Regeln und Schwellen sind Entwurf, keine validierte Implementierung. |
| M3 Quellenfreigabe und Basisintegration | Für jede erste Datenreihe Endpunkt, Zugriff, Bedingungen, Limits, Semantik und Datenschutz beim Anbieter prüfen. Danach installierbares Grundgerüst mit Einrichtung, Koordination und redigierter Diagnose erstellen und unabhängig von späteren Quellen testen. |
| M4 Operative Daten und Analyse | Freigegebene Tier-1-Quellen schrittweise anbinden; Einheiten, Raum- und Zeitbezug, Datenalter, Revisionen und Ausfälle testen. Nettoflüsse, EE-Anteile sowie definierte Last- und Trendindikatoren nur aus kompatiblen Eingaben berechnen. |
| M5 Lokaler Kontext und Empfehlungen | Opt-in für Standortverwendung; passende Daten und regionale Abdeckung prüfen. Regeln, Gewichtungen, Confidence und Schwellen anhand realer Daten begründen und versionieren; fehlende Eingaben, Ablauf, Konflikte, Prognosen und Datenschutz testen. Keine automatische Schaltung. |
| M6 Stammdaten und Dashboard | Lizenzierte, reproduzierbar aufbereitete optionale regionale Datensätze statt Vollimport je Installation prüfen. HA-Standard-Cards und optionale Beispielkonfiguration erstellen; Kartenrechte, Prognose-Zeitreihen, Datenalter, Barrierefreiheit und mobile Darstellung prüfen. |
| M7 HACS-Release | Tatsächliche Integration, Manifest, Metadaten, Lizenzen, Dokumentation, HA-Kompatibilität, CI und HACS-Prüfungen erfüllen; versioniertes Release veröffentlichen. |
| M8 Langzeitpflege | API- und Lizenzänderungen, Aktualität von Stammdaten, Kompatibilität, Abhängigkeiten, Fehler, Sicherheit und Dokumentation fortlaufend überwachen. |

M1/M2 beschreiben den Dokumentationsstand, nicht die Freigabe aller Datenquellen. Die aktuelle Projektbasis erfüllt weder M3 noch die Installationsvoraussetzungen von M7. Phasen können unabhängig dort voranschreiten, wo ihre jeweiligen Eingaben und Rechte geklärt sind.
