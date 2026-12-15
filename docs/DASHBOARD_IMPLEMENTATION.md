# Dashboard-Plattform

## Architektur und Grenzen

Bei erfolgreicher Einrichtung registriert die Integration ein eigenes
Home-Assistant-`panel_custom` unter `/stromnetz-live` mit Sidebar-Eintrag.
Dieser FWCAM-ähnliche Ansatz verwendet weder manuelle YAML-Schritte noch
HACS-Zusatzkarten. Er ist **kein** separates Lovelace-Storage-Dashboard und
bietet keinen nativen Lovelace-Dashboard-Editor. Die Storage-/Lovelace-API
wurde geprüft: Die interne Dashboard-Collection wird in neueren HA-Versionen
nicht mehr als Integrationsschnittstelle bereitgestellt. Bestehende Lovelace-
Dashboards und deren Ressourcen werden deshalb nicht verändert.

Ein lokal ausgeliefertes ES-Modul enthält das Panel und lädt die eigene
`stromnetz-live-card`. Wo HA `loadCardHelpers` anbietet, zeigt das Panel
HA-Standardkarten für Verlauf, Statistik und Diagnose. Falls die Helper noch
nicht geladen sind, stellen lokale Fallback-Komponenten dieselben Daten über
die HA-History-/Recorder-WebSockets dar. Die Darstellungen benötigen keine
zusätzlichen Frontend-Pakete und rufen keine externen Dienste auf.

| View | Inhalt |
|---|---|
| Energiezentrale | Frequenz, Abweichung, Last, Erzeugung, EE-Anteil, beide Preise, experimentelle Ampel und Index, Quellenstatus, Datenalter und Abrufzeiten; 24-h-Verlauf von Last und Erzeugung sowie optional Gesamtimport und Gesamtexport |
| Strommix | Leistung links und Erzeugungsanteil rechts, gruppiert nach Erneuerbaren, eindeutig fossiler und weiterer Erzeugung; CO₂-Intensität und getrennte EE-Lastanteile; 24-h-Zustandshistorie und sieben Tage als tägliche Mittel |
| Netzfrequenz | Wert, Sollwert 50 Hz, Abweichung, Orientierung und 30-min-/24-h-Verlauf; Messort Freiburg |
| Markt | aktuelle und nächste Preise, veröffentlichte Day-Ahead-Intervalle für heute/morgen, Preisplaner, Analysekacheln (günstigste Stunde/3 Stunden, teuerste Stunde, Preis-Rang, Tagesmin/-max) und Hinweis auf negatives Preisfenster, Verlauf des aktuellen Preises; negative Werte farblich und textlich kenntlich |
| Stromflüsse (nur mit ENTSO-E-Opt-in) | physikalischer Gesamtimport/-export, Nettofluss, Importabhängigkeit, angeforderte Nachbarländer, 24-h-Historie, Quelle/Messzeit/Abrufzeit |
| Systemstatus | Status, Datenalter soweit Zeitstempel vorhanden, Quellenstatus und letzte erfolgreiche Abrufe einschließlich ENTSO-E bei aktiviertem Adapter |
| Prognosen, Wetter, Gasspeicher | Vorbereitete Ansichten mit `unknown`-Entities und inaktiven Quellenstatus; keine Livewerte oder zusätzlichen Abrufe |

Die Frequenzzonen sind reine Anzeigeorientierung: normal bei einer absoluten
Abweichung unter 0,05 Hz, Beobachtung unter 0,2 Hz, darüber kritisch.
Sie sind **keine** Schutzfunktion oder Bewertung der bundesweiten Netzsicherheit.
Wind und Solar sind Teil des EE-Anteils und dürfen nicht mit diesem addiert
werden. Fossil ist als Untergrenze gekennzeichnet und umfasst nur eindeutig
fossile Kategorien; siehe [Fossilklassifikation](FOSSIL_CLASSIFICATION.md).
Kernkraft ist nicht fossil und steht wie Pumpspeicher, Abfall und Sonstige
separat. Fehlt eine Reihe, bleibt ihr Wert nicht verfügbar; das Fehlen von
Kernkraft wird nicht als null interpretiert. Der erneuerbare MW-Gesamtwert
entspricht Gesamterzeugung × EE-Erzeugungsanteil des Anbieters; durch eine
gerundete Anbieterquote ist er nur eine Näherung. Ist die Quote nicht
zeitgleich verfügbar, wird wie beim Anteil nur bei eindeutig zuordenbaren
Reihen summiert. Fehlende oder unvollständige Eingangsdaten bleiben unbekannt.
Der EE-Anteil an der Last ist eine getrennte Anbieterkennzahl und keine
Aussage über den Haushaltsstrommix; seine Bilanzgrenzen sind nicht vollständig
belegt. Die Kennzahl kann über 100 % liegen.
Die berechnete Lastquote nutzt die EE-Erzeugungsquote des Anbieters; die
Differenz zur Anbieter-Lastquote wird in Prozentpunkten ausgewiesen.
Bei fehlenden, nicht zeitgleichen oder über 40 Minuten alten Eingangsdaten
bleibt die Berechnung unbekannt. Das kann wegen Anbieter-Verzögerungen häufig
vorkommen. Es entstehen keine zusätzlichen Anbieterabrufe.
Nicht verfügbare Daten bleiben unbekannt.

Ampel und Index sind experimentelle Eigenmodelle und **keine**
Netzsicherheitsbewertung; Berechnungen und einstellbare Parameter stehen in
[EXPERIMENTAL_INDICATORS.md](EXPERIMENTAL_INDICATORS.md). Die Vollbildfunktion
verwendet die Browser-Fullscreen-API und ist nicht auf allen Browsern und
Companion-Apps verfügbar. Werte aktualisieren sich über HA-Zustandsänderungen,
die Datenalteranzeige minütlich; Anbieterabrufe bleiben beim Coordinator.

Die Marktansicht zeigt die bereits von Energy-Charts abgefragte, validierte
DE-LU-Day-Ahead-Reihe – keine Preisprognose und keinen Haushalts-Endpreis.
Sie ist zeitlich auf heute/morgen begrenzt; fehlende oder noch nicht
veröffentlichte Intervalle werden nicht ergänzt. Datenstand, Quelle und ein
fehlgeschlagener letzter Abruf sind sichtbar. Der authentifizierte
`stromnetz_live/prices`-WebSocket liefert höchstens 3000 Werte; bei
Überschreitung wird ein Fehler zurückgegeben. Die Reihe liegt nur im
Coordinator-Speicher und nicht in Entity-Attributen oder einer eigenen
Zeitreihendatenbank. Nach Neustart ist sie erst nach erfolgreichem Abruf wieder
verfügbar.

Die optionale Ansicht „Stromflüsse“ verwendet ausschließlich ENTSO-E A11
(physikalische Grenzflüsse). Sie wird erst nach Eingabe eines persönlichen
Tokens bei der Einrichtung oder in den Integrationsoptionen registriert.
Vollständige Summen benötigen
alle Nachbargebiete im selben Intervall; fehlende Werte werden nicht als Null
ersetzt. API-Vertrag, Gebietskennungen und noch offene Freigaben sind in der
[ENTSO-E-Flussdokumentation](ENTSOE_PHYSICAL_FLOWS.md) beschrieben.
Nur bei aktiviertem ENTSO-E-Adapter enthält auch das Diagramm der
Energiezentrale die beiden Bruttosummen; sie sind keine Nettoflüsse.

Der Preisplaner berechnet aus einem vollständigen lokalen Kalendertag
an jedem Preisintervall beginnende, vollständig zusammenhängende Zeitfenster. Er zeigt die
günstigste und teuerste Stunde sowie das günstigste Drei- und Sechs-Stunden-
Fenster anhand des arithmetischen Intervallpreis-Mittels. Gleichstände werden
zugunsten des frühesten Fensters entschieden; Sommerzeit-Tage werden nach
tatsächlich verstrichener Zeit behandelt. Bei unvollständigem Tag oder nicht
stundenkompatibler Intervalllänge wird kein Ergebnis behauptet. Die Anzeige
enthält Anfang und Ende mit UTC-Offset; die Werte sind keine Haushaltskosten.

## Dateien und Ressourcen

```text
custom_components/stromnetz_live/
  dashboard.py                     Paneldefinition, Store und Migration
  websocket.py                     begrenzte Day-Ahead-Reihe
  www/stromnetz_live_card/
    stromnetz-live-panel.js        Panel, Navigation und HA-Karten/Fallbacks
    stromnetz-live-card.js         Kennzahlen, Status, Instrument und Preise
```

HA stellt die beiden Dateien unter `/stromnetz_live_card/` bereit. Das Panel
lädt sein eigenes Modul und dieses die Card; die URLs sind versionsmarkiert.
Es ist keine globale Lovelace-Ressourcenregistrierung nötig, weder bei
Storage- noch bei YAML-Ressourcenmodus. Die statischen JavaScript-Dateien sind
wie übliche HA-Frontend-Assets lesbar, enthalten aber weder Anmeldedaten noch
persönliche Daten. Die Preisschnittstelle verwendet die normale
HA-WebSocket-Authentifizierung.

## Initialisierung, Updates und Migration

1. Nach dem ersten erfolgreichen Coordinator-Refresh und dem Anlegen der
   Entitäten werden deren **Registry-IDs** statt fest angenommener IDs gelesen.
2. Die Integrationskonfiguration wird mit HA `Store` dauerhaft gespeichert.
   Ein Inhaltsfingerabdruck und eine Schema-/Dashboardversion kennzeichnen den
   zuletzt automatisch erzeugten Stand.
3. Das Panel wird einmalig für den laufenden HA-Prozess registriert. Ein bereits
   belegter Sidebar-Pfad wird nicht überschrieben; der Fehler wird protokolliert
   und die Sensoren bleiben nutzbar.
4. Bei einem Neustart wird ein zuvor gespeichertes Panel vor dem ersten
   API-Abruf wieder registriert, auch wenn dieser scheitert. Werte und
   Preisreihe bleiben dann bis zur erfolgreichen Einrichtung nicht verfügbar.
   Unveränderte Konfigurationen werden bei einer neuen Dashboardversion oder
   geänderten Registry-IDs aktualisiert. Ein vom gespeicherten Fingerabdruck
   abweichender Stand wird **nicht überschrieben**; die Migration wird mit
   Warnung übersprungen.
5. Beim Entladen wird nur das eigene Panel entfernt; die gespeicherte
   Konfiguration bleibt erhalten. Bei Deinstallation bleiben Store und
   Recorder-Daten entsprechend der HA-Verwaltung bestehen.

Ein visueller Editor für diese Konfiguration ist nicht enthalten. Durch den
Kollisionsschutz wird ein fremdes Panel auch beim Entladen nicht entfernt.
Geänderte Entity-IDs werden beim nächsten Reload der Integration übernommen,
sofern die Panelkonfiguration unverändert ist. Das Integrationslog zeigt
Registrierungs- und Migrationsprobleme. Eine defekte Store-Konfiguration wird
nicht automatisch überschrieben.

Das Panel und die lokale Card sind ohne externe Cloud-Abhängigkeiten; die
Integration selbst benötigt weiterhin die Energy-Charts-API. Browser oder
Companion-App müssen nach der Installation ggf. neu geladen werden, damit die
neue Sidebar-Konfiguration und die JavaScript-Version sichtbar sind.

## Verlauf, Datenlast und Betrieb

Recorder-Historie und HA-Statistiken überleben Neustarts nur bei aktiviertem,
persistentem Recorder und passenden Filtern. 30 min/24 h verwenden rohe
History-Daten, die 7-Tage-Ansicht Tagesmittel der Langzeitstatistik. Anfänglich,
bei ausgeschlossenen Entitäten oder nach Ausfällen können Diagramme leer sein.
Die Fallback-Verläufe fragen nur die gerade sichtbare Ansicht ab und aktualisieren
höchstens alle fünf Minuten. Viele gleichzeitig geöffnete Clients erzeugen
zusätzliche HA-WebSocket-/Recorder-Abfragen; es gibt keine zusätzlichen
Energy-Charts-Polls durch das Dashboard.

Bei älteren HA-Versionen kann ein fehlender oder fehlerhafter Card-Helper
Standardkarten verhindern; bei nicht geladenem Helper greifen die lokalen
Fallbacks. Die Backendtests verwenden Home Assistant 2025.1.4; das tatsächliche
Frontend und die Zielversion müssen zusätzlich auf einem HA-Testsystem geprüft
werden. Weder ein echter Anbieter-Liveabruf noch ein vollständiger Test auf
Mobilgerät, Tablet oder produktivem HA ist durch die lokalen Tests belegt.

## Erweiterungspunkt Karte

Eine spätere Kartenansicht kann als weitere View und eigener Datendienst
hinzugefügt werden. Marktstammdatenregister, Kraftwerks-, Wind-, Solar- und
Speicherdaten, Standortfreigabe, Datenrechte, Kachelserver und Performance sind
gesondert zu klären. Es werden jetzt keine Kartendaten heruntergeladen und keine
Karten dargestellt.
