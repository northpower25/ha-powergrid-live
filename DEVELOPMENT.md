# Entwicklung

## Status und Struktur

Es existiert noch kein Python-Code und keine ausführbare Integration. `custom_components/stromnetz_live/` reserviert ausschließlich den Domain-Pfad; die übrigen Verzeichnisse enthalten ihre jeweilige Zweckbeschreibung. Die zukünftige Struktur folgt den dann aktuellen [Home-Assistant-Entwicklerrichtlinien](https://developers.home-assistant.io/docs/creating_integration_manifest/) und [HACS-Anforderungen](https://hacs.xyz/docs/publish/integration/).

| Pfad | Zweck |
|---|---|
| `custom_components/stromnetz_live/` | Künftige Integrationsdateien und Home-Assistant-Metadaten. |
| `docs/` | Ergänzende, dauerhaft gültige technische Dokumentation. |
| `examples/` | Spätere, als Beispiele gekennzeichnete Konfigurationen ohne Zugangsdaten. |
| `tests/` | Spätere automatisierte Tests mit kontrollierten Testdaten. |
| `scripts/` | Spätere Entwicklungswerkzeuge; keine Voraussetzung für den Betrieb. |
| `.github/` | Issue-Vorlagen und automatisierte Prüfungen. |

## Coding Standards

Python-Version und unterstützte Home-Assistant-Version werden bei Beginn der Implementierung anhand der zu diesem Zeitpunkt gültigen Core-Anforderungen festgelegt. Lesbarer, typisierter, asynchroner Code folgt Home-Assistant-Konventionen; blockierende I/O im Event Loop ist zu vermeiden. Ruff, MyPy und Pytest sind als Entwicklungswerkzeuge vorgesehen und in `pyproject.toml` beziehungsweise `requirements-dev.txt` vorbereitet. Typausnahmen sind zu begründen. Benennungen, Übersetzungen, Einheiten, Verfügbarkeit und Registrierungen orientieren sich an Home Assistant.

Keine Zugangsdaten, personenbezogenen Daten oder nicht freigegebenen Datensätze einchecken. HTTP-Fehler, fehlende Daten, Limits und veraltete Werte ausdrücklich behandeln. API-Nutzungsbedingungen und Lizenzhinweise pro Datenreihe einhalten. Änderungen an Verhalten, Quellen, Modell oder Releaseprozess aktualisieren die betroffene Dokumentation.

## Branches und Commits

`main` ist die stabile Integrationslinie. Änderungen entstehen vorzugsweise auf kurzlebigen Themenbranches wie `feature/…`, `fix/…` oder `docs/…` und werden nach Review und erfolgreichen Prüfungen per Pull Request integriert. Commits sind klein, thematisch zusammenhängend und im Imperativ formuliert, beispielsweise `docs: describe source licensing`. Keine Zugangsdaten oder generierten Massendaten in der Historie ablegen. Ein erzwungener Push auf gemeinsam genutzte Branches ist zu vermeiden.

## Teststrategie

Spätere Tests decken unter anderem Einrichtung, Optionen, Quellenausfälle, Rate-Limits, Datenalter, Zeitumstellungen, negative Preise, Vorzeichen, Korrekturen, Einheiten und Empfehlungen ab. Netzwerkzugriffe werden durch kontrollierte Antworten ersetzt; Rechte und Datenschutz gelten auch für Fixtures. Sensorzustände und UI-nahe Verträge werden gegen unterstützte Home-Assistant-Versionen geprüft. End-to-End- und HACS-Prüfungen folgen erst, wenn die zugehörigen Artefakte existieren.

Nach Einrichtung einer passenden Python-Umgebung: `python -m pip install -r requirements-dev.txt`, anschließend `ruff check .`; mit vorhandenem Python-Code zusätzlich `mypy custom_components tests scripts` und bei vorhandenen Tests `pytest`. Der Workflow führt vorbereitete Prüfungen aus und überspringt Typ- und Testläufe ausdrücklich, solange die jeweiligen Dateien fehlen. Ein grüner Lauf belegt deshalb aktuell weder Funktionsfähigkeit noch HACS-Kompatibilität.

## Releases

Versionen folgen [Semantic Versioning 2.0.0](https://semver.org/lang/de/). Vor Version 1.0 können sich Konzepte und Schnittstellen ändern. Für ein Release: Änderungen und Migrationen dokumentieren, Lizenz- und Quellenbedingungen prüfen, Tests und Kompatibilitätsprüfungen erfolgreich ausführen, HACS-Anforderungen einschließlich Manifest und Metadaten erfüllen, dann passenden `vMAJOR.MINOR.PATCH`-Tag und ein GitHub-Release veröffentlichen. Release-Notizen benennen Änderungen, unterstützte Versionen, Einschränkungen und notwendige Migrationen. Erst danach wird eine Installation dokumentiert.
