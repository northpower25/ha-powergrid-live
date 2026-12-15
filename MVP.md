# MVP-Definition und Releaseplanung

Diese historische Releaseplanung beschreibt nicht den aktuellen
Implementierungsstand. Bei widersprüchlichen Planungen gelten die
[aktuellen Projektentscheidungen](docs/DECISIONS.md#2026-12-15-methodik-und-migration);
den Stand der Funktionen zeigt die [Feature-Gap-Analyse](feature_gap_analyse.md).

Die aktuelle fixturebasierte Weiterentwicklung (Forecasts, CBPF-Flüsse,
Bright-Sky-Lokalwetter und Grid Stress v2) erweitert diese historische
Releaseplanung, ohne eine Live- oder Rechtsprüfung zu behaupten. Siehe
[Implementierungs-Backlog](IMPLEMENTATION_BACKLOG.md) und
[Migrationshinweise](docs/MIGRATION_NOTES.md). AGSI+ und SMARD bleiben aus.

## Entscheidung

**v0.1** ist ein installierbares, über HACS nutzbares erstes Release für Deutschland mit **Energy-Charts als einziger Datenquelle**: Netzfrequenz und Abweichung, Erzeugungsanteile für EE, Wind, Solar und fossil, Erzeugung und Last sowie aktueller und nächster Day-Ahead-Börsenpreis. Eine minimale Einrichtung, Quellenzustand und Diagnose gehören wegen Bedienbarkeit und Fehlertransparenz dazu. Die vollständige Liste verbindlicher Entitäten steht unten. Die Frequenz ist ein Messwert an einem Messort, der Preis kein Haushaltsstrompreis.

**Nicht in v0.1:** Empfehlungen, lokale Daten, Prognosen, regionale Netzampel, Grenzflüsse, CO₂, Stammdaten, Karten, automatische Steuerung und ein mitgeliefertes Dashboard. Stattdessen sind die Entitäten in HA-eigenen Standardkarten nutzbar und ihre Anzeige wird dokumentiert. Die beiden gewünschten Empfehlungen werden auf **v0.5** verschoben: Ein nachvollziehbarer Vergleich zukünftiger Preisintervalle, validierte Schwellen und die Qualitätssicherung für Score und Confidence sind mehr als ein einzelner aktueller Wert. Ein schnelleres Release rechtfertigt keine scheinbar verlässlichen Handlungsempfehlungen.

Dies ist eine **Planung**, keine Implementierung und keine Freigabe der Daten. Die Release-Gates gelten auch für eine frühe HACS-Veröffentlichung; sie werden nicht zugunsten eines schnellen Releases umgangen. Die Architektur bleibt die fachliche Grundlage; die Website ist lediglich Referenz. Die Forderung nach einer vollständigen Website-Direktanalyse am Ende von `SOURCES.md` ist gemäß [Architektur](ARCHITECTURE.md#ziel-und-entscheidungsgrundlage) überholt.

## Quellenpriorisierung

Die Kategorie bezeichnet den frühesten geplanten Einsatz, nicht die Eignung oder eine Freigabe. **Spätere Erweiterung** umfasst auch rein fachliche Referenzen und nicht zugesagte Kandidaten. Für alle tatsächlich genutzten Produkte vor Implementierung Originaldokumentation, Lizenz und Attribution, maschinellen Zugriff, Limits, Semantik, Verfügbarkeit, Frische und Datenschutz prüfen; Antworten mit abweichenden Preis-Lizenzen gesondert bewerten.

| Quelle | Kategorie | Entscheidung und Risiken für HA |
|---|---|---|
| Energy-Charts / Fraunhofer ISE | MVP | Eine dokumentierte API bündelt potenziell Frequenz, Mix, Last und Preise und minimiert Adapter und laufende Wartung. Konkrete Endpunkte, Authentifizierung, Datenabdeckung, Stabilität und Antwortlizenzen sind unbestätigt; Namensnennung und besonders Preisrechte je Gebotszone prüfen. Indexierte Limits sind niedrig und können sich ändern; zeitgesteuert bündeln, cachen und Backoff verwenden, auch bei mehreren Installationen pro IP. Keine Sekundentakt-Zusage. |
| SMARD / Bundesnetzagentur | Version 0.5 | Kandidat für ergänzende bzw. explizit gewählte deutsche Reihen; hoher fachlicher Nutzen, aber nach Analyse keine bestätigte dauerhafte maschinelle API-Zusage und unbekannte Limits. Aktuelle Datennutzung/Attribution und insbesondere Großhandelspreisrechte prüfen. Kein stiller Fallback auf anders definierte Werte. |
| ENTSO-E Transparency Platform | Version 1.0 | Kandidat für Flüsse und europäische Daten; dokumentierte API, aber persönlicher Token, datensatzabhängige Rechte, Limits und komplexere Gebiets-/Flusssemantik erhöhen HA-Einrichtungs- und Wartungsaufwand. Optional und nur nach Freigabe. |
| StromGedacht / TransnetBW | Version 1.0 | Optionaler regionaler Status; Abdeckung, Vertrag, private Nutzung, Zustimmung und aktuelle Abrufgrenzen vor Aktivierung klären. Nicht bundesweit; zusätzliche PLZ kann nötig sein. |
| Netzfrequenz.info | Spätere Erweiterung | Frequenz ist nützlich, aber Schnittstelle, Stabilität, Lizenz und Limits sind unbestätigt. Kein automatischer Ersatz für eine andere Messstelle; keine Voraussetzung für v0.1. |
| DWD | Version 1.0 | Optionaler Wetterkontext; produktspezifische Datenrechte, Veröffentlichung und maschinelle Nutzung prüfen. Direkte Datenformate erhöhen Implementierungsaufwand; Standortfreigabe erforderlich. |
| Bright Sky | Version 1.0 | Optionaler Vermittler für DWD-Wetter statt stillschweigend zusätzlicher Pflichtquelle. Dienstbedingungen, Limits, Verfügbarkeit und Standortübertragung gesondert prüfen; eigene Betriebsabhängigkeit. |
| GIE AGSI+ | Spätere Erweiterung | Gasspeicher ist kein Strom-MVP; Registrierung, Zugang, Limits und Rechte ungeklärt, zusätzlicher Token und Pflegeaufwand. |
| Marktstammdatenregister | Spätere Erweiterung | Anlagenmetadaten statt Messwerte; großer Gesamtexport, Nutzungs- und Zugriffsvorgaben und Aktualisierung sind aufwendig. Nur später freigegebene, versionierte Ausschnitte; kein Vollimport je Installation. |
| Kraftwerksliste der Bundesnetzagentur | Spätere Erweiterung | Ergänzende Stammdaten; konkretes Produkt, Rechte, maschineller Abruf und Datenabgleich/Dubletten prüfen. Kein Live-Wert, kein Pflichtdownload. |
| Wikidata | Spätere Erweiterung | CC0-Daten sind grundsätzlich nützlich für Lagen, aber Objektqualität, Abgleich, Dienstlimits und externe Medienrechte bleiben zu prüfen. Keine Live-Abhängigkeit des MVP. |
| GeoBasis-DE / BKG | Spätere Erweiterung | Grenzen/Kartenmetadaten nur mit produktspezifisch geprüfter Lizenz, Attribution und Updates; konkretes Produkt und Zugang ungeklärt. Kachelbereitstellung nicht vorausgesetzt. |
| Emissionsfaktoren UBA/IPCC | Spätere Erweiterung | Relevanter Kontext, aber konkrete Publikation, Version, Lizenz und belastbare Methodik fehlen; keine Live-API vorausgesetzt. Hoher fachlicher Pflegeaufwand. |
| Stromnetz Live | Spätere Erweiterung | Ausschließlich fachliche Referenz, **keine unterstützte Datenquelle** – weder in dieser noch in einer späteren Version. Kein Scraping, kein internes API und keine Übernahme geschützter Assets. |

### Freigabe und Blocker von v0.1

Vor Implementierung der jeweiligen Reihe sind beim Anbieter insbesondere Frequenz-Messort/-zeit, vollständige und kompatible Erzeugungskategorien samt Lastdefinition, Gebotszone Deutschland sowie aktuelle und nächste Preisintervalle inklusive Lizenz zu verifizieren. Die Kandidaten in `SOURCES.md` beweisen weder tatsächliche Abdeckung noch Nutzungsrecht. Für Frequenz, Mix/Last und Preise werden voneinander unabhängige Fehler- und Frischezustände benötigt, auch wenn sie denselben Anbieter nutzen.

**Releaseentscheidung:** Alle unten mit **MVP** markierten Entitäten und die beschriebenen Qualitätskriterien sind Pflicht. Ist ein Pflichtdatensatz dauerhaft rechtlich oder technisch nicht nutzbar, wird v0.1 in diesem Umfang **nicht freigegeben**. Keine stillschweigende Ersatzquelle, kein erfundener Wert und keine Umetikettierung als gleichwertig; stattdessen den Scope oder eine ausdrücklich geprüfte neue Quelle vor einem Release gesondert entscheiden und die Planung aktualisieren. Vorübergehende Ausfälle nach Freigabe machen nur betroffene Entitäten nicht verfügbar und blockieren nicht andere Datenbereiche.

## Entitätenpriorisierung

Vollständige Zuordnung aller IDs und Muster aus [ENTITY_MODEL.md](ENTITY_MODEL.md). Kurznamen in der Tabelle haben das dortige Präfix `sensor.stromnetz_live_`, sofern `binary_sensor:` nicht angegeben ist. `<country>`, `<source>`, `<scope>` und `<rule>` sind Platzhalter aus dem Zielmodell, keine tatsächlichen IDs. Muster gelten für alle passenden Instanzen; für Empfehlungsmuster ist die Einstufung nach Regel und Geltungsbereich zusätzlich konkretisiert.

**Kategorien:** MVP = Pflicht in v0.1; Post-MVP = geplante Folgefunktion mit unten genanntem frühestem Release; Optional = frühestens im genannten Release nach bewusster Aktivierung und Freigabe, nicht Release-Blocker; Nicht geplant = aktuell kein Umsetzungsziel. Der jeweilige Grund nennt Nutzen, Quellenabhängigkeit sowie Implementierungs- und Wartungsaufwand; zusammengefasste IDs teilen denselben Grund.

| Entität(en) | Kategorie | Begründung: Nutzen; Quelle; Implementierung und Wartung |
|---|---|---|
| `grid_frequency` | MVP | Hoher Netzüberblick; Energy-Charts-Frequenz und Messortfreigabe erforderlich; einfacher Sensor, aber Aktualität und Limits regelmäßig prüfen. |
| `grid_frequency_deviation` | MVP | Anschauliche Abweichung; benötigt dieselbe gültige Frequenz; einfache Subtraktion von 50 Hz, geringer Zusatzaufwand. |
| `grid_frequency_updated` | MVP | Wesentlich für Interpretation verzögerter Messung; Frequenzzeitstempel erforderlich; einfacher Diagnosesensor, geringer Pflegeaufwand. |
| `regional_grid_status`, `binary_sensor:regional_grid_warning` | Optional (1.0) | Regionaler Nutzen; StromGedacht-Abdeckung und Vertrag erforderlich; PLZ, Zustandsmapping und Anbieterbedingungen erhöhen Aufwand. |
| `binary_sensor:frequency_outside_range` | Nicht geplant | Warnung könnte Sicherheit suggerieren; benötigt Frequenz und belastbare Schwelle; Grenzwertpflege und Fehlalarmrisiko stehen nicht im Verhältnis zum Nutzen. |
| `renewables_share_generation` | MVP | Zentrale EE-Kennzahl; vollständige kompatible Energy-Charts-Erzeugung erforderlich; Aggregation und Kategorienpflege nötig. |
| `renewables_share_load` | Post-MVP (0.5) | Ergänzt Verbrauchsperspektive; benötigt kompatible EE-Erzeugung und Last; zusätzliche Nenner-/Definitionsprüfung und Pflege. |
| `wind_share_generation`, `solar_share_generation`, `fossil_share_generation` | MVP | Verständlicher Strommix; vollständige kompatible Energy-Charts-Kategorien erforderlich; Aggregationsregeln und Änderungen an Kategorien pflegen. |
| `hydro_share_generation`, `biomass_share_generation` | Post-MVP (0.5) | Detailnutzen kleiner; passende Erzeugungskategorien und gemeinsamer Nenner nötig; weitere Zuordnung und Kategorienpflege. |
| `generation_total` | MVP | Basisüberblick und Nenner; vollständige definierte Energy-Charts-Erzeugung erforderlich; Summenvalidierung und Quellenänderungen pflegen. |
| `generation_renewable` | Post-MVP (0.5) | Nützliche absolute Ergänzung; kompatible erneuerbare Reihen erforderlich; Aggregations- und Zuordnungspflege. |
| `generation_wind_onshore`, `generation_wind_offshore`, `generation_solar` | Post-MVP (0.5) | Detailanalyse mit hohem Zusatznutzen; passende Energy-Charts-Kategorien vorausgesetzt; mehrere Sensoren und Kategoriepflege. |
| `generation_hydro`, `generation_biomass`, `generation_lignite`, `generation_hard_coal`, `generation_gas`, `generation_other` | Post-MVP (0.5) | Detaillierter Mix; konsistente Quelldefinitionen erforderlich; viele Zuordnungen und dauerhafte Pflege, insbesondere `other`. |
| `generation_pumped_storage` | Optional (1.0) | Spezialnutzen; passend abgegrenzte Erzeugungsreihe nötig; Trennung von Verbrauch und Quellenänderungen erhöht Aufwand. |
| `load` | MVP | Grundlegender Kontext zur Erzeugung; Energy-Charts-Last mit dokumentierter Definition nötig; einfacher Sensor mit Frische- und Definitionspflege. |
| `residual_load` | Post-MVP (0.5) | Hilft bei Einordnung; kompatible Last und EE-Definition bzw. passende Quellreihe nötig; Formel und Änderungen prüfen. |
| `pumped_storage_consumption` | Optional (1.0) | Spezialnutzen; separat ausgewiesene Last benötigt; Abgrenzung zur Gesamtlast erfordert zusätzliche Prüfung und Pflege. |
| `import_total`, `export_total` | Post-MVP (0.5) | Nützlicher Austauschüberblick; vollständige kompatible Grenzflussreihen von Energy-Charts oder freigegebenem SMARD nötig; Richtung und Flussart pflegen. |
| `import_by_neighbor_<country>`, `export_by_neighbor_<country>` | Optional (1.0) | Detailnutzen je Nachbar; vollständige geeignete Flussreihen, ggf. ENTSO-E und Token erforderlich; viele Entitäten und Grenzzuordnungen erhöhen Wartung. |
| `net_import`, `net_export` | Post-MVP (0.5) | Gut verständlicher Saldo; vollständige kompatible Im-/Exporte nötig; Vorzeichen, Vollständigkeit und Revisionen laufend prüfen. |
| `load_indicator` | Optional (1.0) | Vergleich mit Referenz kann helfen; geeignete Referenzlast erforderlich; Methodik und Grenzen pflegen, keine Aussage über lokale Leitungen. |
| `load_trend` | Post-MVP (0.5) | Einfache zeitliche Einordnung; vergleichbare gültige Lasthistorie nötig; Zeitfenster und Lückenbehandlung pflegen. |
| `carbon_intensity` | Optional (1.0) | Emissionskontext; kompatibler Mix und identifizierte lizenzierte Faktoren nötig; Methodik und Faktorversionen sind pflegeintensiv. |
| `carbon_emissions_today` | Nicht geplant | Tagesbilanz ohne vollständige Daten leicht irreführend; benötigt vollständige Zeitreihen und belastbare Faktoren; Revisionen, Tagesgrenzen und Methodik verursachen hohen Aufwand. |
| `day_ahead_price`, `day_ahead_price_next_interval` | MVP | Aktueller und nächster Marktpreis liefern direkten Nutzen; lizenzierte Energy-Charts-Preisintervalle der deutschen Gebotszone nötig; Zeitgrenzen, negative Preise und Lizenzänderungen pflegen. |
| `estimated_household_price` | Optional (1.0) | Individueller Preis nützlich, aber Tarifbestandteile und Vertragsdaten nötig; komplexe Preisregeln und laufende Tarifpflege, keine Garantie. |
| `binary_sensor:negative_day_ahead_price` | Post-MVP (0.5) | Praktischer Hinweis auf negative Börsenpreise; gültiger Preis erforderlich; einfache Regel mit geringem Wartungsaufwand, kein Haushaltskostensignal. |
| `forecast_generation_wind`, `forecast_generation_solar`, `forecast_load`, `forecast_renewables_share`, `forecast_valid_at` | Post-MVP (0.5) | Prognosen erhöhen Planungswert; lizenzierte Energy-Charts-Prognosereihen mit passendem Zeitbezug nötig; Prognosequalität und begrenzte Zeitreihenpflege aufwendig. |
| `forecast_grid_status` | Optional (1.0) | Regionaler Planungsnutzen; freigegebene StromGedacht-Prognose und Abdeckung nötig; Regionszuordnung und API-Bedingungen pflegen. |
| `<scope>_<rule>_recommendation` | Post-MVP (0.5 global), Optional (1.0 lokal) | Hinweise bieten Handlungsnutzen; global gültige vergleichbare Preisfenster, lokal geeignete Kontext-/Prognoseeingaben nötig; Versionierung, Begründung und Qualitätsprüfung erhöhen Aufwand. |
| `<scope>_<rule>_score` | Post-MVP (0.5 global), Optional (1.0 lokal) | Transparenz der Bewertung; gleiche Eingaben wie die jeweilige Empfehlung; Normierung und Schwellen müssen geprüft und gepflegt werden. |
| `<scope>_<rule>_confidence` | Post-MVP (0.5 global), Optional (1.0 lokal) | Macht Datenqualität sichtbar; Frische, Vollständigkeit und Passung je Eingabe nötig; Qualitätsmodell und Grenzwerte pflegen. |
| `<scope>_<rule>_valid_until` | Post-MVP (0.5 global), Optional (1.0 lokal) | Verhindert überholte Hinweise; Intervall und Fristen aller Pflichteingaben nötig; Ablauf und Zeitzonen testen und pflegen. |
| `local_pv_forecast`, `local_context_updated` | Optional (1.0) | Lokaler Mehrwert; geeignete PV-Prognose mit Anlagenbezug bzw. freigegebener lokaler Kontext nötig; Einwilligung, Datenzuordnung und Wartung zusätzlicher Dienste. Wetter allein ist keine PV-Prognose. |
| `<source>_status`, `<source>_last_success` | MVP (Energy-Charts), Optional (weitere Quellen ab deren Version) | Fehler und Datenalter sichtbar; benötigt Status bzw. erfolgreichen Abruf des jeweiligen Adapters; geringer Zusatzaufwand, fortlaufende Fehler-/Frischepflege. |

Die vier Empfehlungsmuster gelten in **v0.5 ausschließlich** für die globalen Regeln „Strom jetzt nutzen“ und „Stromverbrauch verschieben“. Globale EV-, Speicher-, Wärmepumpen- und flexible-Verbraucher-Regeln sowie lokale PV-, Ladezeit-, EE- und Lastverschiebungsregeln sind **Optional ab 1.0**; sie benötigen jeweils geeignete weitere Eingaben und sind kein 1.0-Release-Blocker. Für alle diese Muster gelten dieselben Nutzen-, Quellen- und Aufwandseinschätzungen wie in den jeweiligen Tabellenzeilen.

## Versionen und Abnahme

### v0.1 – nutzbare Basis

- **Quelle:** ausschließlich Energy-Charts, nur nach oben beschriebener Prüfung; kein stiller Anbieterwechsel.
- **Entitäten:** alle und nur die als MVP klassifizierten Entitäten bzw. Energy-Charts-Instanzen der Diagnosemuster. Anzeige des Quellenprodukts, Datenzeitpunkts, der Gebotszone, Preisintervalle und des Frequenzmessorts. Datenalter und getrennte Verfügbarkeit je Datenbereich auch ohne zusätzliche Entitäten erkennbar.
- **Dashboard:** kein ausgeliefertes Dashboard, keine Dashboard-Datei; kurze Anleitung zur manuellen Anzeige mit HA-Standardkarten und Recorder-Verlauf. Keine fremden Karten oder Custom Cards.
- **Empfehlungen:** keine. Keine Automationen oder Geräteaktionen.
- **Optional:** keine weiteren Quellen oder Funktionsbereiche; Recorder-Historie richtet sich nach der HA-Konfiguration.
- **Release-Gate:** Einrichtung über HA-Oberfläche, saubere Installation/Deinstallation und Neustart, stabile IDs und passende Einheiten; dokumentierte unterstützte HA-Version, Datenquellen/Attribution und Grenzen; HACS-Metadaten und dann gültige HACS-/HA-Prüfungen, versioniertes GitHub-Release und Installationsanleitung. HACS-Kompatibilität/Veröffentlichung nicht behaupten, bevor die tatsächlichen Anforderungen und gegebenenfalls Aufnahmekriterien geprüft sind.
- **Fachliche Abnahme:** Pflichtwerte aus freigegebenen Reihen mit dokumentierter Herkunft, Mess-/Intervallzeit und Frische; korrekte EE-, Wind-, Solar- und Fossildefinitionen und Nenner, keine partiellen Summen als vollständig. Anbieterverzug ist sichtbar, Frequenz ist keine Netzsicherheitsbewertung und Preise sind keine Endkundentarife.
- **Fehlerfälle:** Tests mit repräsentativen Daten und simuliertem Anbieterfehler, Ablauf, fehlenden Kategorien, Nullnenner, Zeitumstellung, Intervallwechsel, negativen Preisen und Revisionen; keine Null als Ersatz und keine Datenbereich-übergreifende Ausfallsperre. Abruf-/Retry-Budget gegen aktuelle Limits prüfen, keine häufigen unbeschränkten Recorder-Attribute oder Geheimnisse in Diagnose.

### v0.5 – Einordnung und Empfehlungen

- **Quellen:** Energy-Charts bleibt Basis; SMARD wird nach produktbezogener Freigabe als ergänzende, ausdrücklich gewählte Quelle unterstützt, nicht als automatischer gleichwertiger Fallback. Gesperrte SMARD-Reihen sind kein Blocker für Energy-Charts.
- **Entitäten:** v0.1 plus alle oben als Post-MVP (0.5) markierten Mess-, Analyse- und Prognoseentitäten, sofern die konkrete Reihe freigegeben und vollständig verfügbar ist. Nicht freigabefähige Reihen werden im Release dokumentiert und bleiben unangebunden; keine erfundenen Daten. Empfehlungsmuster für die zwei globalen Regeln.
- **Dashboard:** dokumentierte, manuell übernommene Beispielkonfiguration mit HA-Standard-Cards für Überblick, Mix, Preise, Datenstatus und die beiden Hinweise; kein automatisches Überschreiben und keine Custom-Card-Pflicht. Historie nur soweit Recorder sie führt.
- **Empfehlungen:** „Strom jetzt nutzen“ und „Stromverbrauch verschieben“ als unverbindliche globale Börsenpreis-Zeitfenster. Beide erfordern geeignete lizenzierte, frische und vergleichbare Preisreihen einschließlich Zukunftsintervallen, definierte Vergleichsfenster, versionierte Bewertung, Score, Confidence, Status, Priorität, Begründung und Ablauf gemäß [Architektur](ARCHITECTURE.md#empfehlungssystem). Fehlende Zukunftsintervalle verhindern die Verschiebungsempfehlung. Negative Preise und Zeitumstellungen testen; kein persönlicher Tarif und keine Steuerung. Können Regeln oder Preisrechte nicht belastbar freigegeben werden, bleiben die Empfehlungen deaktiviert und v0.5 wird in diesem geplanten Umfang nicht als vollständig erklärt.
- **Optional:** keine Pflicht zu lokalem Standort, Karten oder Stammdaten.

### v1.0 – stabiler Ausbau

- **Quellen:** Energy-Charts und freigegebene SMARD-Reihen; ENTSO-E, StromGedacht und ein geeigneter DWD- oder Bright-Sky-Zugang nur optional nach ausdrücklicher Aktivierung und jeweiliger Freigabe. Keine Abhängigkeit von allen Zusatzdiensten für das Kern-Release.
- **Entitäten:** v0.5-Bestand stabilisieren; optionale Entitäten und Regelinstanzen gemäß Tabelle nur bei vorhandener passender Quelle, Nutzerzustimmung und ausreichender Datenqualität. Emissionsfaktoren sind erst spätere Erweiterung: CO₂ bleibt daher bis zu ihrer separaten Freigabe optional und ist kein garantierter 1.0-Bestandteil.
- **Dashboard:** optionales Standard-Cards-Beispiel um verfügbare Austausch-, Prognose- und lokale Werte erweitern; Zukunftszeitreihen erst bei geeigneter begrenzter HA-Schnittstelle. Keine Karte ohne separat geprüfte Daten, Rechte und Datenschutzfreigabe.
- **Empfehlungen:** v0.5-Regeln stabilisieren; optionale gerätebezogene und lokale Regeln nur mit geeigneten Eingaben, Konfliktbehandlung und transparenter Unsicherheit. Standortübermittlung nur nach Opt-in; Wetter ersetzt keine PV-Leistungsprognose. Keine automatische Schaltung.
- **Optional:** regionaler Status und ENTSO-E-Token, Wetterkontext, lokale HA-PV-Prognose oder separat freigegebene Prognosequelle; keine Tier-2-Vollimporte. Ausgabe der nicht verfügbaren Funktionen ohne Blockade unabhängiger Datenbereiche.
- **Release-Gate:** stabile Migration und IDs, Wiederherstellung nach Ausfall, Dokumentation und getestete unterstützte HA-Versionen; Abgrenzung und Zustimmung für jede optionale Quelle. Fachliche und rechtliche Verfügbarkeit der optionalen Quellen ist keine Bedingung für das Kern-Release.

## Konkrete Umsetzungsreihenfolge

1. **Daten-Gate:** Energy-Charts-Originaldokumentation und repräsentative Antworten für alle v0.1-Pflichtreihen prüfen; Lizenz, Limits, Messort, Gebiet, Einheiten, Intervalle und Vollständigkeit dokumentieren. Ungeeignete Pflichtreihe blockiert Releaseentscheidung.
2. **Basisgerüst:** HA-/HACS-Metadaten, unterstützte Versionen, Installations- und Testgerüst erstellen; Installierbarkeit und Neustart ohne funktionsfähige Datenquelle testen.
3. **Einrichtung:** minimalen Config Flow für den deutschen Basisumfang erstellen; fehlgeschlagene Ersteinrichtung, erneute Einrichtung und Entfernen testen.
4. **Datenverwaltung:** asynchronen Coordinator mit getrennten Zuständen je Frequenz-, Mix-/Last- und Preisbereich, Zeitstempeln, Cache, Frische, Limits und begrenztem Backoff entwickeln; mit Fixtures und Fehlern testen.
5. **Erste Quelle:** freigegebene Energy-Charts-Reihen schrittweise anbinden; Antwortvalidierung, Rechte und Herkunft pro Reihe kontrollieren. Kein weiterer Adapter im MVP.
6. **Basissensoren:** zuerst Frequenz und Diagnosezeit, dann Erzeugung/Last und Anteile, schließlich Preisintervalle; nach jedem Schritt Einheiten, Summen, Verfügbarkeit und Revisionen testen.
7. **Diagnose und Betrieb:** Quellenstatus, letzte erfolgreiche Aktualisierung, redigierte Diagnose, Fehlererholung und begrenzte Recorder-Last testen; Quellenausfall darf andere Bereiche nicht unbrauchbar machen.
8. **Anzeige und Veröffentlichung:** Anleitung für HA-Standardkarten erstellen, ohne Dashboard-Datei; alle v0.1-Abnahmekriterien einschließlich HACS/HA-Prüfungen und Attribution erfüllen und versioniertes Release veröffentlichen.
9. **v0.5:** SMARD und Prognosen nur nach Freigabe ergänzen, danach Preisfenster-/Empfehlungsregeln samt Qualitätstests und optionales Dashboard-Beispiel.
10. **v1.0:** Stabilisierung und optionale lokale/regionale Funktionen mit separater Quellenfreigabe, Opt-in und Datenschutz; optionale Funktionen nicht zur Voraussetzung für den Kern machen.
