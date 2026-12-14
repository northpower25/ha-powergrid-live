# Historie und Langzeitstatistik

Die Integration nutzt ausschließlich den Home-Assistant-Recorder und seine
Statistiken; sie speichert keine Verlaufsreihen in Attributen und betreibt keine
eigene Zeitreihendatenbank. Historie über Neustarts setzt einen aktivierten,
persistenten Recorder ohne Ausschluss der jeweiligen Entitäten voraus. Eine
deaktivierte, ausgeschlossene oder temporäre Recorder-Datenbank gewährleistet
keine Historie. Aufbewahrung und Bereinigung bestimmt Home Assistant.

Die bestehenden Entitäten sind in [LONG_TERM_STATISTICS.md](LONG_TERM_STATISTICS.md)
aufgeführt. Neu: Die Stromampel ist ein Textsensor ohne `state_class`; sie kann
im Recorder erscheinen, erzeugt aber keine numerische Langzeitstatistik. Der
experimentelle Index ist ein einheitenloser `measurement`-Sensor und erzeugt
Min/Max/Mittelwerte, keine Summen. Die sieben neuen Strommix-Leistungssensoren
verwenden `power`, MW und `measurement`; ihre sieben Anteilssensoren verwenden
%, keine `device_class` und `measurement`. Sie sind bei aktiviertem Recorder
für numerische Langzeitstatistiken geeignet. Energiemengen ergeben sich nicht
automatisch aus diesen Leistungssensoren.

Neue Kategorien sind Gas, Braunkohle, Steinkohle, Biomasse, Wasser
(Laufwasser und Speicherwasser), Pumpspeicher-Erzeugung und die ausdrücklich
ungeteilte Energy-Charts-Reihe `others`. `others` ist weder automatisch fossil
noch erneuerbar. Anteile beziehen sich auf die öffentliche Gesamterzeugung;
unbekannte oder unvollständige Produktionsreihen können Werte verhindern.
Installierte Leistung liegt in den bestehenden Daten nicht vor.
Die Leistung einer einzelnen Kategorie benötigt nur ihre eigenen frischen
Reihen; für ihren Prozentanteil muss zusätzlich die Gesamterzeugung vollständig
und eindeutig bestimmbar sein.

Nach Änderungen an Indikatoroptionen oder Modellversion können frühere und
neue Statistikwerte fachlich nicht direkt vergleichbar sein. Jeder geöffnete
Dashboard-Client kann bei sichtbaren Diagrammen zusätzliche Recorder- und
WebSocket-Abfragen auslösen; es entstehen keine zusätzlichen Anbieter-Polls.
