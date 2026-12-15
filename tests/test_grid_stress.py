"""Tests for the approved version 2 grid-stress model."""

from datetime import UTC, datetime, timedelta

import pytest

from custom_components.stromnetz_live.grid_stress import (
    calculate_grid_stress,
    evaluate_grid_stress,
)


def test_grid_stress_weights_and_clamping() -> None:
    result = calculate_grid_stress(
        load_mw=75000,
        import_dependency=60,
        frequency_deviation_hz=-0.2,
        residual_load_mw=75000,
    )
    assert result.value == 100
    result = calculate_grid_stress(
        load_mw=37500,
        import_dependency=10,
        frequency_deviation_hz=0.05,
        residual_load_mw=-100,
    )
    assert result.value == pytest.approx(36.25)
    assert result.residual == 0


def test_grid_stress_interpolation_and_invalid_input() -> None:
    result = calculate_grid_stress(
        load_mw=75000,
        import_dependency=30,
        frequency_deviation_hz=0.125,
        residual_load_mw=37500,
    )
    assert result.imports == 62.5
    assert result.frequency == 75
    assert result.value == pytest.approx(78.13, abs=0.01)
    with pytest.raises(ValueError):
        calculate_grid_stress(
            load_mw=0,
            import_dependency=0,
            frequency_deviation_hz=0,
            residual_load_mw=0,
        )


def test_grid_stress_requires_aligned_fresh_inputs() -> None:
    now = datetime(2026, 12, 15, 12, tzinfo=UTC)
    interval = timedelta(minutes=15)
    result = evaluate_grid_stress(
        country="DE",
        load_mw=50000,
        load_at=now - interval,
        load_interval=interval,
        net_import_mw=5000,
        flows_at=now,
        flow_interval=interval,
        frequency_hz=50.05,
        frequency_at=now - timedelta(minutes=5),
        residual_load_mw=25000,
        residual_at=now - interval,
        now=now,
    )
    assert result.value is not None
    assert result.confidence == 100
    assert result.diagnostic_reason is None

    stale = evaluate_grid_stress(
        country="DE",
        load_mw=50000,
        load_at=now - interval,
        load_interval=interval,
        net_import_mw=5000,
        flows_at=now,
        flow_interval=interval,
        frequency_hz=50.05,
        frequency_at=now - timedelta(minutes=5, seconds=1),
        residual_load_mw=25000,
        residual_at=now - interval,
        now=now,
    )
    assert stale.value is None
    assert stale.confidence == 0
    assert stale.diagnostic_reason == "incompatible_input_age"


def test_grid_stress_requires_country_reference() -> None:
    result = evaluate_grid_stress(
        country="AT",
        load_mw=None,
        load_at=None,
        load_interval=None,
        net_import_mw=None,
        flows_at=None,
        flow_interval=None,
        frequency_hz=None,
        frequency_at=None,
        residual_load_mw=None,
        residual_at=None,
        now=datetime(2026, 12, 15, 12, tzinfo=UTC),
    )
    assert result.value is None
    assert result.confidence == 0
    assert result.country_reference_missing
    assert result.diagnostic_reason == "country_reference_missing"


def test_invalid_required_input_returns_unknown() -> None:
    now = datetime(2026, 12, 15, 12, tzinfo=UTC)
    result = evaluate_grid_stress(
        country="DE",
        load_mw=0,
        load_at=now,
        load_interval=timedelta(minutes=15),
        net_import_mw=0,
        flows_at=now,
        flow_interval=timedelta(minutes=15),
        frequency_hz=50,
        frequency_at=now,
        residual_load_mw=0,
        residual_at=now,
        now=now,
    )
    assert result.value is None
    assert result.confidence == 0
    assert result.diagnostic_reason == "invalid_required_input"
