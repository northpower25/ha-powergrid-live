# Energy-Charts-Anbindungsplan

## Geltungsbereich

Dieser Plan beschreibt den nächsten Implementierungsschritt nach dem quellenfreien Integrationsgerüst. Die Einführung bleibt auf die in [MVP.md](../MVP.md) festgelegten v0.1-Daten beschränkt: Frequenz und Abweichung, Erzeugungsanteile aus Erneuerbaren, Wind, Solar und Fossil, Erzeugung und Last sowie aktueller und nächster Day-Ahead-Preis. Das Repository-Konzept ist kein Nachweis für aktuelle API-Antworten, Datenrechte oder Endpunkte. Es werden daher hier keine ungeprüften Endpunktpfade, Lizenzannahmen oder Aktualisierungsintervalle festgeschrieben.

## Freigabe vor Implementierung

Vor dem ersten Netzwerkcode ist die aktuelle Energy-Charts-Originaldokumentation je benötigter Datenreihe zu prüfen und die Entscheidung zu dokumentieren:

- Verfügbare API-Operationen, Versionen, Parameter und Antwortschema für die deutschen Frequenz-, Mix-/Last- und Preiswerte.
- Messort und Bedeutung von Frequenz sowie Mess-, Veröffentlichungs- und Intervallzeit.
- Vollständigkeit, Gebietsbezug, Kategorien und Nenner für Erzeugung, Last und Anteile. Insbesondere Wind, Solar, erneuerbare und fossile Kategorien müssen fachlich kompatibel sein; unbekannte oder nicht abgedeckte Erzeugung darf nicht stillschweigend einer anderen Kategorie zugeordnet werden.
- Deutsche Gebotszone und Verfügbarkeit des aktuellen sowie nächsten Preisintervalls; negative Preise und Zeitgrenzen sind gültige Fälle.
- Authentifizierung, aktuelle Abrufgrenzen, gemeinsam genutzte IP-Limits, Lizenzkennzeichnung jeder Antwort, Preis-Ausnahmen, Namensnennung und zulässige Weiterverwendung.
- Veröffentlichungsverzug, Korrekturen, Fehlerantworten und Verhalten bei unvollständigen oder vorläufigen Daten.

Eine nicht freigegebene oder fachlich unvollständige Pflichtreihe blockiert v0.1 gemäß [MVP-Release-Gate](../MVP.md#freigabe-und-blocker-von-v01). Keine stillschweigende Ersatzquelle, keine Website-Endpunkte und kein Scraping.

## Architektur der Anbindung

1. Für jede Antwort einen eng typisierten, internen Datenvertrag mit Wert, Einheit, Gebiet, Quelldefinition, Mess- beziehungsweise Intervallzeit, Abrufzeit, Datenstatus und soweit verfügbar Revisionsinformation definieren. Externe JSON-Strukturen an der Adaptergrenze validieren; fehlende oder ungültige Pflichtfelder als Datenfehler behandeln.
2. Netzwerkzugriffe asynchron über die von Home Assistant verwaltete gemeinsame HTTP-Sitzung ausführen. Keine eigene blockierende HTTP-Bibliothek und keine neue Laufzeitabhängigkeit für reine HTTP-Aufrufe einführen.
3. Frequenz, Mix/Last und Preise mit getrenntem Status und Frischemaß verwalten. Requests je Update soweit API-Semantik und Limits es zulassen bündeln; Coordinators getrennt halten, damit der Fehler eines Bereichs nicht unabhängige Bereiche unbrauchbar macht.
4. Aktualisierungsintervalle erst anhand der Anbietergrenzen, tatsächlichen Veröffentlichung und Nutzerwerts festlegen. Jede Abfrage berücksichtigt Caching, begrenzte Wiederholungen mit Backoff und Rate-Limit-Antworten. Keine sekundengenaue Abfrage und keine Annahme, dass Installationen unterschiedliche öffentliche IP-Adressen haben.
5. Normalisierte Zustände erst nach erfolgreicher Validierung veröffentlichen. Messung und Abruf getrennt zeitstempeln. Fehlende Werte nie zu Null umwandeln, alte Daten nicht als aktuell ausgeben und vollständige Summen nur aus nachweislich vollständigen Kategorien bilden.

## Entitäten und Fehlerverhalten

Die Quellenfreigabe ist Voraussetzung, bevor die MVP-Entitäten aus [ENTITY_MODEL.md](../ENTITY_MODEL.md) angelegt werden. Frequenz, Abweichung und Messzeit beziehen sich auf dieselbe Messreihe. Erzeugungsanteile sind nur mit dem korrekten gemeinsamen Nenner zu berechnen; Gesamt-Erzeugung und Last folgen der verifizierten Anbietersemanik. Die Preisentitäten weisen Gebotszone, Preisintervall und Datenstand aus. Der Börsenpreis bleibt klar von einem Haushalts-Endkundenpreis unterschieden.

Jeder Datenbereich wird bei Fehler, ungültiger Antwort, Zeitüberschreitung oder Rate-Limit unabhängig als nicht erfolgreich beziehungsweise veraltet markiert. Bestehende Werte dürfen nur sichtbar mit altem Datenstand erhalten bleiben und nach der festgelegten Frischegrenze nicht als aktuell gelten. Diagnosen geben Status und Fehlerklasse aus, niemals Zugangsdaten, vollständige Antwortinhalte oder unnötige personenbezogene Daten.

## Tests und Einführung

Vor Integrationstests sind repräsentative, bereinigte Fixtures pro freigegebener Reihe zu erstellen. Tests prüfen Antwortvalidierung, Einheiten, Zuordnung der Kategorien, Salden/Nenner, Zeitstempel, Datenlücken, veraltete Werte, negative Preise, Intervallgrenzen, Zeitumstellungen, Revisionen, HTTP-Fehler, Rate-Limits und begrenztes Wiederholungsverhalten. CI-Tests dürfen keine echten Anbieter anfragen. Der Abrufzähler beziehungsweise Mock weist nach, dass keine unnötigen Wiederholungsaufrufe stattfinden.

Reihen in dieser Reihenfolge freigeben: Frequenz samt Zeitbezug; Erzeugung und Last; daraus abgeleitete Anteile erst nach Bestätigung vollständiger Kategorien; danach aktueller und nächster Preis einschließlich separater Rechteprüfung. Nach jedem Bereich Setup, Diagnose, Stabilität der Entity-IDs und Quellenausfall regressionsprüfen. v0.1 erst taggen, wenn alle Pflichtreihen, HACS-/Home-Assistant-Prüfungen und das [MVP-Abnahmekriterium](../MVP.md#v01--nutzbare-basis) erfüllt sind.
