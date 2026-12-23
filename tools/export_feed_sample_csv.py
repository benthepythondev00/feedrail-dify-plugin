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
    filter_csv_text,
    get_sample_csv,
)


class ExportFeedSampleCsvTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        vertical = clean_text(tool_parameters.get("vertical")).lower()
        filter_value = clean_text(tool_parameters.get("filter"))
        limit = clean_int(tool_parameters.get("limit"), 10, 1, 50)
        try:
            raw_csv = get_sample_csv(vertical, filter_value, limit)
            csv_text, rows, fallback = filter_csv_text(vertical, raw_csv, filter_value)
        except FeedRailApiError as exc:
            yield self.create_text_message(f"Error: {display_error(exc)}")
            return

        payload = {
            "vertical": vertical,
            "filter": filter_value,
            "limit": limit,
            "format": "csv",
            "filter_fallback": fallback,
            "row_count": len(rows),
            "columns": list(rows[0].keys()) if rows else [],
            "csv": csv_text,
        }
        yield self.create_json_message(payload)
        yield self.create_text_message(csv_text if csv_text.strip() else "No rows returned for this filter.")
