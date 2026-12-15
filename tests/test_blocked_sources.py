"""Blocked sources cannot access the network or provide fabricated values."""

import pytest

from custom_components.stromnetz_live.blocked_sources import (
    BlockedSource,
    BlockedSourceAdapter,
    SourceNotActivatedError,
)


@pytest.mark.parametrize("source", ["agsi", "smard"])
async def test_blocked_adapters_never_fetch(source: BlockedSource) -> None:
    adapter = BlockedSourceAdapter(source)
    with pytest.raises(SourceNotActivatedError, match="inactive"):
        await adapter.async_fetch()
