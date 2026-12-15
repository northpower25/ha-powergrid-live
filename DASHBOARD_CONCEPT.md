# Dashboardkonzept

Das Dashboard ist eine eigenständige, responsive Home-Assistant-Oberfläche.
Es übernimmt weder Code noch Assets der fachlichen Referenzwebsite. Die
Integration registriert ein eigenes Sidebar-Panel; eine manuelle
Lovelace-Konfiguration und zusätzliche HACS-Karten sind nicht erforderlich.
Ein nativer Lovelace-Dashboard-Editor ist für dieses Panel nicht vorhanden.

| Ansicht | Aktueller Inhalt |
|---|---|
| Übersicht | Frequenz, Abweichung, Last, Erzeugung, EE-Anteil und Preise; Quellen-/Coordinator-Status und Verlauf |
| Strommix | EE-, Wind- und Solaranteil sowie Fossil-Untergrenze; Recorder-Historie und Langzeitstatistik |
| Netzfrequenz | Messwert, Sollwert, Abweichung, Orientierungszonen und Verläufe |
| Markt | aktuelle/nächste Preise, verfügbare Day-Ahead-Reihe heute/morgen und Preisverlauf |
| Systemstatus | Diagnosen, letzte erfolgreiche Abrufe und verfügbares Datenalter |
| Stromflüsse (optional) | Physikalischer Gesamt-/Nettofluss, Importabhängigkeit, ausgewählte Nachbarländer und Verlauf |

Die genauen Grenzen, die Architektur, Ressourcenregistrierung, Migration und
Leistungsaspekte sind in [docs/DASHBOARD_IMPLEMENTATION.md](docs/DASHBOARD_IMPLEMENTATION.md)
beschrieben. Die [Mockups](docs/DASHBOARD_SCREENSHOTS.md) sind schematisch.
Der [Statistiküberblick](docs/LONG_TERM_STATISTICS.md) erklärt Recorder-
Voraussetzungen und die Eignung jeder Entität.

Empfehlungen, lokale Auswertungen und Karten bleiben zukünftige Themen; sie
werden nicht dargestellt oder durch erfundene Daten ersetzt. Fehlende
Messwerte und noch nicht veröffentlichte Preisintervalle bleiben unbekannt.

Die Stromflussansicht ist optional implementiert und benötigt einen
ENTSO-E-Token; API-/Nutzungsfreigabe bleibt ein offener Release-Gate. Für
Dashboard V2 sind zusätzlich Prognosen, Wetter, Nachhaltigkeit und Gasspeicher
vorgesehen. Diese Ansichten hängen von den Quellen- und Methodikfreigaben der
[Roadmap](ROADMAP.md) ab. Mobile Nutzbarkeit sämtlicher Diagramme und
Quellenangabe samt `last_update` für alle Sensoren sind noch zu prüfen und
gegebenenfalls umzusetzen.
