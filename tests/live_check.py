"""Run the six FeedRail Dify tools against the live getfeedrail.com endpoints."""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
if str(PLUGIN_ROOT) not in sys.path:
    sys.path.insert(0, str(PLUGIN_ROOT))

from tools.export_feed_sample_csv import ExportFeedSampleCsvTool  # noqa: E402
from tools.get_dach_sample import GetDachSampleTool  # noqa: E402
from tools.get_feed_metrics import GetFeedMetricsTool  # noqa: E402
from tools.get_freight_sample import GetFreightSampleTool  # noqa: E402
from tools.get_proptech_sample import GetProptechSampleTool  # noqa: E402
from tools.list_feed_plans import ListFeedPlansTool  # noqa: E402


def run_tool(tool_cls, params):
    messages = list(tool_cls.from_credentials({}).invoke(params))
    result = {"arguments": params}
    for message in messages:
        if message.type.value == "json":
            result["json"] = message.message.json_object
        elif message.type.value == "text":
            result["text_excerpt"] = message.message.text[:1200]
    return result


def main():
    os.environ["FEEDRAIL_QA_PROBE"] = "1"
    evidence = {
        "captured_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "dify_plugin_version": metadata.version("dify_plugin"),
        "endpoint": "https://getfeedrail.com",
        "probe_header": "X-IE-Probe: 1",
        "tools": {
            "get_feed_metrics": run_tool(GetFeedMetricsTool, {}),
            "get_proptech_sample": run_tool(GetProptechSampleTool, {"filter": "zumper", "limit": 3}),
            "get_proptech_sample_fallback": run_tool(
                GetProptechSampleTool, {"filter": "notaportaltoken", "limit": 3}
            ),
            "get_freight_sample": run_tool(GetFreightSampleTool, {"state": "Texas", "limit": 2}),
            "get_freight_sample_invalid_state": run_tool(
                GetFreightSampleTool, {"state": "Narnia", "limit": 2}
            ),
            "get_dach_sample": run_tool(GetDachSampleTool, {"filter": "idealo", "limit": 2}),
            "list_feed_plans": run_tool(ListFeedPlansTool, {"vertical": "proptech"}),
            "export_feed_sample_csv": run_tool(
                ExportFeedSampleCsvTool, {"vertical": "freight", "filter": "TX", "limit": 2}
            ),
        },
    }
    out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else PLUGIN_ROOT / "docs" / "evidence" / "live-run.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main()
