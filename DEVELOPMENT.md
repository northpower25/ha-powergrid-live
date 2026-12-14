# Entwicklung

## Status und Struktur

Die Integration in `custom_components/stromnetz_live/` unterstützt Einrichtung, Energy-Charts-DataUpdateCoordinator, Adapterdaten, erste Sensoren und redigierte Diagnose. Details zu Endpunkten und Datenqualität stehen in [ENERGY_CHARTS.md](docs/ENERGY_CHARTS.md). Die Implementierung folgt den [Home-Assistant-Entwicklerrichtlinien](https://developers.home-assistant.io/docs/creating_integration_manifest/) und den [HACS-Anforderungen](https://hacs.xyz/docs/publish/integration/).

| Pfad | Zweck |
|---|---|
| `custom_components/stromnetz_live/` | Integrationsmanifest, Config Flow, Energy-Charts-Client und -Modelle, Coordinator, Diagnose und Übersetzungen. |
| `docs/` | Ergänzende, dauerhaft gültige technische Dokumentation. |
| `examples/` | Spätere, als Beispiele gekennzeichnete Konfigurationen ohne Zugangsdaten. |
| `tests/` | Automatisierte Setup-/Diagnosetests und künftig isolierte Tests mit kontrollierten Daten. |
| `scripts/` | Spätere Entwicklungswerkzeuge; keine Voraussetzung für den Betrieb. |
| `.github/` | Issue-Vorlagen und automatisierte Prüfungen. |

## Coding Standards

Python-Version und unterstützte Home-Assistant-Version sind anhand der Core-Anforderungen und HACS-Prüfungen vor einem Release festzulegen. Lesbarer, typisierter, asynchroner Code folgt Home-Assistant-Konventionen; blockierende I/O im Event Loop ist zu vermeiden. Ruff, MyPy und Pytest sind in `pyproject.toml` und `requirements-dev.txt` eingerichtet. Typausnahmen sind zu begründen. Benennungen, Übersetzungen, Einheiten, Verfügbarkeit und Registrierungen orientieren sich an Home Assistant.

Keine Zugangsdaten, personenbezogenen Daten oder nicht freigegebenen Datensätze einchecken. HTTP-Fehler, fehlende Daten, Limits und veraltete Werte ausdrücklich behandeln. API-Nutzungsbedingungen und Lizenzhinweise pro Datenreihe einhalten. Änderungen an Verhalten, Quellen, Modell oder Releaseprozess aktualisieren die betroffene Dokumentation.

## Branches und Commits

`main` ist die stabile Integrationslinie. Änderungen entstehen vorzugsweise auf kurzlebigen Themenbranches wie `feature/…`, `fix/…` oder `docs/…` und werden nach Review und erfolgreichen Prüfungen per Pull Request integriert. Commits sind klein, thematisch zusammenhängend und im Imperativ formuliert, beispielsweise `docs: describe source licensing`. Keine Zugangsdaten oder generierten Massendaten in der Historie ablegen. Ein erzwungener Push auf gemeinsam genutzte Branches ist zu vermeiden.

## Teststrategie

Die aktuellen Tests decken Einrichtung, Coordinator-Daten, Diagnose, API-Erfolg, Timeouts, HTTP-Fehler, Retry-After, ungültige Antworten, leere Werte, Zeitstempel, endliche Messwerte und Preis-Lizenz ab. Der Adapterclient wird ausschließlich mit kontrollierten Fixtures und Fake-HTTP-Antworten getestet; Tests fragen keine Live-Quelle ab. Rechte und Datenschutz gelten auch für Fixtures. Spätere Tests ergänzen Ausfälle und Datenqualitätsfälle weiterer Reihen. End-to-End- und HACS-Prüfungen folgen, sobald die Release-Artefakte existieren.

Nach Einrichtung einer passenden Python-Umgebung: `python -m pip install -r requirements-dev.txt`, anschließend `ruff check .`; Typprüfung mit `mypy custom_components tests` (zusätzlich `scripts`, sobald dort Python-Code liegt) und Tests mit `pytest`. Der Workflow überspringt Typ- und Testläufe ausdrücklich, solange die jeweiligen Dateien fehlen. Ein erfolgreicher Basislauf belegt weder Datenquellenfunktion noch HACS-Kompatibilität.

## Releases

Versionen folgen [Semantic Versioning 2.0.0](https://semver.org/lang/de/). Vor Version 1.0 können sich Konzepte und Schnittstellen ändern. Für ein Release: Änderungen und Migrationen dokumentieren, Lizenz- und Quellenbedingungen prüfen, Tests und Kompatibilitätsprüfungen erfolgreich ausführen, HACS-Anforderungen einschließlich Manifest und Metadaten erfüllen, dann passenden `vMAJOR.MINOR.PATCH`-Tag und ein GitHub-Release veröffentlichen. Release-Notizen benennen Änderungen, unterstützte Versionen, Einschränkungen und notwendige Migrationen. Erst danach wird eine Installation dokumentiert.
