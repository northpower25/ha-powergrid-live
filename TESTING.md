# Anwender-Testanleitung für v0.1.0-rc1

Dieser Release Candidate ist zum Testen vorgesehen. Ein Live-Aufruf einer Home-Assistant-Installation wird benötigt, um Netzwerk, aktuelle Anbieterantworten und echte Sensorverfügbarkeit zu prüfen. Die automatisierten Tests verwenden ausschließlich lokale Fixtures.

## Voraussetzungen

- Eine unterstützte Home Assistant-Installation mit Zugriff auf `api.energy-charts.info`.
- Für den Test keine Zugangsdaten erforderlich.
- Ein Testsystem oder ein gesichertes Backup, bevor eine Vorabversion installiert wird.

## Installation

1. Für diesen PR-Release-Candidate den Branch `feat/energy-charts-adapter` auschecken oder als ZIP herunterladen.
2. Den Ordner `custom_components/stromnetz_live` in das gleichnamige Verzeichnis der Testinstallation kopieren. Eine HACS-Installation ist erst möglich, wenn ein entsprechendes Release veröffentlicht ist; dieser PR allein stellt kein HACS-Release bereit.
3. Home Assistant neu starten.
4. Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** nach **Stromnetz Live** suchen und den Einrichtungsflow abschließen. Es sollten keine Zugangsdaten abgefragt werden.
5. Unter **Einstellungen → Geräte & Dienste → Stromnetz Live** prüfen, dass die Integration geladen ist.

## Sensoren prüfen

1. In **Entwicklerwerkzeuge → Zustände** nach `sensor.stromnetz_live_` filtern.
2. Die elf MVP-Messsensoren aus [RELEASE_NOTES.md](RELEASE_NOTES.md#enthaltene-entitäten) auf Existenz und plausible Einheit prüfen.
3. `grid_frequency` sollte einen Wert in Hz zeigen; `grid_frequency_deviation` sollte dem Frequenzwert minus 50 Hz entsprechen.
4. `generation_total` und Anteile können `unavailable` sein, wenn Reihen fehlen, nicht gleichzeitig sind, unbekannt sind oder wegen `waste`/`others` keine sichere Klassifikation möglich ist.
5. `load` sollte einen deutschen aggregierten MW-Wert zeigen, wenn die `load`-Reihe in der Antwort enthalten und aktuell ist. Der Wert ist kein Haushaltsverbrauch.
6. Day-Ahead-Preise sind EUR/MWh. Negative Börsenpreise sind zulässig; der nächste Intervallpreis muss direkt auf das aktuelle Intervall folgen.
7. Bei Messsensoren die Attribute `data_timestamp`, `source`, `source_endpoint` und `retrieved_at` prüfen. Der Zeitstempel der Messung kann deutlich älter als der letzte Abruf sein.

## Diagnose und Ausfallverhalten

1. Die acht Diagnoseentitäten `sensor.stromnetz_live_<quelle>_status` und `sensor.stromnetz_live_<quelle>_last_success` für `frequency`, `generation`, `load` und `price` prüfen.
2. Nach erfolgreicher Abfrage sollte der Status `ok` und der letzte Erfolg einen Zeitstempel enthalten.
3. Bei einem isolierten Quellenfehler sollten andere Bereiche weiterhin aktualisiert werden. Der betroffene Messwert kann bis zur Frischegrenze als letzter bekannter Wert gehalten, danach aber als nicht verfügbar angezeigt werden.
4. Bei vollständigem Anbieter-/Netzausfall sollte die Integration einen fehlgeschlagenen Updatezyklus melden, nicht gültige Werte auf null setzen. Die Config-Entry-Diagnose zeigt Quellenstatus und Fehler.
5. Unter **Einstellungen → Geräte & Dienste → Stromnetz Live → ⋮ → Diagnose herunterladen** prüfen, dass keine Zugangsdaten oder kompletten API-Antwortkörper enthalten sind.

## Bekannte Grenzen während des Tests

- Frequenz hat vorläufig eine Frischegrenze von 10 Minuten; Last und Erzeugung 3 Stunden. Diese Grenzwerte sind Integrationsentscheidungen, keine Anbieterzusagen.
- Preise werden nur während ihres jeweiligen Intervalls als aktuell angezeigt.
- Fossil zeigt eine Untergrenze aus eindeutig fossilen Reihen. Bei fehlenden, unbekannten, veralteten oder nicht zeitgleichen Reihen bleiben Gesamterzeugung und Anteile bewusst nicht verfügbar; siehe `docs/FOSSIL_CLASSIFICATION.md`.
- Empfehlungen, Prognosen, Import-/Exportwerte und ein Dashboard sind nicht enthalten.
- Nicht aus `unavailable` auf null Verbrauch oder null Erzeugung schließen. Abgelaufene Werte werden nicht als aktuelle Messung dargestellt.

## Dashboard-Entwicklungsstand nach dem RC

Dieser Abschnitt gilt für den Dashboard-Entwicklungsstand, nicht für den
unveränderten RC-PR. Nach erfolgreicher Einrichtung die HA-Oberfläche neu laden
und den Sidebar-Eintrag **Stromnetz Live** öffnen. Übersicht, Strommix,
Netzfrequenz, Markt und Systemstatus auf Mobil, Tablet und Desktop prüfen.
Insbesondere fehlende Messwerte, negative Preise, Datenalter und alle
Diagnoseentitäten kontrollieren. Die Preise für morgen erscheinen nur, wenn
der Anbieter sie bereits veröffentlicht und der Abruf sie zurückgegeben hat.

Nach einem Neustart prüfen, dass das Panel wieder erscheint. Mit aktiviertem
Recorder und nicht ausgeschlossenen Sensoren nach einiger Betriebszeit die
24-h-Historie und 7-Tage-Statistik kontrollieren. Bei einer Kollision mit dem
Sidebar-Pfad `/stromnetz-live` bleiben vorhandene Panels unverändert; die
Integrationsprotokolle nennen den Fehler.

## Fehler melden

Fehlerberichte bitte mit Home-Assistant-Version, Integrationsversion/Branch, betroffener Entität, Zeitpunkt mit Zeitzone und redigierter Diagnose erstellen. Keine API-Schlüssel, privaten Zugangsdaten oder vollständigen unredigierten Netzwerkantworten anhängen. Die Last-Definition und Datenaktualität sind bekannte Einschränkungen; neue Beobachtungen hierzu ausdrücklich kennzeichnen.
