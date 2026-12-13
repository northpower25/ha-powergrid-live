# Stromnetz Live

Die Integration kann in Home Assistant eingerichtet werden. Dieses Basisgerüst speichert einen einzelnen Config Entry und initialisiert den Update Coordinator lokal.

Es werden **keine externen Datenquellen abgefragt**. Es gibt keine Sensorplattformen oder Sensorwerte; der Coordinator führt weder periodische Aktualisierungen noch Netzwerkzugriffe aus. Frequenz-, Mix-, Last- und Preiswerte werden erst nach Prüfung und Freigabe der v0.1-Datenquellen ergänzt.

Die geplanten Funktionen stehen in [MVP.md](../../MVP.md), die technische Architektur in [ARCHITECTURE.md](../../ARCHITECTURE.md) und den nächsten Schritt der Energy-Charts-Anbindung beschreibt der [Implementierungsplan](../../docs/IMPLEMENTATION_PLAN.md).
