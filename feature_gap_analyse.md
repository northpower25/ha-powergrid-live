# Feature-Gap-Analyse

**Stand:** 15. Dezember 2026

**Grundlage:** `main` nach dem Merge der optionalen ENTSO-E-Stromflüsse sowie
die Ergänzung des EE-Anteils an der Last. Zukunftsziele sind keine
automatische Zusage für ein bestimmtes Release.

## Aktueller Stand

Energy-Charts liefert Frequenz, öffentliche Erzeugung, Last und
Day-Ahead-Preise. Preisanalyse, Diagnose und ein eigenes Sidebar-Panel sind
implementiert. Der Fossilanteil ist eine Untergrenze der **Erzeugung**.
Die separate Anbieterreihe `renewable_share_of_load` wird als
`sensor.stromnetz_live_renewables_share_load` angezeigt; ihre Bilanzgrenzen
sind nicht vollständig dokumentiert. Sie ist kein Haushaltsstrommix.

Optional sind ENTSO-E-A11-Stromflüsse mit persönlichem Token, Länderwerten,
Gesamt- und Nettoflüssen, Importabhängigkeit und Dashboard verfügbar. Das
Live-Antwortschema, die Gebietsabdeckung und die Rechte für A11 sind noch
nicht bestätigt. Eine vollständige Summe benötigt gemeinsame Daten für alle
abgefragten Grenzen; die Importabhängigkeit benötigt zusätzlich einen
zeitgleichen, positiven Lastwert.

## Fehlende Funktionen und Voraussetzungen

| Bereich | Offen |
|---|---|
| **Prognosen** | Wind-, Solar- und EE-Prognosen samt Ansicht fehlen. Antwortvertrag, Reihen, Einheiten, räumlicher Bezug, Prognosezeit und Rechte müssen vor der Aktivierung geprüft werden. Der Nutzer hat entschieden, für das gewünschte Zeitfenster die vorhandene günstigste 3-Stunden-**Preisanalyse** zu verwenden; sie ist weder eine EE-Prognose noch ein Haushaltsendpreis. |
| **Wetter und Warnungen** | Wetterdaten, Warnungen, Warnstufe, Anzahl und Ansicht fehlen. Nutzerentscheidung: HA-Standortkoordinaten dürfen nach ausdrücklichem Opt-in und Hinweis an den Wetterdienst übertragen werden. Anbieter, Warngebietsbezug, Lizenz, Datenschutz und Datenvertrag sind noch zu prüfen. |
| **Nachhaltigkeit** | CO₂-Intensität sowie fossile, Kohle- und Gasabhängigkeit am Verbrauch fehlen. Der vorhandene fossile Erzeugungsanteil ist dafür kein Ersatz. Der Eco Score bleibt auf Nutzerentscheidung bis zur fachlichen Definition ausgesetzt; Quelle, Bilanzgrenzen, Normalisierung und Umgang mit fehlenden Eingängen sind offen. |
| **Gasspeicher** | Füllstand, Änderung zum Vortag, Trend, Speichermenge, Aktualisierungszeit und Ansicht fehlen. Für GIE AGSI+ sind Zugang, Rechte, Einheiten, Veröffentlichung und Vergleichssemantik zu prüfen. Eine spätere Token-Einrichtung muss auch nachträgliche Änderungen ermöglichen und die Registrierung erklären. |
| **Energiemärkte** | Brent-, WTI- und Gaspreissensoren und Ansicht fehlen. Der Nutzer wünscht für Gas das europäische TTF, nicht Henry Hub. Anbieter, Lizenz, Kontrakt bzw. Preisart, Währung, Einheit und Verzug sind vor Umsetzung zu klären. |
| **Preis-Fallback** | Ein automatischer SMARD-Fallback ist vom Nutzer gewünscht, aber noch nicht implementiert. Zuerst müssen maschineller Zugang, aktuelle Rechte für Großhandelspreise, Gebotszone und Intervallsemantik geprüft werden. Bei Quellenwechsel sind Quelle und Datenstand sichtbar zu machen; keine stillschweigende Gleichsetzung. Die auf der Roadmap aufgeführten alternativen Preis-Entity-Namen sind keine vorhandenen Aliase. |
| **Dashboard und Herkunft** | Ansichten für Prognosen, Wetter, Nachhaltigkeit und Gasspeicher sowie eine durchgängige Anzeige von Quelle und Aktualität für alle Daten fehlen. Die Stromflussansicht ist dagegen bereits vorhanden. Für bestehende Preisanalyse-Eingaben ist der vollständige Nachweis laut README nicht in allen Fällen möglich. |

## Freigabe und Betriebsgrenzen

- Die Roadmap markiert Prüfungen für Energy-Charts, HA/HACS und mobile
  Darstellung als erledigt; andere Dokumente beschreiben sie weiterhin als
  nicht nachgewiesen. Konkrete Versionen, Ergebnisse und Quellenbelege sind
  konsistent nachzutragen, bevor daraus eine vollständige Release-Freigabe
  abgeleitet wird.
- Zusätzliche Quellen erhöhen Abruflast und Wartungsaufwand. ENTSO-E verursacht
  bei Opt-in bis zu 20 Anfragen je Fünf-Minuten-Zyklus. Dashboard-Verläufe
  nutzen HA Recorder/WebSocket und erzeugen keine zusätzlichen Anbieter-Polls.
- Die aktuelle Lastreihe wurde mit ausdrücklich akzeptierter Unsicherheit zur
  Bilanzdefinition übernommen. Fehlende Daten dürfen nicht als Null, Prognose
  oder aktuelle Messung ausgegeben werden.
- Das Projekt gibt keine Handlungsempfehlungen für Energiemärkte und schaltet
  keine Geräte automatisch. Das Panel ist kein Lovelace-Storage-Dashboard mit
  nativem Editor.

Details: [Roadmap](ROADMAP.md), [Energy-Charts](docs/ENERGY_CHARTS.md),
[ENTSO-E](docs/ENTSOE_PHYSICAL_FLOWS.md),
[Projektentscheidungen](docs/DECISIONS.md) und
[Dashboard-Implementierung](docs/DASHBOARD_IMPLEMENTATION.md).
