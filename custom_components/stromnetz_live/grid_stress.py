"""Version 2 grid-stress calculation, independent of data-source selection."""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from math import isfinite


@dataclass(frozen=True, slots=True)
class GridStress:
    """Dimensionless component scores and their weighted index."""

    value: float
    load: float
    imports: float
    frequency: float
    residual: float


@dataclass(frozen=True, slots=True)
class GridStressEvaluation:
    """Evaluated index plus explicit availability diagnostics."""

    value: float | None
    confidence: int
    diagnostic_reason: str | None
    country_reference_missing: bool
    components: GridStress | None


def evaluate_grid_stress(
    *,
    country: str,
    load_mw: float | None,
    load_at: datetime | None,
    load_interval: timedelta | None,
    net_import_mw: float | None,
    flows_at: datetime | None,
    flow_interval: timedelta | None,
    frequency_hz: float | None,
    frequency_at: datetime | None,
    residual_load_mw: float | None,
    residual_at: datetime | None,
    now: datetime,
) -> GridStressEvaluation:
    """Enforce the country reference and source-age contract before scoring."""
    if country.upper() != "DE":
        return GridStressEvaluation(None, 0, "country_reference_missing", True, None)
    required = (
        load_mw,
        load_at,
        load_interval,
        net_import_mw,
        flows_at,
        flow_interval,
        frequency_hz,
        frequency_at,
        residual_load_mw,
        residual_at,
    )
    if any(value is None for value in required):
        return GridStressEvaluation(None, 0, "missing_required_input", False, None)
    assert load_at is not None
    assert flows_at is not None
    assert frequency_at is not None
    assert residual_at is not None
    assert load_interval is not None
    assert flow_interval is not None
    assert load_mw is not None
    assert net_import_mw is not None
    assert frequency_hz is not None
    assert residual_load_mw is not None
    if (
        not all(
            isfinite(value)
            for value in (load_mw, net_import_mw, frequency_hz, residual_load_mw)
        )
        or load_mw <= 0
        or net_import_mw < 0
        or residual_load_mw < 0
    ):
        return GridStressEvaluation(None, 0, "invalid_required_input", False, None)
    timestamps = (now, load_at, flows_at, frequency_at, residual_at)
    if any(value.utcoffset() is None for value in timestamps):
        raise ValueError("all timestamps must be timezone-aware")
    interval = max(load_interval, flow_interval)
    if interval <= timedelta(0):
        raise ValueError("data intervals must be positive")
    now_utc = now.astimezone(UTC)
    load_utc = load_at.astimezone(UTC)
    flows_utc = flows_at.astimezone(UTC)
    frequency_utc = frequency_at.astimezone(UTC)
    residual_utc = residual_at.astimezone(UTC)
    if (
        abs((load_utc - flows_utc).total_seconds()) > interval.total_seconds()
        or abs((load_utc - residual_utc).total_seconds())
        > load_interval.total_seconds()
        or not timedelta(0) <= now_utc - load_utc <= interval
        or not timedelta(0) <= now_utc - flows_utc <= interval
        or not timedelta(0) <= now_utc - frequency_utc <= timedelta(minutes=5)
    ):
        return GridStressEvaluation(None, 0, "incompatible_input_age", False, None)
    components = calculate_grid_stress(
        load_mw=load_mw,
        import_dependency=net_import_mw / load_mw * 100,
        frequency_deviation_hz=frequency_hz - 50,
        residual_load_mw=residual_load_mw,
    )
    return GridStressEvaluation(components.value, 100, None, False, components)


def _interpolate(value: float, points: tuple[tuple[float, float], ...]) -> float:
    if value <= points[0][0]:
        return points[0][1]
    for (x1, y1), (x2, y2) in zip(points, points[1:], strict=False):
        if value <= x2:
            return y1 + (value - x1) * (y2 - y1) / (x2 - x1)
    return points[-1][1]


def calculate_grid_stress(
    *,
    load_mw: float,
    import_dependency: float,
    frequency_deviation_hz: float,
    residual_load_mw: float,
) -> GridStress:
    """Calculate the approved 0–100 model from complete compatible inputs."""
    if (
        not all(
            isfinite(value)
            for value in (
                load_mw,
                import_dependency,
                frequency_deviation_hz,
                residual_load_mw,
            )
        )
        or load_mw <= 0
        or import_dependency < 0
    ):
        raise ValueError("invalid grid-stress input")
    load = min(load_mw / 75000 * 100, 100)
    imports = _interpolate(
        import_dependency, ((0, 0), (10, 25), (20, 50), (40, 75), (60, 100))
    )
    frequency = _interpolate(
        abs(frequency_deviation_hz) * 1000, ((0, 0), (50, 50), (200, 100))
    )
    residual = min(100, max(0, residual_load_mw / load_mw * 100))
    value = round(0.4 * load + 0.25 * imports + 0.2 * frequency + 0.15 * residual, 2)
    return GridStress(value, load, imports, frequency, residual)
