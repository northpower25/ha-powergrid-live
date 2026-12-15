# Architekturkonzept

Bei widersprüchlichen älteren Planungen gelten die
[aktuellen Projektentscheidungen](docs/DECISIONS.md#2026-12-15-methodik-und-migration).
Den tatsächlichen Implementierungsstand zeigt die
[Feature-Gap-Analyse](feature_gap_analyse.md).

## Ziel und Entscheidungsgrundlage

Geplant ist eine eigenständige lokale Home-Assistant-Custom-Integration mit der Domain `stromnetz_live`. Sie erschließt fachliche Inhalte und Mehrwerte direkt aus Primärquellen. Stromnetz Live ist ausschließlich fachliche Referenz und Inspiration: Weder deren Implementierung, JavaScript, interne Endpunkte oder Berechnungen noch Website-Scraping werden vorausgesetzt. Eine optische oder numerische 1:1-Nachbildung ist kein Ziel.

Die [Quellenanalyse](SOURCES.md) ist für diese Architekturphase ausreichend; unbekannte Website-Details blockieren die weitere Arbeit nicht. Die dort im Abschnitt „Entscheidung vor Implementierung“ geforderte vollständige Direktanalyse der Website ist durch diesen Auftrag **überholt**. Unverändert gilt: Für jeden tatsächlich genutzten Datensatz sind vor seiner Anbindung Zugang, maschineller Abruf, Nutzungsrechte, Namensnennung, Limits, Semantik und Datenschutz anhand aktueller Originalquellen zu prüfen. Die Tier-Zuordnung ist eine fachliche Einordnung, keine technische oder rechtliche Freigabe und keine Zusage, dass jeder Kandidat bereitsteht. Ungeklärte Quellen bleiben deaktiviert; andere Module können unabhängig fortschreiten.

## Klassifizierung der Datenquellen

### Tier 1 – operative Datenquellen

Diese Kandidaten liefern potenziell Zeitreihen, Prognosen oder Zustände für Entitäten. Die fachliche Nutzbarkeit hängt jeweils vom konkreten Produkt und seiner Freigabe ab.

| Quelle | Vorgesehene Nutzung und wesentliche Grenzen |
|---|---|
| Energy-Charts | Erzeugung, Last, Preise, Austausch und Prognosen; Limits und datensatzabhängige Rechte, besonders bei Preisen, prüfen. Frequenzmessort und Methode ausweisen. |
| SMARD | Deutsche Erzeugungs-, Last- und Marktzeitreihen; Definitions-, Schnittstellen- und Lizenzprüfung pro Reihe, insbesondere bei Großhandelspreisen. |
| ENTSO-E | Europäische Markt- und Grenzflussdaten; Zugang/Token und Rechte prüfen, Handels- und physikalische Flüsse getrennt halten. |
| StromGedacht | Regionaler Zustand und Prognosen nur für tatsächlich unterstützte Gebiete; ggf. PLZ zusätzlich zum Standort erforderlich. Private Nutzung, Vertrag und weitere Bedingungen vor Aktivierung prüfen; keine bundesweite Netzampel. |
| Netzfrequenz.info | Frequenz als möglicher Messwert; freigegebene Schnittstelle, Nutzung und Limits ungeklärt. Messort und -zeit ausweisen; nicht als gesichert verfügbar voraussetzen. |
| DWD / Bright Sky | Wetter, Prognosen und Warnungen für den lokalen Kontext, soweit das konkrete Produkt sie liefert. DWD-Direktzugang und Vermittler sind getrennte Abhängigkeiten; Standortübermittlung und Produktrechte prüfen. Wetter ist keine PV- oder Windleistungsmessung. |

Energy-Charts und SMARD sind keine automatisch austauschbaren Werte: Gebiet, Definition, Intervall, Revision und Datenalter müssen übereinstimmen. Insbesondere unterscheiden sich Frequenzmessorte. Ein Wechsel der Quelle wird sichtbar gemacht und nicht als nahtlos gleichwertiger Fallback behauptet.

### Tier 2 – Stammdatenquellen

| Quelle | Ausschließliche Rolle in dieser Klassifikation |
|---|---|
| Marktstammdatenregister | Metadaten registrierter Anlagen, keine aktuelle Leistung. |
| Kraftwerksliste der Bundesnetzagentur | Ergänzung und Abgleich von Anlagenstammdaten; abweichende Stände und Dubletten beachten. |
| Wikidata | Ergänzende, qualitätsgeprüfte Objekt- und Lageangaben; unsichere Zuordnungen kennzeichnen. |
| BKG | Produktabhängige Verwaltungsgrenzen und geografische Metadaten, keine Live-Netzgebiete. |

Ein vollständiger Import bei jeder Installation ist ausgeschlossen. Bevorzugt werden **build-zeitlich aufbereitete, versionierte, kompakte Datensätze**, sofern Download, Verarbeitung und Weitergabe erlaubt sind. Sie enthalten nur benötigte Felder, Herkunft, Datenstand, Lizenz- und Änderungshinweise sowie eine reproduzierbare Auswahl- und Abgleichmethodik. Alternativ sind ausdrücklich angestoßene optionale regionale Downloads oder vorgefertigte regionale Ausschnitte denkbar; Umfang, Aktualisierung, Integritätsprüfung, Speicherbedarf und Löschung müssen vorab klar sein. Kein stiller Download oder regelmäßiger Vollimport. Anlagenstandorte und Kapazitäten sind keine Echtzeitmessung; kleinräumige Daten nur bei zulässiger Veröffentlichung und ausreichender Qualität verwenden. Kartenkacheln sind nicht automatisch durch BKG-Metadaten oder deren Lizenz abgedeckt.

Weitere Kandidaten wie GIE AGSI+ oder Emissionsfaktoren aus der Quellenanalyse sind optionale spätere Erweiterungen, keine Voraussetzung der Kernintegration und nicht automatisch einem dieser Tiers freigegeben.

## Datenfluss und Module

`Primärquelle → quellenbezogene Adapter/Coordinator → normalisierte Datensätze → Analyse + lokaler Kontext → Empfehlungen → HA-Entitäten → Dashboard`

| Modul | Aufgabe und Grenze |
|---|---|
| **Core Data Layer** | Asynchrone quellenbezogene Adapter und unabhängig geplante `DataUpdateCoordinator`-Abrufe; Zugriff, Caching, Limits und Fehler pro Quelle kapseln. Normalisiert Einheiten und Zeitintervalle, erhält aber Originaldefinition und Herkunft. Ein Quellenausfall blockiert keine unabhängige Quelle. |
| **Energy Analysis Layer** | Rein fachliche, versionierte Berechnungen aus kompatiblen Datensätzen; liefert Ergebnis und Eingabequalität, ohne Daten zu beschaffen oder Geräte zu schalten. |
| **Local Energy Context** | Ordnet nach ausdrücklicher Aktivierung den HA-Standort verfügbaren Wetter-, Preis- und Regionaldaten zu. Lokale Erzeugungsprognosen nur aus einer geeigneten zusätzlichen Prognosequelle oder konfigurierten HA-Entität; Wetter allein reicht nicht. |
| **Recommendation Engine** | Bewertet globale und lokale Handlungsmöglichkeiten mit transparenten Regeln, Score, Confidence, Priorität und Begründung; verarbeitet Konflikte und Unsicherheit. Keine automatische Steuerung. |
| **Dashboard Layer** | Konsumiert ausschließlich HA-Zustände und später geeignet bereitgestellte Zeitreihen; keine direkten Fremd-API-Aufrufe. Darstellung und Lieferumfang siehe [Dashboardkonzept](DASHBOARD_CONCEPT.md). |

Pro normalisiertem Datensatz sind mindestens Quelle und Produkt/Definition, Wert und Einheit, Gebiet, Messung/Prognose/Schätzung, Intervall `[von, bis)`, Mess- bzw. Prognoseerstellungszeit, Abrufzeit, Aktualität, Qualitätsstatus und soweit verfügbar Revision zu führen. Zeit intern in UTC, Anzeige in HA-Zeitzone; Zeitumstellungen und überlappende Intervalle berücksichtigen. Null ist ein Messwert, niemals Ersatz für fehlende Daten. Abgelaufene Werte dürfen als letztes Ergebnis mit Zeitstempel angezeigt, aber nicht als aktuelle Eingabe verwendet werden. Unterschiedliche Veröffentlichungszyklen erhalten eigene, quellen- und reihenbezogene Frischegrenzen; konkrete Werte werden erst nach Anbieterprüfung und Tests festgelegt.

### Analyse: Berechnungsregeln

- **Nettoaustausch:** Bei gleicher Region, Flussart, Einheit und Intervall `Saldo = Import − Export`; positiver Saldo = Nettoimport, negativer = Nettoexport. `Nettoimport = max(Saldo, 0)`, `Nettoexport = max(−Saldo, 0)`. Teilweise fehlende Grenzen ergeben keinen vollständigen Saldo. Keine Vermischung von Handels- und physikalischen Flüssen.
- **EE-Anteil:** `100 × erneuerbare Erzeugung / gesamte Erzeugung` bzw. getrennt `/ Last`; nur bei definiertem vollständigem Zähler, passendem Nenner und Nenner > 0. Die lastbezogene Quote kann über 100 % liegen und ist kein individueller Verbrauchsmix. Energiewerte und mittlere Leistungen nicht ohne Intervallbezug vermischen.
- **Netzlastindikator:** nur bei explizit dokumentierter Bezugsgröße, etwa `Last / geeignete Referenzlast`; kein Messwert für lokale Netzauslastung, keine amtliche Netzsicherheitsbewertung. Ohne valide Referenz entfällt der Indikator.
- **Trend:** Differenz oder Steigung gegenüber einem festgelegten vergleichbaren Zeitfenster; Richtung, Zeitfenster und Einheit offenlegen. Lücken, Revisionen und unvergleichbare Intervalle dürfen keinen Trend vortäuschen.

## Empfehlungssystem

Empfehlungen sind unverbindliche Entscheidungshilfen, keine Netzschutz-, Preis- oder Komfortgarantie. Jede Regel hat eine stabile ID, Version, Geltungsgebiet, Zeitraum, erforderliche und optionale Eingaben, Qualitäts- und Ausschlussbedingungen sowie nachvollziehbare Schwellen. Folgende Regeln sind **fachliche Entwürfe**, keine behauptete Verfügbarkeit und keine bereits kalibrierten Grenzwerte:

| Empfehlung | Erforderliche Grundlage und fachliche Richtung |
|---|---|
| Strom jetzt nutzen | Aktuelle, frische und passende EE-/Last- oder Preiskennzahl; im Vergleich zum definierten Referenzzeitraum günstig. |
| Stromverbrauch verschieben | Vergleichbare aktuelle und zukünftige Intervalle mit hinreichend besserem späterem Zeitfenster; Zielintervall angeben. |
| Elektroauto laden | Günstiges aktuelles oder zukünftiges Energie-/Preisfenster; die Aussage betrifft das Zeitfenster, nicht die tatsächliche Ladefähigkeit. |
| Batteriespeicher laden | Günstiges Ladefenster; individuelle Aussage nur mit geeigneten verfügbaren Speicher-/Tarifdaten. |
| Batteriespeicher entladen | Im Vergleich hoher Bezugsanreiz; individuelle Aussage nur mit geeigneten verfügbaren Speicher-/Tarifdaten. |
| Wärmepumpe bevorzugt betreiben | Günstiges Zeitfenster; Wärmebedarf, Komfort und Anlagenfreigaben sind ohne passende Nutzerdaten unbekannt. |
| Flexible Verbraucher einschalten | Günstiges Zeitfenster; tatsächliche Flexibilität und Gerätefreigabe sind ohne passende Nutzerdaten unbekannt. |

**Bewertungsvertrag:** Für jede Regel und jedes Intervall werden nur tatsächlich vorhandene, räumlich und zeitlich passende Merkmale auf eine dokumentierte Eignung von 0 bis 100 normiert. Ein hoher Wert bedeutet bessere Eignung für genau diese Handlung. Beispielsweise wird ein Preis anhand eines festen, versionierten Vergleichsfensters bewertet; negative Preise bleiben gültig. Gewichtete Mittelwerte verwenden vorab definierte, nichtnegative Gewichte; nur optionale fehlende Merkmale dürfen entfallen und die verbleibenden Gewichte werden neu normiert. Erforderliche Merkmale, Referenz oder gültiges Zielintervall fehlen: kein Score, kein positives Ergebnis. Ohne definierte Normierung und kalibrierte Gewichte bleibt die Regel deaktiviert; Werte und Schwellen werden nicht als wissenschaftlich validiert ausgegeben.

**Confidence** ist ein Qualitätsindikator von 0 bis 100, keine Eintrittswahrscheinlichkeit. Für jede verwendete Eingabe werden Vollständigkeit, zeitliche Frische, räumliche Passung und Datenart/Prognosehorizont nach einem versionierten, offengelegten Schema bewertet; die niedrigste Teilbewertung begrenzt die Confidence der Empfehlung. Optionale Ausfälle und Einschränkungen senken sie zusätzlich nach dokumentierter Regel. Veraltete, fachlich unpassende oder fehlende Pflichtdaten sperren die Empfehlung unabhängig vom Score. Konkrete Faktoren, Mindest-Confidence und Schwellen sind vor Aktivierung anhand echter Daten zu begründen und zu testen.

**Ergebnis je Regel:** `status` = `recommended`, `neutral`, `not_recommended` oder `unavailable`; die drei bewerteten Zustände entstehen aus zwei versionierten Score-Schwellen bei ausreichender Confidence. `unavailable` hat keinen Score und keine Priorität, nennt den Grund und unterscheidet fehlende, veraltete, nicht abgedeckte und nicht freigegebene Eingaben. `priority` = `high`, `medium` oder `low` ordnet nur aktive Empfehlungen nach dokumentierten, regelübergreifend vergleichbaren Score-/Confidence-Schwellen; Gleichstand wird über eine feste Regel-ID aufgelöst. Zusätzlich: menschenlesbare Begründung mit wichtigsten Eingaben, Werten, Herkunft und Einschränkungen, Score, Confidence, Gebiet, Datenstand, Regelversion, Zielintervall und `valid_until` als frühestes Ende von Zielintervall und Fristen aller Pflichtdaten. Eine neue Berechnung ersetzt das Ergebnis bei Eingabeänderung; nach Ablauf wird es `unavailable`, nicht weiter positiv angezeigt.

**Konflikte:** Empfehlungen werden pro Handlung und Intervall verglichen, nicht über unterschiedliche Zeitfenster hinweg. Für denselben Speicher und dasselbe Intervall dürfen Laden und Entladen nicht gleichzeitig `recommended` sein: Bei ausreichendem Abstand gewinnt die höher bewertete Handlung; bei Gleichstand oder zu geringem, versioniertem Abstand werden beide neutralisiert und der Konflikt begründet. Globale und lokale Aussagen bleiben getrennt; abweichende räumliche oder tarifliche Grundlagen werden angezeigt statt zu einer scheinbar allgemeingültigen Aussage zusammengeführt. Kein Ergebnis löst selbst eine Automation aus.

## Lokale Empfehlungen

HA-Breitengrad und -Längengrad bestimmen nach Opt-in den Kontext; sie sind nicht automatisch eine PLZ, ein Netzgebiet oder die Lage einer konkreten PV-Anlage. Eine erforderliche PLZ, Gebotszone oder Anlage muss separat nachvollziehbar zugeordnet oder konfiguriert werden. An externe Wetterdienste übermittelte Koordinaten und Anbieter werden vor Aktivierung offengelegt; Diagnosen und Logs redigieren Koordinaten und Schlüssel. Ohne Einwilligung keine standortbezogene externe Abfrage.

| Lokaler Hinweis | Voraussetzungen und Aussagegrenze |
|---|---|
| Lokales PV-Fenster erwartet | Geeignete lokale PV-Leistungsprognose mit Anlagenbezug und Zeitfenster; Bewölkung allein ist keine Ertragsprognose. |
| Gute Ladezeit erwartet | Vergleichbare zukünftige Preis- und/oder geeignete PV-Fenster; für individuelle Kosten Tarif, Fahrzeug- bzw. Speicherbedingungen erforderlich. |
| Hohe EE-Erzeugung erwartet | Räumlich gekennzeichnete Wind-/Solarerzeugungsprognose; bundesweite Werte nicht als lokale Einspeisung ausgeben. |
| Lastverschiebung sinnvoll | Vergleichbare Ist- und Zukunftsfenster für Preis, EE oder verfügbare regionale Netzlage; spätere Einschränkungen und Zielintervall benennen. |

Wetterlage und Windlage sind Kontext, keine Leistungsprognose. Netzsituation ist nur für tatsächlich abgedeckte Regionen gültig; Einspeisebedingungen benötigen geeignete, gesondert verfügbare Daten und dürfen nicht aus Wetter oder Marktpreisen abgeleitet werden. Ist ein Faktor nicht verfügbar, wird er nicht erfunden: Für ihn erforderliche Regeln werden `unavailable`, unabhängige Regeln bleiben nutzbar. Globaler Börsenpreis ist weder individueller Tarif noch lokale Netzengpassinformation.

## Betrieb, Sicherheit und Umsetzung

Config Flow und Options Flow sind spätere Schnittstellen für Einrichtung, Quellenwahl und Zustimmung; Credentials sicher verwalten und in Diagnose/Logs redigieren. Diagnose zeigt Quellenstatus, Fehler, Datenstand und Abdeckung; Reparaturhinweise sind dauerhaften, handlungsbedürftigen Fehlern vorbehalten. Zeitlich begrenztes Caching, Bündelung, begrenzte Wiederholungen mit Backoff und quellenabhängige Intervalle reduzieren API-, Netzwerk- und CPU-Last; mehrere Installationen hinter einer IP können gemeinsame Limits treffen. Keine abrufgetriebene Sekundenanzeige versprechen.

Zeitreihen dürfen Recorder und Datenbank nicht durch große, häufig wechselnde Attribute überlasten. Historie und Langzeitstatistiken nutzen den HA-Recorder; die begrenzte Day-Ahead-Reihe wird aus dem Coordinator über einen authentifizierten WebSocket bereitgestellt. Forecast-Abfragen und Entity-Werte sind fixturebasiert implementiert, aber nicht live validiert; die einzelne HA-Entity ersetzt keine vollständige Zeitreihen-Schnittstelle. Datenqualität, Zeitumstellungen, negative Preise, Vorzeichen, Quellenausfall, Konflikte und Datenschutz bleiben explizite Testfälle. [Entitätenmodell](ENTITY_MODEL.md), [Dashboard](DASHBOARD_CONCEPT.md) und [Roadmap](ROADMAP.md) konkretisieren den Entwicklungsstand.
