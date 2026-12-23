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
    filter_freight_rows,
    get_sample,
    normalize_state,
)


class GetFreightSampleTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        state = clean_text(tool_parameters.get("state"))
        limit = clean_int(tool_parameters.get("limit"), 10, 1, 50)
        try:
            code = normalize_state(state)
            data = get_sample("freight", state, limit)
            rows, fallback = filter_freight_rows(data.get("rows") or [], state)
        except FeedRailApiError as exc:
            yield self.create_text_message(f"Error: {display_error(exc)}")
            return

        payload = {
            "vertical": "freight",
            "state": code,
            "state_input": state,
            "limit": limit,
            "filter_fallback": fallback,
            "row_count": len(rows),
            "total_carriers": data.get("total_carriers", 0),
            "new_authorities": data.get("new_authorities", 0),
            "rows": rows,
        }
        lines = [
            f"FeedRail Freight sample: {len(rows)} row(s) for state {code or 'nationwide'}. "
            f"Live total: {data.get('total_carriers', 0)} carriers "
            f"({data.get('new_authorities', 0)} new authorities)."
        ]
        if fallback:
            lines.append(
                "Server state fallback detected: rows outside the requested state were dropped. "
                "The live sample has no carriers for that state right now."
            )
        for row in rows[:10]:
            lines.append(
                f"- USDOT {row.get('dot_number', '')} | {row.get('legal_name', '')} | "
                f"{row.get('phy_city', '')}, {row.get('phy_state', '')} | "
                f"power units {row.get('power_units', '')}, drivers {row.get('total_drivers', '')}, "
                f"{row.get('fleet_tier', '')} | added {row.get('add_date', '')}"
            )
        if len(rows) > 10:
            lines.append(f"{len(rows) - 10} more row(s) are in the JSON output.")
        yield self.create_json_message(payload)
        yield self.create_text_message("\n".join(lines))
