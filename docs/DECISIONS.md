# Projektentscheidungen

## 2026-12-14: Energy-Charts-Last im MVP

Für `sensor.stromnetz_live_load` wird die aktuell in `/v2/public_power?country=de` verfügbare Reihe `load` akzeptiert. Sie ist von der Lastprognose getrennt und erfüllt den gewünschten praktischen Anwendungsfall. Die Entscheidung erlaubt eine spätere Umstellung auf eine andere explizit gewählte Quelle; ein automatischer Quellenwechsel ist nicht implementiert.

Die fachlichen Einschränkungen aus [LOAD_VERIFICATION.md](LOAD_VERIFICATION.md) bleiben bestehen: Die genaue Bilanzabgrenzung und ein maximaler Datenverzug sind im bereitgestellten API-Vertrag nicht ausreichend dokumentiert. Die Entscheidung ist eine bewusste Akzeptanz dieser Unsicherheit, keine neue Anbieterbestätigung. Der Wert ist eine bundesweite, gegebenenfalls verzögert veröffentlichte Last in MW und weder ein Haushaltswert noch eine lokale Netzlast. `residual_load` und Forecast sind kein Ersatz.

Der Adapter verwendet den bestehenden Erzeugungsabruf und erzeugt keinen zusätzlichen Netzwerkaufruf. Herkunft, Zeitstempel, Datenalter und separater Laststatus bleiben nachvollziehbar. Fehlende, ungültige oder veraltete Last wird nicht durch Null oder eine Prognose ersetzt.
