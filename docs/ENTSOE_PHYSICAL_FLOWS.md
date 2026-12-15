# ENTSO-E physikalische Stromflüsse

## Status und Aktivierung

Der Adapter für ENTSO-E-Datensatz A11 ist optional implementiert. Er ist
standardmäßig deaktiviert und wird erst nach Opt-in mit einem persönlichen
ENTSO-E-API-Token abgefragt. Die Aktivierung ist bei der Ersteinrichtung oder
nachträglich unter **Einstellungen → Geräte & Dienste → Stromnetz Live →
Konfigurieren** möglich. Dort kann ein neuer Token eingegeben werden; ein
leeres Tokenfeld behält den vorhandenen Token. Das Deaktivieren entfernt ihn
aus den Integrationsoptionen und lädt die Integration neu. Ohne Opt-in erfolgen
keine ENTSO-E-Anfragen, die zusätzlichen Sensoren werden nicht angelegt und
die Dashboard-Ansicht „Stromflüsse“ erscheint nicht.

Der Token wird in den Home-Assistant-Integrationsoptionen gespeichert; das
Passwortfeld verdeckt die Eingabe, verschlüsselt diesen Speicher aber nicht
zusätzlich. Beim Speichern wird nur geprüft, ob ein Token vorhanden ist;
seine Gültigkeit wird erst bei den API-Abrufen erkennbar. Fehlgeschlagene
ENTSO-E-Abrufe sind im Quellenstatus sichtbar und beeinflussen Energy-Charts
nicht als Ersatzquelle.

ENTSO-E beschreibt Physical Flows als gemessene Leistung je
Marktzeiteinheit; die Sensoren verwenden daher MW. Siehe die offizielle
[Datensatzbeschreibung 12.1.G](https://transparencyplatform.zendesk.com/hc/en-us/articles/16583889683476-Physical-Flows-12-1-G).
Die aktuelle API-Antwort und die Weiterverwendungsrechte für genau diesen
Datensatz wurden in der Entwicklungsumgebung nicht live bestätigt.
Gebietsabdeckung, Veröffentlichungsverzug und Nutzungsbedingungen müssen vor
der Release-Freigabe an einer unterstützten Home-Assistant-Installation
geprüft werden. `license` wird nicht als bestätigt ausgegeben. Die Checkliste
in der [Roadmap](../ROADMAP.md#phase-18--externe-quellen-und-fachliche-freigaben)
bleibt dafür offen.

## API und Semantik

- Basis: `https://web-api.tp.entsoe.eu/api`
- Datensatz: `documentType=A11` (physikalische Grenzflüsse)
- Authentifizierung: persönlicher `securityToken`; der Token wird weder in
  Diagnoseausgaben noch in Fehlermeldungen aufgenommen.
- Richtung: Importabfrage setzt Deutschland als `in_Domain` und das
  Nachbargebiet als `out_Domain`; Exportabfrage kehrt die Gebiete um. Die
  Abfragen sind getrennt und Handelspläne (`A09`) werden nicht verwendet.
- Deutsches Gebiet: `10Y1001A1001A83F`. Nachbargebiete folgen der
  [ENTSO-E Area List](https://transparencyplatform.zendesk.com/hc/en-us/articles/15885757676308-Area-List-with-Energy-Identification-Code-EIC).
- Je Update werden beide Richtungen für Österreich, Belgien, Schweiz,
  Tschechien, Dänemark, Frankreich, Luxemburg, Niederlande und Polen
  angefragt. Dänemark umfasst zwei Gebiete und wird für die Ländersensoren
  erst bei identischen Zeitstempeln summiert. Ein vollständiger Gesamtwert
  umfasst alle diese Gebiete; die im Auftrag genannten Ländersensoren sind
  eine Auswahl davon.
- Der Coordinator aktualisiert alle fünf Minuten. Bei aktuell zehn
  Gebietskennungen entstehen bis zu 20 begrenzte GET-Anfragen pro Zyklus,
  höchstens vier gleichzeitig. Die API-Zeitreihe wird im Originalintervall
  übernommen; fehlende Punkte werden nicht interpoliert.

Zeitreihenpunkte werden nur akzeptiert, wenn das XML ein A11-Marktdokument,
pro Zeitreihe die angefragten Gebiete und die Einheit `MAW` (MW),
offset-behaftete Zeitstempel, eine positive Auflösung und endliche,
nichtnegative Mengen enthält. Antwortfehler einzelner Richtungen werden im
Diagnosezustand sichtbar und nicht als Null ersetzt.

## Entitäten und Berechnung

Die IDs haben das Präfix `sensor.stromnetz_live_`:

- `import_total`, `export_total`: Summe aller benachbarten Gebiete im neuesten
  gemeinsamen Intervall.
- `net_import = max(import_total - export_total, 0)`.
- `net_export = max(export_total - import_total, 0)`.
- `import_dependency = net_import / load * 100`; die Energy-Charts-Last muss
  exakt denselben Zeitstempel haben und positiv sein.
- Länderwerte: `import_fr`, `import_nl`, `import_be`, `export_pl`, `export_dk`,
  `export_at` und `export_ch`. `export_dk` aggregiert beide dänischen Gebiete.

Gesamtwerte werden nur bei vollständiger Abdeckung aller Gebiete und einem
gemeinsamen Datenintervall berechnet. Import- und Exportwerte bleiben
nichtnegativ. Ein Messpunkt älter als drei Stunden oder ein Zeitstempel in der
Zukunft ist nicht verfügbar. Jedes Sensorattribut enthält Datenquelle,
Quelltyp, physikalische Flussart, Messzeit, Abrufzeit, Datenalter und
Gültigkeitsende; Importabhängigkeit enthält zusätzlich Messzeit und Herkunft
der Last, soweit vorhanden. Der Confidence-Wert bleibt unbekannt.

Der Sensorstatus `flows_status` und `flows_last_success` sowie die
Integrationdiagnose enthalten Fehler/letzten Erfolg und die letzten
validierten Punkte. Das persönliche Token und rohe API-Antworten werden nicht
in Diagnosen ausgegeben.

## Nutzungsbedingungen

Vor Aktivierung die aktuellen
[ENTSO-E-Nutzungsbedingungen](https://transparencyplatform.zendesk.com/hc/en-us/articles/40921911218961-Legal-Terms-and-Conditions),
die A11-Datenfreigabe und erforderliche Attribution prüfen. API-Zugang ist
keine automatische Weiterverwendungserlaubnis. Die Implementierung wechselt
weder automatisch zu Energy-Charts noch zu einer anderen Quelle.
