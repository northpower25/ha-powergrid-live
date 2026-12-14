# Stromnetz Live

Die Integration kann in Home Assistant mit einem einzelnen Config Entry eingerichtet werden.

Der Coordinator ruft Energy-Charts-v2 für Frequenz, öffentliche Erzeugung und Last sowie DE-LU-Day-Ahead-Preise ab. Die Sensorplattform stellt die MVP-Werte und Quellenstatus bereit. Ein eigenes Sidebar-Panel wird bei erfolgreicher Einrichtung registriert; Details und Grenzen stehen in [DASHBOARD_IMPLEMENTATION.md](../../docs/DASHBOARD_IMPLEMENTATION.md). Die Lastreihe wird aufgrund der [Projektentscheidung](../../docs/DECISIONS.md) verwendet, ohne Forecast als Ist-Last auszugeben.

Stromampel und Experimental Grid Stress Index sind konfigurierbare Eigenmodelle,
keine Netzsicherheitsbewertung. Formeln und Einschränkungen stehen in
[EXPERIMENTAL_INDICATORS.md](../../docs/EXPERIMENTAL_INDICATORS.md).

Die geplanten Funktionen stehen in [MVP.md](../../MVP.md), technische Einzelheiten zu Endpunkten und Modellen in [ENERGY_CHARTS.md](../../docs/ENERGY_CHARTS.md).
