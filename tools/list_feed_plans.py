from __future__ import annotations

from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.feedrail_client import FeedRailApiError, clean_text, display_error, get_plans


class ListFeedPlansTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        vertical = clean_text(tool_parameters.get("vertical")).lower()
        if vertical == "all":
            vertical = ""
        try:
            data = get_plans(vertical)
        except FeedRailApiError as exc:
            yield self.create_text_message(f"Error: {display_error(exc)}")
            return

        plans = data.get("plans") or []
        lines = [f"FeedRail plans: {len(plans)} plan(s)."]
        for plan in plans:
            lines.append(
                f"- {plan.get('name', '')}: {plan.get('display', '')} "
                f"({plan.get('interval', '')}) - {plan.get('deliverable', '')}"
            )
        yield self.create_json_message(data)
        yield self.create_text_message("\n".join(lines))
