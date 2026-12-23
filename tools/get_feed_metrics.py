from __future__ import annotations

from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.feedrail_client import FeedRailApiError, display_error, get_metrics


class GetFeedMetricsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        try:
            data = get_metrics()
        except FeedRailApiError as exc:
            yield self.create_text_message(f"Error: {display_error(exc)}")
            return

        summary = (
            f"FeedRail live pipelines: {data.get('proptech_listings', 0)} PropTech listings across "
            f"{data.get('proptech_portals', 0)} portals; {data.get('freight_carriers', 0)} US FMCSA carriers "
            f"({data.get('freight_new_authorities', 0)} new authorities); "
            f"{data.get('dach_feeds_active', 0)} active DACH feeds; "
            f"{data.get('sla_uptime', '')} broken-parser SLA; updated {data.get('updated_at', '')}."
        )
        yield self.create_json_message(data)
        yield self.create_text_message(summary)
