"""Inactive integration points for blocked third-party sources."""

from typing import Literal

BlockedSource = Literal["agsi", "smard"]


class SourceNotActivatedError(RuntimeError):
    """The source cannot be used until its contract is verified."""


class BlockedSourceAdapter:
    """Represent an explicitly inactive adapter without making requests."""

    def __init__(self, source: BlockedSource) -> None:
        self.source = source

    async def async_fetch(self) -> None:
        """Fail explicitly rather than returning fabricated source data."""
        raise SourceNotActivatedError(
            f"{self.source}: adapter is inactive pending source verification"
        )
