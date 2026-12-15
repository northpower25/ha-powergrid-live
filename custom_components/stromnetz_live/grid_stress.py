"""Version 2 grid-stress calculation, independent of data-source selection."""

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True, slots=True)
class GridStress:
    """Dimensionless component scores and their weighted index."""

    value: float
    load: float
    imports: float
    frequency: float
    residual: float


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
