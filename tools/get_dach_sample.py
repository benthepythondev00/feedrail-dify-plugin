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
    filter_dach_rows,
    get_sample,
)


class GetDachSampleTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        filter_value = clean_text(tool_parameters.get("filter"))
        limit = clean_int(tool_parameters.get("limit"), 10, 1, 50)
        try:
            data = get_sample("dach", filter_value, limit)
            rows, fallback = filter_dach_rows(data.get("rows") or [], filter_value)
        except FeedRailApiError as exc:
            yield self.create_text_message(f"Error: {display_error(exc)}")
            return

        payload = {
            "vertical": "dach",
            "filter": filter_value,
            "limit": limit,
            "filter_fallback": fallback,
            "row_count": len(rows),
            "feeds_active": data.get("feeds_active", 0),
            "coverage": data.get("coverage", ""),
            "updated_at": data.get("updated_at", ""),
            "rows": rows,
        }
        lines = [
            f"FeedRail DACH sample: {len(rows)} row(s)"
            + (f" for filter '{filter_value}'." if filter_value else ".")
            + f" {data.get('feeds_active', 0)} active feeds in {data.get('coverage', 'DE / AT / CH')}; "
            f"updated {data.get('updated_at', '')}."
        ]
        if fallback:
            lines.append(
                "Server filter fallback detected: rows outside the requested portal or feed type were dropped."
            )
        for row in rows[:10]:
            lines.append(
                f"- {row.get('portal', '')} | {row.get('title', '')} | "
                f"EUR {row.get('best_price_eur', '')} (prev {row.get('prev_price_eur', '')}, "
                f"{row.get('delta_pct', '')}%) | {row.get('merchants_count', '')} merchants | "
                f"in stock: {row.get('in_stock', '')} | {row.get('sku_or_ean', '')}"
            )
        if len(rows) > 10:
            lines.append(f"{len(rows) - 10} more row(s) are in the JSON output.")
        yield self.create_json_message(payload)
        yield self.create_text_message("\n".join(lines))
