# Quellenbericht: AGSI+ Gasspeicher

**Prüfstand:** 15. Dezember 2026. **Ergebnis:** AGSI+ bietet eine
dokumentierte API mit personenbezogenem API-Zugang und täglichen
Länderwerten. Die öffentliche API und eine aktuelle Deutschland-Antwort
konnten in dieser Umgebung wegen DNS nicht live abgerufen werden.

## Zugang und Authentifizierung

Die [GIE-API-Dokumentation, Version 006](https://www.gie.eu/transparency-platform/GIE_API_documentation_v006.pdf)
beschreibt Registrierung und persönlichen API-Key. Ein Anforderungspfad ist
`/api` mit Filtern wie `country`, `from`, `to` und `size`; historische
Beispiele zeigen `x-key` als Header. Im älteren offiziellen Benutzerhandbuch
steht zugleich, der Key werde in der API-URL benötigt. Das ist eine
versions-/Dokumentationsabweichung: Header, Query-Parameter und aktuelle
Registrierungsbedingungen müssen mit der aktuellen GIE-Dokumentation und
einem echten Schlüssel geklärt werden. Bis dahin keine Authentifizierungsart
fest verdrahten und keinen Key in Logs, URL-Fehlertexten oder Diagnose
ausgeben.

Das Handbuch nennt standardmäßig 30 Datensätze je Seite, empfiehlt ein
explizites `size`, begrenzt dieses auf 300 und beschreibt eine
Ratenbegrenzung oberhalb von 60 Requests/Minute mit temporärer Sperre.
Konkrete aktuelle Schlüssel- und IP-Quoten sind vor Freigabe erneut zu
bestätigen. Der geplante HA-Adapter braucht nur einen gebündelten Abruf für
Deutschland pro täglichem Update; kein Polling einzelner Speicheranlagen.

## Endpunkt, Datenfelder und Beispiel

Im Handbuch dokumentiertes Muster:

```text
GET https://agsi.gie.eu/api?country=DE&from=YYYY-MM-DD&to=YYYY-MM-DD&size=30
x-key: <persönlicher API-Key>
```

Antworten enthalten Metadaten wie `dataset`, `gas_day`, Pagination und `data`
mit Tagesdatensätzen. Dokumentierte Felder umfassen:

| Feld | Bedeutung / Umgang |
|---|---|
| `gasDayStart` | Beginn des Gastags; nicht ohne Verifikation als lokales Kalenderdatum behandeln. |
| `gasInStorage` | gespeicherte Gasmenge |
| `workingGasVolume` | Arbeitsgasvolumen / Kapazitätsreferenz |
| `full` | veröffentlichter Füllstand in Prozent, falls im Datensatz vorhanden |
| `injection`, `withdrawal` | Tages-Einspeisung und -Entnahme |
| `injectionCapacity`, `withdrawalCapacity` | entsprechende Tageskapazitäten |
| `status`, `trend`, `consumption`, `consumptionFull` | zusätzliche veröffentlichte Felder, Definition/Einheit je aktuellem Produktvertrag prüfen |

Der offizielle v006-Benutzerhandbuch-Auszug zeigt für einen historischen
Deutschland-Datensatz folgende Struktur und Zeichenkettenwerte. Es ist ein
**altes Dokumentationsbeispiel, keine Live-Antwort**; Schreibweise und Felder
müssen gegen den aktuellen Vertrag geprüft werden:

```json
{
  "last_page": 1,
  "total": 1,
  "dataset": "DE",
  "gas_day": "2022-04-04",
  "data": [
    {
      "name": "Germany",
      "code": "DE",
      "gasDayStart": "2022-03-31",
      "gasInStorage": "63,9469",
      "full": "26.27",
      "workingGasVolume": "243,4311",
      "injection": "563,62",
      "withdrawal": "591,99"
    }
  ]
}
```

Das historische Beispiel verwendet teils Dezimalkommas innerhalb von
Zeichenketten. Eine locale-unabhängige numerische Interpretation ist deshalb
nicht gesichert; keine Zeichenkette blind als Float oder Null konvertieren.
Beispielantworten im offiziellen Handbuch zeigen Messwerte als Zeichenketten.
`"-"` bedeutet nach dem dokumentierten Umgang fehlenden Wert, **nicht** Null.
Felder, Einheiten und Dezimaldarstellung sind nicht ohne Schema-/Inhaltsprüfung
zu parsen. Handbuchbeispiele enthalten Mengenwerte für Speicherfüllung und
Arbeitsgasvolumen sowie tägliche Flussraten; die verbindliche Einheit ist aus
aktuellen Antwortmetadaten und Datensatzdefinitionen zu übernehmen. Keine
Einheit allein aus dem Zahlenwert ableiten. Ungültiger Schlüssel oder
Fehlermeldung im Body muss bei HTTP 200 erkannt werden; HTTP-Status allein
beweist keine gültige Antwort.

Die API liefert Gastageswerte, nicht zwingend einen neuen Datensatz in jedem
24-Stundenfenster. `change_24h` darf nicht behauptet werden, bevor Gastag,
Vergleichszeit und Veröffentlichungsverzug definiert sind. Alternativ einen
offen benannten Unterschied zwischen zwei veröffentlichten Gastagen
ausgeben.

## Lizenz, Attribution und Status

GIE-API-Materialien verlangen Quellenangabe/Attribution an GIE; Umfang,
Wortlaut, Weitergabe in Home-Assistant-Entities, aktuelle Nutzungsbedingungen
und mögliche Zugriffsbeschränkungen müssen vor Release mit den aktuellen
GIE-Bedingungen bestätigt werden. Die hier zugängliche offizielle
API-Spezifikation ist älter (v006, 2022); Sekundärquellen nennen neuere
Änderungen. Daher **keine** pauschale Lizenzfreigabe aus der alten
Spezifikation ableiten.

**Teilweise implementierbar:** dokumentierter API-Pfad, Felder, persönlicher
Zugang und Rate-Limit reichen für einen Adapterentwurf. Freigabe blockieren
bis aktuelle Authentifizierung, Rechte/Attribution, valide Live-Antwort,
Schema, Einheiten, Gastag und Updateverzug bestätigt sind. Kein Scraper und
kein alternativer Anbieter.

Vorgesehene Entities nach Klärung: `gas_storage_fill_level`,
`gas_storage_volume`, `gas_storage_working_capacity`,
`gas_storage_injection`, `gas_storage_withdrawal`,
`gas_storage_change` und `gas_storage_updated`. Dashboard zeigt Messdatum
und letzten erfolgreichen Abruf separat. Config Flow/Optionen enthalten den
GIE-Key sicher, mit Link zur Registrierung und späterem Ändern/Entfernen;
Opt-in erforderlich.

## Quellen

- [Offizielles GIE AGSI+ API-Handbuch, v006](https://www.gie.eu/transparency-platform/GIE_API_documentation_v006.pdf)
- [GIE Transparency Platform: AGSI+](https://agsi.gie.eu/)
- Ergänzender neuerer API-Guide, nicht rechtsverbindliche Quelle:
  [AGSI+ API guide](https://speakerdeck.com/voltstack/gie-agsi-plus-api-guide-european-gas-storage-data)
