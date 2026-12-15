# Implementierungs-Backlog nach Quellenprüfung

**Stand:** 15. Dezember 2026. Reihenfolge folgt der Vorgabe A–F. Die
technische Umsetzung darf inzwischen vor der Live-Prüfung erfolgen; AGSI+
und SMARD bleiben deaktiviert. Rechenfunktionen und inaktive
Vorbereitungs-Entities sind teilweise umgesetzt, die übrigen
Implementierungs- und Einbindungsarbeiten dieser Tabelle bleiben offen.
Ergebnisse dürfen nicht als live verifiziert gekennzeichnet werden.

Aufwandsangaben sind grobe Engineering-T-Shirt-Schätzungen für einen
verifizierten Vertrag, ohne Wartezeiten auf Datenrechte, API-Zugang,
fachliche Entscheidung oder HA/HACS-Rezertifizierung:
S = 1–2, M = 3–5, L = 6–10 Entwicklertage.

| Priorität | Feature | Blocker | Quelle | Entitäten (Vorschläge) | Dashboard | Tests | Aufwand |
|---|---|---|---|---|---|---|---|
| A | Forecasts und Best Green Window | Live-Antworten, genaue Horizons/Auflösung, `substitute`-Semantik und Lizenz bestätigen. Forecast muss Energie Charts Forecast sein; lückenhafte oder ersetzte Daten nie verwenden. | Energy Charts `/v2/public_power_forecast`, `/v2/ren_share_forecast` | `forecast_wind_onshore`, `forecast_wind_offshore`, `forecast_solar`, `forecast_renewables_share_load`, `best_green_window`; endgültige IDs nach Datenvertrag. | Neue Forecast-Ansicht; getrennte Prognosekurven, Forecast-Ausgabezeit und 3h-Fenster von Preisansicht trennen. | Parservertrag/Einheiten, Horizon, DST, lückenlose 3h-Windows, Gleichstand, `substitute`, stale/future Zeit, fehlende Reihen, kein Istwert-Fallback; Dashboard unknown/missing-ID. | M |
| B | Wetter und Warnungen | Definition „globales Land“/Referenzort, geografische Abdeckung, direkte Formate, Bright Sky Limits/Privatsphäre und CAP-Gebietsmapping. Direkter Live-Datenzugang nicht belegt. | DWD direkt (MOSMIX, Stationsdaten, CAP) oder Bright Sky; Nutzer wählt explizit. | Getrennte globale/lokale Wetterwerte, Forecast und Warnungsstufe; IDs und Einheiten erst nach Auswahl der Wetterparameter festlegen. | Wetteransicht mit Ort/Gebiet, Quelle, Mess-/Forecastzeit, Alter und Warnungsstatus; Fehler nicht als Entwarnung zeigen. | Standort/Opt-in/Änderungen, Station nicht verfügbar, Multi-warning, 1–4, Vorwarnung, Warnungsablauf, Zeitzone/DST, externe Koordinatenübertragung, Limits/Backoff. | L |
| C | Stromflüsse: Energy-Charts-Erweiterung | `/v2/cbpf` Live-Gebiete, Vorzeichen, GW/MW, gemeinsames Intervall, Rechte/Limits bestätigen. Explizite Quellenwahl und Bestandsmigration erforderlich. | Energy Charts primär; vorhandener ENTSO-E-Adapter optional. | Bestehende physikalische Fluss-IDs erhalten; Quellenstatus und import dependency nur nach vollständig synchronem Snapshot. Keine Alias-Entities. | Quellen-/Aktualitätsanzeige in Flussansicht, Gebiete/Import-Export eindeutig; fehlende Borders sichtbar. | Richtungssignum, Konvertierung, Nettoimport `max(import-export,0)`, Last-/Zeitalignment, fehlende Border, Rate-limit, Restart, Opt-in/Migrationsbestand. | M |
| D | Grid Stress Index gemäß beschlossenem Modell | Messzeit-/Intervallalignment zwischen Flüssen, Last, Frequenz und Residuallast; fehlende Inputverfügbarkeit; Options-/Recorder-Migration. | Vorhandene Energy Charts Reihen plus ausdrücklich gewählte Flussquelle. | Bestehendes `grid_stress_index` bleibt; zusätzlich Modell-/Komponentenattribute, keine Aliase. | Index, Komponenten, Confidence und klarer Hinweis „Analyseindikator, keine amtliche Netzbewertung“; Modelländerung nicht als Historienkontinuität darstellen. | Formeln, Clamps, Grenzwerte, umgekehrte Stress-Scores, Pflichtwerte/unknown, Zeitversatz, Modellversion, Optionen, Migrations-/Statistikgrenzen. | M |
| E | Gasspeicher | Aktuelles API-Key-Verfahren, echte Antwort, Gastag, Einheiten, GIE-Rechte/Attribution, Änderungsverzug. | GIE AGSI+. Kein Fallback. | `gas_storage_fill_level`, `gas_storage_volume`, `gas_storage_working_capacity`, `gas_storage_injection`, `gas_storage_withdrawal`, tägliche `gas_storage_change`, `gas_storage_updated`. | Gasansicht mit Füllstand, absoluter Menge, Gastag, Abrufzeit und Status. | Header/URL Key und Redaction, Pagination, Bodyfehler trotz HTTP 200, string-/`-`-Parsing, Einheiten, tägliche Änderung, stale, Rate-limit, API unavailable. | M |
| F | Energiemärkte | EIA Tagesverzug/Limit/Secret prüfen; für TTF Front Month fehlen explizit bestätigter Lizenzvertrag und stabiler API-Datenanbieter. | EIA Spotreihen `RBRTE`/`RWTC`; für ICE Endex TTF lizenzierter Distributor. | `brent_spot_price`, `wti_spot_price`, `ttf_front_month_price` nur nach Quellenauswahl und Vertrag. Bestehende Strompreis-IDs unverändert. | Getrennte Energie-Marktpreisansicht, klare Spot-/Futures-Einheiten, Währung, Kontrakt und Datum; keine Recommendations. | API secret redaction, tägliche Datenlücken/Revision, USD/bbl, falsche Serie/Ort, TTF Rollover/Contract month, Einheiten/FX nicht still umrechnen, TTF Lizenzprüfung. | L (TTF); M (Brent/WTI) |

## PR-Gates und Reihenfolge

Jede freigegebene Phase bekommt einen eigenen Implementierungs-PR mit
Adapter, Sensoren, fokussierten Tests, Dashboard, Dokumentation,
Migrationsbetrachtung und Changelog. Keine gemeinsame PR, die Quellen oder
Semantiken vermischt. Technische Arbeiten können vor den folgenden Nachweisen
als unvollständig und ohne Aktivierung bereitgestellt werden; vor einer
Live-Aktivierung:

1. Quellbericht mit direkter Originaldokumentation, realer anonymisierter
   Beispielantwort, aktuellem Lizenz-/Attributionsnachweis, Limit,
   Updateintervall, Einheit, Auflösung und Fehlerbeispielen ergänzen.
2. Offene fachliche Entscheidungen aus
   [FEATURE_GAP_DECISIONS.md](FEATURE_GAP_DECISIONS.md) abschließen.
3. Bestehende Preis-Entities, Optionen und Nutzerkonfiguration unverändert
   lassen, sofern eine explizite, dokumentierte Migration nicht genehmigt ist.
4. API-Key-Erfassung/Änderung nur bei tatsächlichem Bedarf einbauen;
   Schlüssel in HA-Optionen schützen und Diagnose/Logs redigieren.
5. Validieren, dass keine Daten erfunden, gecrawlt, interpoliert oder
   automatisch aus einer anderen Quelle übernommen werden.

## Abhängigkeiten

- A Forecasts können separat von den restlichen Quellen umgesetzt werden,
  sobald das Forecast-Antwortformat und Substitution bestätigt sind.
- B Wetter benötigt zuerst die Definition des nationalen/örtlichen
  Datenmodells; ein DWD/Bright-Sky-Adapter allein löst diese Semantik nicht.
- C Flüsse sind Voraussetzung für spätere Importabhängigkeits- und
  Nachhaltigkeitswerte; Stressindex D braucht eine Quellen- und
  Zeitalignment-Entscheidung.
- E Gasspeicher und F Märkte sind von Forecast/Wetter unabhängig; sie haben
  eigene API-Key-/Lizenz-Gates. TTF kann getrennt vom EIA-Spot-Anteil
  blockiert bleiben.
