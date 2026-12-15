# Quellenbericht: SMARD als zusätzliche Strompreisquelle

**Prüfstand:** 15. Dezember 2026. Die SMARD-Webplattform dokumentiert offene
Datennutzung und bietet JSON-Endpunkte hinter den Diagrammen. Die API-
Spezifikation ist jedoch eine community-gepflegte Beschreibung, kein
verbindlicher öffentlicher Servicevertrag. Live-Abfragen waren wegen
DNS-Problemen nicht möglich.

## Nutzbare Endpunkte

In der [community-gepflegten OpenAPI-Spezifikation](https://github.com/bundesAPI/smard-api)
sind zwei HTTP-GET-Muster ohne Authentifizierung beschrieben:

```text
https://www.smard.de/app/chart_data/{filter}/{region}/index_{resolution}.json
https://www.smard.de/app/chart_data/{filter}/{region}/{filter}_{region}_{resolution}_{timestamp}.json
```

Das erste liefert verfügbare Zeitfenster als Millisekunden-Unix-Timestamps;
das zweite liefert die Zeitreihe für ein Fenster. Unterstützte Auflösungen:
`quarterhour`, `hour`, `day`, `week`, `month`, `year`. Antworten haben laut
community OpenAPI `meta_data` und `series`; ein 404 kann eine nicht verfügbare
Filter-/Regions-/Auflösungskombination oder inkonsistente Copy-Parameter
bedeuten. Der Zeitreihenendpunkt ist ein Webplattform-Endpunkt, nicht durch
einen offiziellen versionierten Servicevertrag mit SLA, Rate-Limits oder
Deprecation-Regeln abgesichert. Vor Adapterfreigabe Live-Status, Antwortform,
Nullwerte, Revisionen und zulässige Frequenz prüfen.

## Lizenz und Vergleich mit Energy Charts

Die [offizielle SMARD-Datennutzung](https://www.smard.de/home/datennutzung)
erklärt die veröffentlichten Daten zu Marktdaten und herunterladbaren
Zeitreihen als CC BY 4.0 und verlangt die Attribution
`Bundesnetzagentur | SMARD.de`. Das stützt die Datennutzung, ersetzt aber
nicht die Prüfung der konkreten Reihe und ihres Datums. Die API selbst hat
keine dokumentierte Garantie für den maschinellen Zugriff oder ein
veröffentliches Request-Limit gefunden.

| Reihe / Filter | SMARD | Vergleich zur aktuellen Energy-Charts-Reihe | Noch zu verifizieren |
|---|---|---|---|
| Day-Ahead-Preis, `4169`, Region `DE-LU` | Historische Marktpreise; viertelstündliche Auflösung verfügbar. Für neue Daten ist Viertelstunde besonders relevant, da Day-Ahead-Marktzeiträume ab 1.10.2025 15 Minuten betragen. `EUR/MWh` für echte Preiswerte aus Beispiel/Metadaten bestätigen. | Energy Charts liefert DE-LU Day-Ahead-Werte über seine Preis-Endpunkte. Vor Vergleich identische Gebotszone, Preisintervall und Handels-/Lieferzeit sicherstellen. SMARD kann eine zusätzliche ausdrücklich gewählte Quelle sein, **kein automatischer Fallback**. | Aktuelle Filter-ID/Index, reale Viertelstundenantwort, Veröffentlichungszeit, Korrekturen, negative Werte und Lizenz der konkreten Preisreihe. Bestehende Entity-IDs und Preissemantik unverändert halten. |
| Last, `410`, Region `DE` | Als „Stromverbrauch: Gesamt (Netzlast)“ katalogisiert. Viertelstunden-/Stundenreihen sind dokumentiert. | Energy-Charts `public_power` stellt öffentliche Last bereit; Bezeichnung allein beweist weder identische Bilanzgrenze noch Mess-/Schätzmethode. | Einheit, Null-/fehlende Werte, Gebiet, Veröffentlichungsverzug und Definition mit synchronisierten Datenproben vergleichen. Nicht als Haushaltsverbrauch labeln. |
| Erzeugung / Mix | Community API-Liste enthält u.a. `1223` Braunkohle, `1224` Kernenergie, `1225` Wind offshore, `1226` Wasserkraft, `1227` sonstige konventionelle, `1228` sonstige erneuerbare, `4066` Biomasse, `4067` Wind onshore, `4068` PV, `4069` Steinkohle, `4070` Pumpspeicher, `4071` Erdgas. | Energy-Charts `public_power` enthält nach seinem Antwortvertrag serienbasierte öffentliche Erzeugung. Ähnliche Namen reichen nicht für gleiche Klassifikation oder Bilanzabdeckung. | Mapping, Abfall/Öl/Kohlegas/Geothermie, Kernkraft, Pumpspeicher, nicht klassifizierte Erzeugung, Einheit und gleichzeitig verfügbare Werte in Originalantworten abgleichen. Keine Summen aus unvollständigen Reihen bilden. |

Preis-Historie und Last-/Mix-Zeitreihen sind keine Prognosen. Nichts in SMARD
ersetzt den vereinbarten ausschließlich Energy-Charts-basierten Forecast.
Ebenso keine Kombination einzelner SMARD- und Energy-Charts-Zeitpunkte zu
einer künstlichen durchgängigen Zeitreihe.

## Lizenz, Limits und Eignung

Die offizielle Datennutzungsseite nennt CC BY 4.0, kostenlose Weiterverwendung
und exakte Quellenangabe. Die API-URL-Struktur und Filter-IDs sind dagegen
durch externe Dokumentation und beobachtete Plattformstruktur bekannt; sie
sind nicht als stabiler Vertrag zu behandeln. Dokumentierte Limits, API-
Version, Service-Level und Benachrichtigung über Änderungen fehlen. Mit
seltenen, gecachten Abrufen beginnen, Retry/Backoff verwenden und 404,
429/5xx, fehlerhafte JSON-Antworten sowie Datenrevisionen ausdrücklich
behandeln.

**Teilweise implementierbar**, wenn die direkte Abfrage erfolgreich getestet
und für den Einsatz schriftlich/auf Originalseiten abgesichert wurde. Die
SMARD-Datenlizenz ist im Grundsatz gut belegt; die technische
Serviceverfügbarkeit und ein langfristiges API-Versprechen bleiben offen.
Ein Adapter darf Preis-Entities nicht umbenennen, keine Alias-Entities
erzeugen und bestehende Nutzer nicht still umschalten. Eine neue
Quellenauswahl muss explizit sein und die Herkunft pro Messwert ausweisen.

## Quellen

- [SMARD Datennutzung](https://www.smard.de/home/datennutzung) (offiziell)
- [SMARD Daten herunterladen](https://www.smard.de/home/downloadcenter)
- [Community-gepflegte SMARD OpenAPI und Filterkatalog](https://github.com/bundesAPI/smard-api)
- [Energy-Charts API und Antwortlizenz](https://api.energy-charts.info/)
- [SMARD-CLI: Beispiele zu Filter 4169 und Auflösungen](https://maschinenlesbar.org/smard-cli/usage/) — ergänzende Drittquelle, kein Anbieter-Vertrag.
