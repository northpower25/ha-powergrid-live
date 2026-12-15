"""Tests for the approved version 2 grid-stress model."""

import pytest

from custom_components.stromnetz_live.grid_stress import calculate_grid_stress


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
