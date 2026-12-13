# ha-powergrid-live

Konzept für eine zukünftige, HACS-kompatible Home-Assistant-Integration, die Informationen von [Stromnetz Live](https://stromnetz-live.de/) möglichst vollständig und detailgetreu im eigenen Zuhause erlebbar macht. Das Projekt ist unabhängig vom Betreiber der Website.

## Projektphase

**Konzept und Quellenanalyse:** Dieses Repository enthält ausschließlich Projektstruktur, Architektur, Datenquellenanalyse und Entwicklungsrichtlinien. Es gibt weder eine installierbare Integration noch Sensoren, API-Anbindungen oder ein Dashboard. Insbesondere fehlen das Home-Assistant-Manifest und eine veröffentlichte HACS-Version. Eine Installation über HACS ist derzeit nicht möglich.

## Geplanter Funktionsumfang

- Netzfrequenz, Strommix, Erzeugung, Verbrauch, Grenzflüsse und verfügbare Marktdaten.
- Einordnung von Netzsituation, Emissionen, Preisentwicklung und Prognosen mit nachvollziehbarer Herkunft und Aktualität.
- Erklärbare, unverbindliche Empfehlungen sowie ein responsives Dashboard für Mobilgeräte, Tablets und Desktop.
- Einrichtung und Optionen über Home Assistant, Diagnose und datensparsame Fehlerbehandlung.

Der tatsächliche Umfang hängt von Datenverfügbarkeit, Nutzungsrechten, räumlicher Abdeckung und technischen Grenzen ab. Werte verschiedener Quellen sind nicht automatisch gleich aktuell oder methodisch vergleichbar.

## Nicht-Ziele

- Keine Steuerung kritischer Infrastruktur, keine Netzschutz- oder Sicherheitsfunktion und keine verbindliche Netzstabilitätsbewertung.
- Keine Anlageberatung, Tarifgarantie oder automatische Schaltung von Geräten durch das Projekt.
- Keine ungeprüfte Übernahme geschützter Inhalte, Logos oder eines nicht freigegebenen Website-APIs.
- Keine Zusage sekundengenauer Werte oder vollständiger Nachbildung nicht öffentlich verfügbarer Daten.

## Dokumentation

- [Datenquellen und Recherche](SOURCES.md) · [Architektur](ARCHITECTURE.md) · [Entitätenkonzept](ENTITY_MODEL.md)
- [Dashboardkonzept](DASHBOARD_CONCEPT.md) · [Roadmap](ROADMAP.md)
- [Entwicklung](DEVELOPMENT.md) · [Mitwirken](CONTRIBUTING.md)

Der Projektcode steht unter der [MIT-Lizenz](LICENSE). Für Daten, Marken und Inhalte Dritter gelten deren eigene Bedingungen.
