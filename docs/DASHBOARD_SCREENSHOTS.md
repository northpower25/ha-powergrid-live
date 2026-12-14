# Dashboard-Mockups

Schematische **Text-Mockups**, keine Screenshots einer echten Home-Assistant-
Installation. Werte und Diagramme dienen ausschließlich der Veranschaulichung.
Der tatsächliche Umbruch hängt von HA-Theme, Sprache und Displaybreite ab.

## Mobil

```text
┌──────────────────────┐
│ Stromnetz Live       │
│ Übersicht  Mix  Netz ›│
├──────────────────────┤
│ Netzfrequenz         │
│ 50,009 Hz            │
├──────────────────────┤
│ Abweichung  0,009 Hz │
├──────────────────────┤
│ Last       43.000 MW │
├──────────────────────┤
│ Erzeugung            │
│ Nicht verfügbar      │
├──────────────────────┤
│ Frequenz: OK         │
│ Preis: OK            │
├──────────────────────┤
│ 24-h-Verlauf         │
│  ╱╲___╱╲___         │
└──────────────────────┘
```

## Tablet

```text
┌──────────────────────────────────────────┐
│ Stromnetz Live                           │
│ Übersicht | Strommix | Netz | Markt | … │
├─────────────────────┬────────────────────┤
│ Netzfrequenz        │ Abweichung         │
│ 50,009 Hz           │ 0,009 Hz           │
├─────────────────────┼────────────────────┤
│ Last                │ Erzeugung          │
│ 43.000 MW           │ Nicht verfügbar    │
├─────────────────────┴────────────────────┤
│ Frequenz: OK · Last: OK · Preis: OK       │
├──────────────────────────────────────────┤
│ Historie 24 Stunden                      │
│    ╱╲______╱╲____╱╲                    │
└──────────────────────────────────────────┘
```

## Desktop

```text
┌─────────────────────────────────────────────────────────────┐
│ Stromnetz Live                                              │
│ Übersicht | Strommix | Netzfrequenz | Markt | Systemstatus │
├──────────────────────────────────┬──────────────────────────┤
│ Kennzahlen                       │ Historie 24 Stunden     │
│ Frequenz     Last     Erzeugung  │  ╱╲_____╱╲____╱╲      │
│ EE-Anteil    Preis    Nächster   │                          │
│ Status: Frequenz · Erzeugung …   │                          │
└──────────────────────────────────┴──────────────────────────┘
```

Im Dunkelmodus übernimmt die Darstellung die HA-Themevariablen. Abweichungen,
Status und negative Preise werden zusätzlich zur Farbe beschriftet.
