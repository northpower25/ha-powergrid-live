# Architekturkonzept

## Leitlinien und Datenfluss

Geplant ist eine lokale Home-Assistant-Custom-Integration mit der Domain `stromnetz_live`. Externe Anbieter liefern Daten; eine quellenbezogene Datenverwaltung bewertet Verfügbarkeit, Zeitbezug und Nutzungsrechte. Daraus entstehen normalisierte fachliche Zustände, die Sensorplattformen, Empfehlungen und ein getrenntes Dashboard konsumieren. Kein Frontend greift direkt auf fremde Quellen zu.

Quellen sind austauschbar, aber nur nach expliziter Prüfung von Definition, Lizenz, Raumbezug und Qualität. Ein Fallback wird nie als gleichwertig ausgegeben, wenn er etwas anderes misst. Zeitstempel der Messung, des Intervalls und des Abrufs sind zu unterscheiden. Alte Daten werden sichtbar als veraltet beziehungsweise nicht verfügbar gekennzeichnet; Null ersetzt keinen fehlenden Messwert.

## Geplante Bausteine

| Baustein | Verantwortung und Grenzen |
|---|---|
| DataUpdateCoordinator | Bündelt zugelassene Abrufe und stellt konsistente Zustände bereit. Unterschiedliche Quellen und Datenalter erfordern unabhängig bewertete Aktualisierungszyklen. |
| ConfigFlow | Führt über die Home-Assistant-Oberfläche durch die Einrichtung und prüft notwendige Eingaben und Berechtigungen. Keine Zugangsdaten in Dokumentation oder Protokollen. |
| OptionsFlow | Verwaltet später fachlich sinnvolle Optionen wie Regionen und Anzeigepräferenzen; externe Nutzungslimits bleiben verbindlich. |
| Diagnostics | Stellt redigierte Informationen zu Quellenstatus, Datenalter und Fehlern bereit. Geheimnisse, Standortdetails und personenbezogene Daten bleiben geschützt. |
| RepairFlow | Weist auf dauerhaft handlungsbedürftige Probleme wie ungültige Zugangsdaten oder nicht mehr unterstützte Konfiguration hin; vorübergehende Ausfälle erzeugen keine Reparaturflut. |
| Sensor Platform | Stellt numerische und beschreibende Mess-, Markt- und Prognosewerte gemäß [Entitätenmodell](ENTITY_MODEL.md) bereit. |
| Binary Sensor Platform | Stellt nur eindeutig definierte binäre Sachverhalte dar. Eine Warnung auf Basis eines Schwellenwerts ist keine amtliche Netzsicherheitsbewertung. |
| Dashboard Layer | Visualisiert Zustände und Zeitreihen getrennt von Datenbeschaffung und Berechnung. Es zeigt Zeitbezug, Datenqualität und Quellen. |
| Recommendation Engine | Leitet nachvollziehbare Hinweise aus verfügbaren Eingaben ab. Fehlende, alte oder nicht passende Eingaben unterdrücken betroffene Empfehlungen; es findet keine automatische Gerätesteuerung statt. |

## Qualitäts- und Betriebsaspekte

- Abrufhäufigkeit orientiert sich an Veröffentlichungstakt, Lizenz und Rate-Limits, nicht an der Bildschirmaktualisierung der Referenzseite. Bündelung, Zwischenspeicherung und begrenzte Wiederholungen reduzieren Last.
- Eine sekundengenaue Frequenzdarstellung kann Anbieter, Netzwerk, Recorder und Datenbank stark belasten; eine solche Funktion ist ohne gesonderte Prüfung nicht zugesagt.
- Messung, Prognose und Schätzung bleiben unterscheidbar. Handelsflüsse sind nicht automatisch physikalische Flüsse, Strombörsenpreise keine Endkundenpreise.
- Datenverlust, Zeitumstellungen, negative Preise, Vorzeichen bei Flüssen und nachträgliche Korrekturen müssen im späteren Entwurf berücksichtigt werden.
- Protokollierung und Diagnose vermeiden Zugangsdaten; Ausfälle einer Quelle dürfen andere unabhängige Daten nicht unbemerkt verfälschen.
- HACS- und Home-Assistant-Konformität werden erst mit einer ausführbaren Integration, Manifest, Metadaten und passenden Prüfungen nachgewiesen.

Konkrete Paketgrenzen, Schwellenwerte, Intervalle und Quellenauswahl werden nach abgeschlossener Quellenanalyse entschieden, nicht durch dieses Konzept vorweggenommen.
