"""Analysis of already validated, physical border-flow observations."""

from collections.abc import Mapping, Set
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from math import isfinite

from .models import DataPoint


@dataclass(frozen=True, slots=True)
class PhysicalFlowSummary:
    """Same-interval physical flows and their load-based dependency."""

    timestamp: datetime
    import_mw: float
    export_mw: float
    net_import_mw: float
    import_dependency: float


def summarize_physical_flows(
    flows: Mapping[str, DataPoint],
    *,
    required_borders: Set[str],
    load: DataPoint,
    now: datetime,
    max_age: timedelta,
) -> PhysicalFlowSummary | None:
    """Summarize signed MW flows; positive is import and negative is export."""
    if not required_borders or max_age <= timedelta(0) or now.utcoffset() is None:
        raise ValueError("invalid borders, maximum age or current timestamp")
    if load.timestamp.utcoffset() is None or not isfinite(load.value):
        raise ValueError("invalid load")
    if any(
        point.timestamp.utcoffset() is None or not isfinite(point.value)
        for point in flows.values()
    ):
        raise ValueError("invalid flow observation")
    if set(flows) != set(required_borders) or load.value <= 0:
        return None
    timestamp = load.timestamp
    if not timedelta(0) <= now.astimezone(UTC) - timestamp.astimezone(UTC) <= max_age:
        return None
    if any(
        point.timestamp.astimezone(UTC) != timestamp.astimezone(UTC)
        for point in flows.values()
    ):
        return None
    imports = sum(max(point.value, 0) for point in flows.values())
    exports = sum(max(-point.value, 0) for point in flows.values())
    net_import = max(imports - exports, 0)
    return PhysicalFlowSummary(
        timestamp, imports, exports, net_import, net_import / load.value * 100
    )
