"""Tests for quality categories."""

from datetime import timedelta

import pytest

from custom_components.stromnetz_live.quality import confidence


@pytest.mark.parametrize(
    ("age", "expected"),
    [
        (4, 100),
        (5, 100),
        (7, 75),
        (10, 75),
        (15, 50),
        (20, 50),
        (35, 25),
        (40, 25),
        (45, 0),
    ],
)
def test_confidence_steps(age: int, expected: int) -> None:
    assert (
        confidence(timedelta(minutes=age), timedelta(minutes=5), complete=True)
        == expected
    )


def test_confidence_rejects_missing_or_invalid_inputs() -> None:
    interval = timedelta(minutes=5)
    assert confidence(timedelta(0), interval, complete=False) == 0
    with pytest.raises(ValueError):
        confidence(timedelta(seconds=-1), interval, complete=True)
    with pytest.raises(ValueError):
        confidence(timedelta(0), timedelta(0), complete=True)
