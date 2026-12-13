# Dashboardkonzept

## Ziel und Grenzen

Ein später mitgeliefertes Dashboard soll die informationsreiche, karten- und diagrammorientierte Anmutung von [Stromnetz Live](https://stromnetz-live.de/) aufgreifen, ohne deren Code, Logos, Grafiken oder konkrete Gestaltungselemente ungeprüft zu kopieren. Eine vollständige Sichtprüfung der Zielseite steht aus. Das Dashboard ist eine eigenständige Home-Assistant-Darstellung und wird nicht automatisch installiert oder konfiguriert.

## Views und Cards

| View | Geplante Cards und Diagramme |
|---|---|
| Überblick | Kennzahlen für Frequenz, Erzeugung, Last, Erneuerbarenquote, Preis und Datenalter; Mix-Balken und Zeitverlauf; regionale Ampel nur bei gültiger Abdeckung. |
| Strommix | Gestapelte Zeitreihe nach Erzeugungsart, aktuelle Leistungswerte und Anteile. Erzeugungs- und Verbrauchsquote getrennt ausweisen. |
| Netz und Austausch | Frequenzverlauf, klar begrenzte regionale Netzampel und Im-/Export mit Richtung; Karte nur, wenn geeignete rechtlich freigegebene Daten vorliegen. |
| Markt und Emissionen | Börsenpreis-Verlauf einschließlich negativer Preise und Zeitintervallen; geschätzte CO₂eq-Intensität und Methodik. Endkundenpreis nur mit eigener, nachvollziehbarer Grundlage. |
| Prognose und Empfehlungen | Verfügbare Vorhersagezeitreihen und unverbindliche, begründete Hinweise mit Gültigkeit und Datenstand. |
| Quellen und Zustand | Herkunft, Mess- und Abrufzeit, Aktualität, Abdeckung, Lizenzhinweise und gegebenenfalls Ausfall oder Schätzung. |

## Darstellung und Navigation

- **Mobil:** Einspaltiges Layout, priorisierte Kennzahlen, große Touch-Ziele, kurze Beschriftungen und bei Bedarf horizontale Diagrammansicht.
- **Tablet:** Zwei Spalten bei ausreichender Breite; Übersicht und Details ohne verdeckte Zustände.
- **Desktop:** Mehrspaltige Ansicht mit größeren Zeitreihen und optionaler Karte; gleiche fachliche Informationen wie mobil.
- **Farben:** Erneuerbare in Grün/Blau, fossile Quellen in warmen Tönen, neutrale Kennzahlen in Grau. Ampelfarben nur für passend definierte Zustände; Text und Symbole ergänzen Farbe. Kontrast und Hell-/Dunkelmodus beachten.
- **Navigation:** Übersicht als Einstieg, anschließend thematische Views; konsistente Rückkehr und Detailverweise. Zeiträume und Einheiten sichtbar halten.
- **Diagramme:** Achsen, Einheit, Zeitzone, Intervall und Legende anzeigen; Messung, Prognose, Schätzung und Lücken unterscheiden. Bei fehlenden Daten keinen Nullwert zeichnen.

Leere oder veraltete Informationen erhalten einen sichtbaren Status. Die Darstellung erzeugt keine Sicherheitsfreigabe und keine Empfehlung zur automatischen Geräteschaltung. Es existiert bewusst noch keine Lovelace-Konfiguration.
