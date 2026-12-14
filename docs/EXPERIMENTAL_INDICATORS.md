# Experimentelle Indikatoren – Modellversion 1

Die hier definierten Modelle sind eigenständige, austauschbare Heuristiken.
Sie sind **nicht** mit Stromnetz Live kompatibel oder daraus abgeleitet und
stellen weder eine offizielle Netzbewertung noch eine Bewertung eines ÜNB oder
Netzbetreibers dar. Sie sind keine Aussage zur Netzsicherheit oder lokalen
Netzbelastung und dürfen nicht für Sicherheits- oder Steuerungsentscheidungen
verwendet werden. Es wird keine Gewähr für Eignung, Aktualität oder Folgen
einer Verwendung übernommen.

Die Implementierung liegt gekapselt in `experimental.py`. Die Entitäten
`sensor.stromnetz_live_powergrid_signal` und
`sensor.stromnetz_live_grid_stress_index` tragen
`calculation_model: experimental` und `version: 1`. Formeln, Einheiten oder
Semantik dürfen nicht ohne entsprechende Versions- und Migrationsprüfung
geändert werden. Optionen sind über die Integrationseinstellungen veränderbar;
Änderungen laden die Integration neu. Bestehende Statistiken bleiben dabei
erhalten und sind nach Modell- oder Optionsänderungen nur eingeschränkt
vergleichbar.

## Eingaben und Frische

Alle Daten stammen aus bereits abgerufenen Energy-Charts-Reihen: Last in MW
aus `public_power`, EE-Anteil **an der öffentlichen Erzeugung** in Prozent
(nicht an der Last), Frequenzabweichung vom Sollwert 50 Hz in Hz (Messort
Freiburg) und aktueller DE-LU-Day-Ahead-Preis in EUR/MWh. Preise sind keine
Haushaltsendpreise. Die bestehenden Sensoren prüfen die Messzeit: Frequenz
höchstens 10 Minuten alt, Last und Erzeugung höchstens drei Stunden alt,
Preis nur während seines aktuellen Intervalls. Fehlende, alte oder ungültige
Eingaben führen zu `unavailable`, nicht zu geschätzten Ersatzwerten.
Eine erfolgreiche frühere Abfrage kann bis zum Ablauf dieser Grenzen
weiterverwendet werden. Die Stromampel benötigt zusätzlich einen vollständigen
Tagespreisverlauf; 23- und 25-Stunden-Tage werden berücksichtigt.

## Stromampel

Der Tagesmedian ist der Median aller gleich langen Preisintervalle des lokalen
Kalendertags in der Zeitzone der Preisreihe. Ein fehlendes, verschobenes oder
unvollständiges Intervall macht den Median und die Ampel nicht verfügbar.

Mit konfigurierbaren EE-Grenzen `G = 60 %`, `Y = 35 %` und Medianfaktor
`F = 1` gilt in dieser Reihenfolge:

1. `GREEN`, wenn `EE >= G` **und** `Preis <= F × Tagesmedian`.
2. Sonst `YELLOW`, wenn `EE >= Y`.
3. Sonst `RED`.

Ein hoher Preis allein ergibt somit bei mittlerem oder hohem EE-Anteil Gelb,
nicht Rot. Bei negativen Medianen verändert ein Faktor ungleich 1 die Grenze
ebenfalls durch Multiplikation; dies muss bei der Konfiguration berücksichtigt
werden. Die Ampel beurteilt keine individuellen Stromtarife.

## Experimental Grid Stress Index

Für `clip(x) = min(1, max(0, x))` und konfigurierbare Parameter:

```text
L = clip((Last_MW - 30000) / (80000 - 30000))
F = clip(abs(Frequenz_Hz - 50) / 0.2)
E = clip(1 - EE_Anteil_Prozent / 100)
P = clip((Preis_EUR_MWh - 0) / (200 - 0))
Index = round(100 × (40×L + 30×F + 15×E + 15×P) / (40+30+15+15), 2)
```

Alle Last- und Preisgrenzen, die Frequenzgrenze und alle vier Gewichte sind
einstellbar; die Gewichte werden durch ihre Summe normiert. Werte außerhalb der
Referenzintervalle werden begrenzt, nicht extrapoliert. Die Standardgrenzen
sind angenommene Referenzen, keine empirisch validierten Grenzwerte.
Die Statusgrenzen sind ebenfalls einstellbar: unter 25 `normal`, ab 25
`observation`, ab 50 `stressed`, ab 75 `critical`. Diese Begriffe beschreiben
ausschließlich den Index, keine reale Netzzustandsklasse.

Eine einzelne Frequenzmessung beschreibt keine regionalen Engpässe; hoher
Preis oder geringer EE-Anteil belegen keine Netzbelastung. Last und
EE-Anteil können unterschiedlich alte Messzeitpunkte haben. Das Modell
berücksichtigt weder Kapazitäten noch Wetter, Netztopologie, Stromflüsse oder
Eingriffe der Netzbetreiber und ist nicht wissenschaftlich kalibriert.
