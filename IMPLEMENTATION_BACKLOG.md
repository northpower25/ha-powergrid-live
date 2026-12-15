# Implementierungs-Backlog nach Quellenprüfung

**Stand:** 15. Dezember 2026. Reihenfolge folgt der Vorgabe A–F. Technische
Implementierung darf vor der Live-Prüfung erfolgen; AGSI+ und SMARD bleiben
deaktiviert. Forecasts, CBPF-Flüsse, Grid Stress v2 und optionales lokales
Bright-Sky-Wetter sind teilweise implementiert. Die Einträge unterscheiden
verbleibende technische Arbeit von Live-Verifikation; nichts hier gilt als
Live- oder Lizenznachweis.

Aufwandsangaben sind grobe Engineering-T-Shirt-Schätzungen für einen
verifizierten Vertrag, ohne Wartezeiten auf Datenrechte, API-Zugang,
fachliche Entscheidung oder HA/HACS-Rezertifizierung:
S = 1–2, M = 3–5, L = 6–10 Entwicklertage.

| Priorität | Feature | Blocker | Quelle | Entitäten (Vorschläge) | Dashboard | Tests | Aufwand |
|---|---|---|---|---|---|---|---|
| A | Forecasts und Best Green Window | Adapter und Entities sind fixturebasiert angeschlossen. Live-Reihen, Horizonte, Auflösung, Substitution, Rechte und Ratelimits bleiben unbestätigt; vier Requests pro Refresh können verzögern. | Energy Charts `/v2/public_power_forecast`, `/v2/ren_share_forecast` | Implementiert: `forecast_generation_wind`, `forecast_generation_solar`, `forecast_load`, `forecast_renewables_share`, `forecast_valid_at`, `best_green_window`. | Forecast- und Energy-Weather-Views; Herkunft und Diagnose werden angezeigt. | Parser/Einheiten, Horizon, DST, lückenlose 3h-Fenster, `substitute`, stale/future, fehlende Reihen, kein Istwert-Fallback. | M |
| B | Wetter und Warnungen | Lokales Bright-Sky-Opt-in/Adapter ist implementiert, aber nicht live validiert. DWD direkt, nationales/globales Energy Weather, dessen Warnungsabdeckung und Quelle fehlen. | Bright Sky für lokale Beobachtung; DWD direkt als geplante Quelle. | Implementiert lokal: Temperatur, Niederschlag, Wind, Richtung, Wolken, Condition, Warnungszahl und deklarierte höchste DWD-Stufe. Global: Energy Weather Entities bleiben unbekannt. | Wetter- und Global-Energy-Weather-Views vorhanden; keine fehlenden Werte als Entwarnung ausgeben. | Opt-in/Standortübertragung, stale/future, Feldlücken, Warnungszahl, Stufen 1–4, API-/Lizenz-/Limitprüfung und responsive UI. | L |
| C | Stromflüsse: Energy-Charts-Erweiterung | CBPF-Parser/Adapter und Quellenwahl angeschlossen. Live-Gebiete, Vorzeichen, GW/MW, gemeinsames Intervall, Rechte/Limits nicht bestätigt. | Energy Charts primär; vorhandener ENTSO-E-Adapter optional und ohne automatischen Quellenwechsel. | Physikalische Import-/Export-Sensoren, Nettoflüsse und Import Dependency. Keine Alias-Entities. | Eigene Flussansicht mit Status und Historie. | Vorzeichen/Konvertierung, `max(import-export,0)`, vollständige Border, Intervall-/Lastalignment, Rate-limit, Bestandsoptionen. | M |
| D | Grid Stress Index v2 | Rechenpfad in bestehende Entity-ID integriert. Live-Aktualität und verfügbare Grenzflüsse bestimmen Verfügbarkeit. Frühere Recorder-Werte sind nicht semantisch vergleichbar. | Energy Charts Last/Frequenz/Residuallast plus explizit gewählte physikalische Flüsse. | Bestehendes `grid_stress_index`; Komponenten, 75-GW-Referenz und Diagnose. | Anzeige mit Confidence und Hinweis „keine amtliche Netzbewertung“. | Formeln, Eingabefrische/Alignment, Pflichtwerte/unknown, falsche Eingaben und Bestands-Recorder-Historie. | M |
| E | Gasspeicher | Vollständig deaktiviert. API-Key-Verfahren, echte Antwort, Gastag, Einheiten, GIE-Rechte/Attribution, Änderungsverzug offen. | GIE AGSI+. Kein Fallback. | Nur Status/Vorbereitung; keine Produktivwerte oder Abrufe. | Gasansicht zeigt „noch nicht aktiv“. | API-Key-Redaction, Pagination, Bodyfehler, Einheiten, tägliche Änderung, stale, Rate-limit, Liveprüfung. | M |
| F | Energiemärkte | Nicht implementiert. EIA-Tagesverzug/Limit/Rechte und TTF Front-Month-Vertrag offen. | EIA-Spotreihen `RBRTE`/`RWTC`; für ICE Endex TTF lizenzierter Distributor. | Keine neuen Preis-Entities; bestehende Preis-IDs bleiben unverändert. | Marktansicht ohne Rohstoffpreise; keine Recommendations. | Secret-Redaction, Datenlücken/Revision, USD/bbl, TTF-Rollover, Währung/Einheiten und Rechte. | L (TTF); M (Brent/WTI) |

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
