# Dashboardkonzept

Das Dashboard ist eine eigenständige, responsive Home-Assistant-Oberfläche.
Es übernimmt weder Code noch Assets der fachlichen Referenzwebsite. Die
Integration registriert ein eigenes Sidebar-Panel; eine manuelle
Lovelace-Konfiguration und zusätzliche HACS-Karten sind nicht erforderlich.
Ein nativer Lovelace-Dashboard-Editor ist für dieses Panel nicht vorhanden.

| Ansicht | Aktueller Inhalt |
|---|---|
| Energiezentrale | Frequenz, Last, Erzeugung, EE-Anteil, Preise, experimentelle Indikatoren und Status; Verlauf von Last und Erzeugung sowie optional Import und Export |
| Strommix | Leistungen und Anteile gruppiert nach Erneuerbaren, fossiler Untergrenze und weiterer Erzeugung; Recorder-Historie und Langzeitstatistik |
| Netzfrequenz | Messwert, Sollwert, Abweichung, Orientierungszonen und Verläufe |
| Markt | aktuelle/nächste Preise, verfügbare Day-Ahead-Reihe heute/morgen und Preisverlauf |
| Systemstatus | Diagnosen, letzte erfolgreiche Abrufe und verfügbares Datenalter |
| Stromflüsse (optional) | Physikalischer Gesamt-/Nettofluss, Importabhängigkeit, ausgewählte Nachbarländer und Verlauf |
| Prognosen | Energy-Charts-Forecast-Werte und Best Green Window; Datenvertrag nicht live verifiziert |
| Wetter | Opt-in-lokale Bright-Sky-Werte und Status; DWD direkt bleibt unbekannt |
| Global Energy Weather | Forecast-/Warnungskontext und Score-Entities; bis zum globalen Warnungsadapter unbekannt |
| Nachhaltigkeit | CO₂-Intensität klassifizierter Erzeugung und berechnete EE-Lastquote |
| Gasspeicher | Inaktive AGSI+-Status- und Vorbereitungs-Entities |

Die genauen Grenzen, die Architektur, Ressourcenregistrierung, Migration und
Leistungsaspekte sind in [docs/DASHBOARD_IMPLEMENTATION.md](docs/DASHBOARD_IMPLEMENTATION.md)
beschrieben. Die [Mockups](docs/DASHBOARD_SCREENSHOTS.md) sind schematisch.
Der [Statistiküberblick](docs/LONG_TERM_STATISTICS.md) erklärt Recorder-
Voraussetzungen und die Eignung jeder Entität.

Empfehlungen und Karten bleiben zukünftige Themen; sie werden nicht
dargestellt oder durch erfundene Daten ersetzt. Fehlende Messwerte und noch
nicht veröffentlichte Preisintervalle bleiben unbekannt.

Die Stromflussansicht ist optional und folgt der gewählten Quelle; die
CBPF-Live- und Nutzungsfreigabe bleibt offen. CSS-Layouts sind responsiv
definiert, aber echte Home-Assistant-Viewport-Tests für Desktop, Tablet und
Mobile sowie Quellen-/`last_update`-Abnahme bleiben Release-Gates. Forecast-
und Wetterwerte gelten nicht als live verifiziert.
