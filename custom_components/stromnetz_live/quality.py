"""Coarse quality scores for derived values."""

from datetime import timedelta


def confidence(age: timedelta, update_interval: timedelta, *, complete: bool) -> int:
    """Return a stepped quality indicator, not a probability."""
    if update_interval <= timedelta(0):
        raise ValueError("update interval must be positive")
    if age < timedelta(0):
        raise ValueError("data age must not be negative")
    if not complete:
        return 0
    for multiple, score in ((1, 100), (2, 75), (4, 50), (8, 25)):
        if age <= multiple * update_interval:
            return score
    return 0
