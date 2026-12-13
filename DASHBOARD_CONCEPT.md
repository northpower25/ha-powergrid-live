# Dashboardkonzept

## Ziel und Lieferumfang

Das Dashboard ist eine eigenständige, für Home Assistant und unterschiedliche Bildschirmgrößen optimierte Darstellung; es kopiert weder die Website noch deren Code, Logos, Grafiken oder Layout. Es konsumiert ausschließlich bereitgestellte HA-Entitäten beziehungsweise eine später definierte HA-Schnittstelle für Zeitreihen; Browser und Cards rufen keine Primärquellen direkt ab. Das vorliegende Konzept ist noch kein installiertes Dashboard.

Für die spätere Integration vorgesehen sind lokalisierte Entitäten und Zustands-/Diagnosetexte sowie eine **optionale, dokumentierte Beispiel-Dashboardkonfiguration mit HA-Standard-Cards**. Sie soll mit dem Kernumfang funktionieren und keine benutzerdefinierten Karten voraussetzen. Einrichtung und Anpassung erfolgen ausdrücklich durch Nutzende; keine automatische Installation oder Überschreibung vorhandener Dashboards. Beispiele für optionale erweiterte Diagramme oder Karten können gesondert dokumentiert werden, sobald deren Abhängigkeiten und Rechte geklärt sind; sie gehören nicht zu den Voraussetzungen des Kern-Dashboards. Eine neue Custom Card, ein Kartenserver und ein eigenes Frontend sind nicht zugesagt.

## Struktur

| View | Cards und Visualisierungen | Aussagegrenzen |
|---|---|---|
| **Überblick** | Tile-/Entities-Cards für Frequenz, Last, Erzeugung, EE-Anteil und Preis; kompaktes Empfehlungspanel, History Graph für ausgewählte aktuelle Werte und Quellenstatus. | Datenstand und Gebiet direkt bei Kennzahlen; fehlende Werte bleiben unbekannt. |
| **Strommix und Last** | Kennzahlen je Erzeugungsart; Verlaufsdiagramme für Erzeugung, Last und EE-Anteile. Ein gestapeltes Mix-Diagramm nur, wenn eine geeignete verfügbare Darstellung und kompatible Reihen vorliegen. | Erzeugungs- und Lastquote getrennt; Einheiten und fehlende Kategorien ausweisen. |
| **Netz und Austausch** | Frequenzverlauf mit Messort; Import/Export und Netto-Saldo als Richtungskarten und Verlauf; regionaler Netzstatus nur bei passender Abdeckung. | Handels- und physikalische Flüsse getrennt. Regionale Ampel und Frequenz sind keine bundesweite Sicherheitsbewertung. |
| **Markt und Prognosen** | Aktueller und nächster Börsenpreis, Preisverlauf einschließlich negativer Werte; Prognosekurven für Last und EE sowie Zeitfenster, soweit verfügbar. | Börsenpreis ist kein persönlicher Tarif. Prognoseerstellungszeit, Zielintervall und Messung/Prognose unterscheiden. |
| **Empfehlungen** | Panel pro globaler und lokaler Handlung: Status, Priorität, Begründung, Score, Confidence, Zeitraum, Geltungsbereich und Datenstand; Konflikte und Gründe für `unavailable` sichtbar. | Keine Aktions- oder Schaltflächen als implizite Automatik; Hinweise sind unverbindlich und keine Preis- oder Komfortgarantie. |
| **Lokaler Kontext und Karte** | Nach Opt-in Wetter und verfügbare PV-/Windprognosen, regionale Hinweise; optionale Karte mit geeignet freigegebenen Metadaten und Quellenhinweisen. | HA-Standort ist nicht automatisch ein Anlagenstandort. Anlagenmarker zeigen keine gemessene Leistung; keine Karte ohne geeignete Daten und zulässige Kartengrundlage. |
| **Quellen und Diagnose** | Entities-Cards für Verfügbarkeit, Datenalter, Herkunft, Abdeckung, Lizenz-/Namenshinweise und letzte Fehler; Detailansicht für eingeschränkte Empfehlungen. | Keine Zugangsdaten oder exakten Koordinaten in Diagnoseausgaben; Fehler nicht als Null darstellen. |

Die Auswahl passender Standard-Cards hängt von den später tatsächlich verfügbaren Entitäten und der unterstützten HA-Version ab. Ein History Graph zeigt Recorder-Historie, keine automatisch gespeicherte Zukunftsprognose. Für Prognosekurven ist zunächst eine geeignete, begrenzte Zeitreihenschnittstelle samt Darstellung zu wählen; bis dahin Einzelwerte und gültige Zeitfenster zeigen. Auch Karten, gestapelte Diagramme und Empfehlungspanels sind Konzepte, keine Zusage, dass HA-Standard-Cards alle gewünschten Funktionen ohne weitere Mittel abdecken.

## Darstellung und Interaktion

- **Mobil:** einspaltig, wichtigste Kennzahlen und Empfehlungen zuerst, lesbare Beschriftungen und ausreichend große Touch-Ziele.
- **Tablet/Desktop:** bei Platz mehrere Spalten und größere Verläufe; gleiche fachliche Informationen wie mobil.
- **Barrierefreiheit:** Kontrast in Hell-/Dunkelmodus; Zustände zusätzlich zu Farbe mit Text und Symbol vermitteln. Eine Ampel nur bei definierter regionaler Bedeutung.
- **Zeitreihen:** Achsen, Einheit, Gebiet, Zeitzone, Intervall und Legende anzeigen; Messung, Prognose und Schätzung unterscheiden, Lücken nicht als Null zeichnen. Verlauf und Prognose dürfen nicht durch unbeschränkt wachsende Entity-Attribute erkauft werden.
- **Verfügbarkeit:** Veraltet, außerhalb der Abdeckung, nicht freigegeben und ausgefallen unterscheiden, soweit bekannt. Bei fehlenden optionalen Daten den Rest des Dashboards nutzbar lassen.
- **Karten und Datenschutz:** Standortdarstellung und Übermittlung an Karten-/Kacheldienste gesondert offenlegen; nur nach ausdrücklicher Entscheidung und mit geprüften Nutzungsbedingungen, Attribution und vertretbarem Datenvolumen.

Konkrete Schwellen, zulässige Datenprodukte, Darstellungs- und Abfragekosten werden im Rahmen der Umsetzung geprüft. Häufige Datenupdates und umfangreiche Karten können Netzwerk, Gerät und Recorder belasten.
