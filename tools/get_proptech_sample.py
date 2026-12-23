from __future__ import annotations

from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.feedrail_client import (
    FeedRailApiError,
    clean_int,
    clean_text,
    display_error,
    filter_proptech_rows,
    get_sample,
)


class GetProptechSampleTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        filter_value = clean_text(tool_parameters.get("filter"))
        limit = clean_int(tool_parameters.get("limit"), 10, 1, 50)
        try:
            data = get_sample("proptech", filter_value, limit)
            rows, fallback = filter_proptech_rows(data.get("rows") or [], filter_value)
        except FeedRailApiError as exc:
            yield self.create_text_message(f"Error: {display_error(exc)}")
            return

        sources = data.get("sources") or []
        payload = {
            "vertical": "proptech",
            "filter": filter_value,
            "limit": limit,
            "filter_fallback": fallback,
            "row_count": len(rows),
            "total_listings": data.get("total_listings", 0),
            "sources": sources,
            "rows": rows,
        }
        lines = [
            f"FeedRail PropTech sample: {len(rows)} row(s)"
            + (f" for filter '{filter_value}'." if filter_value else ".")
            + f" Live total: {data.get('total_listings', 0)} listings across {len(sources)} portals."
        ]
        if fallback:
            lines.append(
                "Server filter fallback detected: rows outside the requested filter were dropped. "
                "Portal keys are in the JSON sources list."
            )
        for row in rows[:10]:
            period = f" {row.get('price_period')}" if row.get("price_period") else ""
            lines.append(
                f"- {row.get('source', '')} {row.get('kind', '')}: {row.get('city', '')}, "
                f"{row.get('country', '')} | {row.get('price', '')} {row.get('currency', '')}{period} | "
                f"{row.get('beds', '')} beds | {row.get('url', '')}"
            )
        if len(rows) > 10:
            lines.append(f"{len(rows) - 10} more row(s) are in the JSON output.")
        yield self.create_json_message(payload)
        yield self.create_text_message("\n".join(lines))
