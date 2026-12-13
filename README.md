# ha-powergrid-live

Eigenständige Home-Assistant-Integration für netz- und energiewirtschaftliche Informationen aus freigegebenen Primärdatenquellen. [Stromnetz Live](https://stromnetz-live.de/) ist ausschließlich fachliche Referenz; das Projekt ist unabhängig vom Betreiber der Website.

## Projektphase

**Basisintegration:** Die Integration besitzt ein Home-Assistant-Manifest, lässt sich über einen einfachen Config Flow einrichten und stellt Diagnoseinformationen bereit. Es werden derzeit keine externen Datenquellen abgefragt; es gibt noch keine Sensorplattformen, Sensorwerte oder ausgelieferten Dashboards. Ein HACS-Release ist noch nicht veröffentlicht.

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
- [MVP-Definition](MVP.md) · [Energy-Charts-Implementierungsplan](docs/IMPLEMENTATION_PLAN.md)
- [Entwicklung](DEVELOPMENT.md) · [Mitwirken](CONTRIBUTING.md)

Der Projektcode steht unter der [MIT-Lizenz](LICENSE). Für Daten, Marken und Inhalte Dritter gelten deren eigene Bedingungen.
