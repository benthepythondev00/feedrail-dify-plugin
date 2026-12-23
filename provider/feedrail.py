from __future__ import annotations

from typing import Any

from dify_plugin import ToolProvider


class FeedRailProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        # All FeedRail sample endpoints are public and keyless.
        return None
