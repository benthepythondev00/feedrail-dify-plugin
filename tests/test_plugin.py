"""Unit and optional live checks for the FeedRail Dify tool plugin."""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path
from unittest import mock

import yaml

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
if str(PLUGIN_ROOT) not in sys.path:
    sys.path.insert(0, str(PLUGIN_ROOT))

from tools import feedrail_client  # noqa: E402
from tools.export_feed_sample_csv import ExportFeedSampleCsvTool  # noqa: E402
from tools.get_dach_sample import GetDachSampleTool  # noqa: E402
from tools.get_feed_metrics import GetFeedMetricsTool  # noqa: E402
from tools.get_freight_sample import GetFreightSampleTool  # noqa: E402
from tools.get_proptech_sample import GetProptechSampleTool  # noqa: E402
from tools.list_feed_plans import ListFeedPlansTool  # noqa: E402


def _invoke(tool_cls, params):
    return list(tool_cls.from_credentials({}).invoke(params))


def _json_and_text(messages):
    json_message = next(m for m in messages if m.type.value == "json")
    text_message = next(m for m in messages if m.type.value == "text")
    return json_message.message.json_object, text_message.message.text


METRICS = {
    "proptech_listings": 113559,
    "proptech_portals": 15,
    "freight_carriers": 8547,
    "freight_new_authorities": 8547,
    "dach_feeds_active": 14,
    "sla_uptime": "99.5%",
    "async_proof_eta_hours": 24,
    "updated_at": "2026-12-23T14:06:05Z",
}

PROPTECH_ROWS = [
    {
        "source": "zoopla",
        "kind": "sale",
        "city": "Ilford",
        "country": "GB",
        "price": 500000.0,
        "currency": "GBP",
        "beds": 3.0,
        "url": "https://example.test/zoopla-1",
    },
    {
        "source": "zumper",
        "kind": "rent",
        "city": "Austin",
        "region": "TX",
        "country": "US",
        "price": 1650.0,
        "currency": "USD",
        "price_period": "month",
        "beds": 2.0,
        "url": "https://example.test/zumper-1",
    },
]

FREIGHT_ROWS = [
    {
        "dot_number": "9701953",
        "legal_name": "AARON HERNANDEZ",
        "phy_city": "FORNEY",
        "phy_state": "TX",
        "power_units": 1,
        "total_drivers": 1,
        "fleet_tier": "owner_operator",
        "add_date": "2026-12-20",
    },
    {
        "dot_number": "6780835",
        "legal_name": "RADIANT LIVE EVENTS LLC",
        "phy_city": "DECATUR",
        "phy_state": "GA",
        "power_units": 0,
        "total_drivers": 10,
        "fleet_tier": "owner_operator",
        "add_date": "2026-12-20",
    },
]

DACH_ROWS = [
    {
        "feed_type": "ecommerce_price_monitor",
        "portal": "idealo.de",
        "sku_or_ean": "4242005285082",
        "title": "Bosch PUE611BB5E",
        "best_price_eur": 265.0,
        "prev_price_eur": 359.0,
        "delta_pct": -26.2,
        "merchants_count": 7,
        "in_stock": True,
    },
    {
        "feed_type": "auto_dealer_inventory",
        "portal": "mobile.de",
        "sku_or_ean": "WB12345",
        "title": "BMW 320d",
        "best_price_eur": 18900.0,
        "prev_price_eur": 19500.0,
        "delta_pct": -3.1,
        "merchants_count": 1,
        "in_stock": True,
    },
]

PLANS = {
    "plans": [
        {
            "id": "proptech_feed_monthly",
            "vertical": "proptech",
            "name": "FeedRail PropTech Managed Feed (Monthly)",
            "display": "$990/mo",
            "interval": "month",
            "deliverable": "Daily feed via API, Webhook, S3 or CSV.",
        },
        {
            "id": "freight_feed_monthly",
            "vertical": "freight",
            "name": "FeedRail Freight Managed Feed (Monthly)",
            "display": "$750/mo",
            "interval": "month",
            "deliverable": "Daily new FMCSA authorities.",
        },
    ]
}


class PluginMetadataTests(unittest.TestCase):
    def test_manifest_and_provider_match_marketplace_rules(self):
        manifest = yaml.safe_load((PLUGIN_ROOT / "manifest.yaml").read_text(encoding="utf-8"))
        provider = yaml.safe_load((PLUGIN_ROOT / "provider" / "feedrail.yaml").read_text(encoding="utf-8"))
        self.assertEqual(manifest["author"], "listingrail")
        self.assertEqual(manifest["name"], "feedrail")
        self.assertEqual(manifest["version"], "0.1.1")
        self.assertEqual(manifest["version"], manifest["meta"]["version"])
        self.assertEqual(manifest["privacy"], "PRIVACY.md")
        self.assertTrue((PLUGIN_ROOT / manifest["privacy"]).is_file())
        self.assertEqual(manifest["repo"], "https://github.com/benthepythondev00/feedrail-dify-plugin")
        self.assertEqual(manifest["network"]["domains"], ["getfeedrail.com"])
        description = manifest["description"]["en_US"]
        self.assertIn("$750-$990/mo managed data feeds", description)
        self.assertIn("$39-$59 one-time MCP & Automation Starter Packs", description)
        self.assertIn("getfeedrail.com/store/packs", description)
        self.assertLessEqual(len(description), 260)
        self.assertTrue(set(manifest["tags"]).issubset({"business", "search", "database"}))
        self.assertNotIn("credentials_for_provider", provider)
        self.assertEqual(provider["identity"]["author"], manifest["author"])
        self.assertEqual(provider["identity"]["name"], manifest["name"])
        self.assertEqual(provider["extra"]["python"]["source"], "provider/feedrail.py")
        self.assertTrue((PLUGIN_ROOT / provider["extra"]["python"]["source"]).is_file())
        expected_tools = {
            "get_feed_metrics",
            "get_proptech_sample",
            "get_freight_sample",
            "get_dach_sample",
            "list_feed_plans",
            "export_feed_sample_csv",
        }
        tool_yamls = [Path(entry) for entry in provider["tools"]]
        self.assertEqual({path.stem for path in tool_yamls}, expected_tools)
        for tool_yaml in tool_yamls:
            doc = yaml.safe_load((PLUGIN_ROOT / tool_yaml).read_text(encoding="utf-8"))
            self.assertEqual(doc["identity"]["author"], "listingrail")
            self.assertEqual(doc["identity"]["name"], tool_yaml.stem)
            source = doc["extra"]["python"]["source"]
            self.assertEqual(source, tool_yaml.with_suffix(".py").as_posix())
            self.assertTrue((PLUGIN_ROOT / source).is_file(), source)

    def test_readme_has_required_sections_and_links(self):
        readme = (PLUGIN_ROOT / "README.md").read_text(encoding="utf-8")
        for needle in (
            "## Setup",
            "## Credentials",
            "## Connection requirements",
            "## Tools",
            "## Usage examples",
            "## Pricing",
            "## Limitations",
            "https://github.com/benthepythondev00/feedrail-dify-plugin",
            "https://getfeedrail.com",
            "https://getfeedrail.com/store/packs",
        ):
            self.assertIn(needle, readme, needle)

    def test_privacy_matches_plugin_behavior(self):
        privacy = (PLUGIN_ROOT / "PRIVACY.md").read_text(encoding="utf-8")
        for needle in (
            "getfeedrail.com",
            "does not collect, store, persist or log",
            "FMCSA",
            "ben@listingrail.com",
        ):
            self.assertIn(needle, privacy, needle)
        manifest = yaml.safe_load((PLUGIN_ROOT / "manifest.yaml").read_text(encoding="utf-8"))
        self.assertEqual(manifest["contact"], "ben@listingrail.com")
        icon = (PLUGIN_ROOT / "_assets" / manifest["icon"]).read_text(encoding="utf-8")
        self.assertIn("<svg", icon)
        self.assertNotIn("DIFY_MARKETPLACE_TEMPLATE_ICON_DO_NOT_USE", icon)


class ClientTests(unittest.TestCase):
    def test_build_url_omits_empty_values_and_encodes_filter(self):
        self.assertEqual(
            feedrail_client.build_url("/api/samples/proptech", {"filter": "Austin, TX", "limit": 3}),
            "https://getfeedrail.com/api/samples/proptech?filter=Austin%2C+TX&limit=3",
        )
        self.assertEqual(
            feedrail_client.build_url("/api/metrics", {"filter": "", "limit": None}),
            "https://getfeedrail.com/api/metrics",
        )

    def test_normalize_state_accepts_code_and_name(self):
        self.assertEqual(feedrail_client.normalize_state("tx"), "TX")
        self.assertEqual(feedrail_client.normalize_state("Texas"), "TX")
        self.assertEqual(feedrail_client.normalize_state("District of Columbia"), "DC")
        self.assertEqual(feedrail_client.normalize_state(""), "")
        with self.assertRaises(feedrail_client.FeedRailApiError):
            feedrail_client.normalize_state("Narnia")
        with self.assertRaises(feedrail_client.FeedRailApiError):
            feedrail_client.normalize_state("TEXASX")

    def test_get_sample_sends_normalized_freight_state_and_clamps_limit(self):
        with mock.patch.object(feedrail_client, "_request", return_value={"rows": []}) as request_mock:
            feedrail_client.get_sample("freight", "Texas", 500)
            request_mock.assert_called_once_with(
                "/api/samples/freight", {"limit": 50, "filter": "TX"}
            )
        with self.assertRaises(feedrail_client.FeedRailApiError):
            feedrail_client.get_sample("bogus", "", 5)

    def test_get_plans_rejects_unknown_vertical(self):
        with self.assertRaises(feedrail_client.FeedRailApiError):
            feedrail_client.get_plans("unknown")

    def test_filter_rows_drop_server_fallback(self):
        rows, fallback = feedrail_client.filter_proptech_rows(PROPTECH_ROWS, "zumper")
        self.assertTrue(fallback)
        self.assertEqual([row["source"] for row in rows], ["zumper"])
        rows, fallback = feedrail_client.filter_proptech_rows(PROPTECH_ROWS[:1], "zoopla")
        self.assertFalse(fallback)
        self.assertEqual(len(rows), 1)
        rows, fallback = feedrail_client.filter_proptech_rows(PROPTECH_ROWS, "zoopla")
        self.assertTrue(fallback)
        self.assertEqual(len(rows), 1)
        rows, fallback = feedrail_client.filter_freight_rows(FREIGHT_ROWS, "Texas")
        self.assertTrue(fallback)
        self.assertEqual([row["dot_number"] for row in rows], ["9701953"])
        rows, fallback = feedrail_client.filter_dach_rows(DACH_ROWS[:1], "idealo")
        self.assertFalse(fallback)
        self.assertEqual([row["portal"] for row in rows], ["idealo.de"])
        rows, fallback = feedrail_client.filter_dach_rows(DACH_ROWS, "idealo")
        self.assertTrue(fallback)
        self.assertEqual([row["portal"] for row in rows], ["idealo.de"])
        rows, fallback = feedrail_client.filter_dach_rows(DACH_ROWS, "unknown-portal")
        self.assertTrue(fallback)
        self.assertEqual(rows, [])

    def test_filter_csv_text_drops_unmatched_rows(self):
        raw = (
            "source,kind,city,country\n"
            "zoopla,sale,Ilford,GB\n"
            "zumper,rent,Austin,US\n"
        )
        csv_text, rows, fallback = feedrail_client.filter_csv_text("proptech", raw, "zumper")
        self.assertTrue(fallback)
        self.assertEqual([row["source"] for row in rows], ["zumper"])
        self.assertEqual(csv_text.splitlines()[0], "source,kind,city,country")
        self.assertEqual(len(csv_text.splitlines()), 2)


class ToolTests(unittest.TestCase):
    def test_metrics_tool_returns_json_and_summary(self):
        with mock.patch("tools.get_feed_metrics.get_metrics", return_value=METRICS):
            payload, text = _json_and_text(_invoke(GetFeedMetricsTool, {}))
        self.assertEqual(payload["proptech_listings"], 113559)
        self.assertIn("113559 PropTech listings across 15 portals", text)
        self.assertIn("8,547".replace(",", ""), text)

    def test_proptech_tool_flags_and_drops_fallback_rows(self):
        with mock.patch(
            "tools.get_proptech_sample.get_sample",
            return_value={"total_listings": 113559, "sources": [{"source": "zumper", "n": 10681}], "rows": PROPTECH_ROWS},
        ):
            payload, text = _json_and_text(
                _invoke(GetProptechSampleTool, {"filter": "zumper", "limit": 5})
            )
        self.assertTrue(payload["filter_fallback"])
        self.assertEqual([row["source"] for row in payload["rows"]], ["zumper"])
        self.assertIn("Server filter fallback detected", text)

    def test_proptech_tool_keeps_matching_rows(self):
        with mock.patch(
            "tools.get_proptech_sample.get_sample",
            return_value={"total_listings": 113559, "sources": [], "rows": PROPTECH_ROWS[:1]},
        ):
            payload, _ = _json_and_text(_invoke(GetProptechSampleTool, {"filter": "zoopla", "limit": 5}))
        self.assertFalse(payload["filter_fallback"])
        self.assertEqual(payload["row_count"], 1)

    def test_freight_tool_normalizes_state_and_flags_fallback(self):
        seen = {}

        def fake_sample(vertical, filter_value, limit):
            seen["args"] = (vertical, filter_value, limit)
            return {"total_carriers": 8547, "new_authorities": 8547, "rows": FREIGHT_ROWS}

        with mock.patch("tools.get_freight_sample.get_sample", side_effect=fake_sample):
            payload, text = _json_and_text(_invoke(GetFreightSampleTool, {"state": "Texas", "limit": 4}))
        self.assertEqual(seen["args"], ("freight", "Texas", 4))
        self.assertEqual(payload["state"], "TX")
        self.assertTrue(payload["filter_fallback"])
        self.assertEqual([row["dot_number"] for row in payload["rows"]], ["9701953"])
        self.assertIn("Server state fallback detected", text)

    def test_freight_tool_rejects_unknown_state(self):
        messages = _invoke(GetFreightSampleTool, {"state": "Narnia", "limit": 4})
        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0].type.value, "text")
        self.assertIn("Error:", messages[0].message.text)

    def test_dach_tool_returns_rows_and_fallback_flag(self):
        with mock.patch(
            "tools.get_dach_sample.get_sample",
            return_value={
                "feeds_active": 14,
                "coverage": "DE / AT / CH (Live Scraped)",
                "updated_at": "2026-12-23T05:35:02Z",
                "rows": DACH_ROWS[:1],
            },
        ):
            payload, text = _json_and_text(_invoke(GetDachSampleTool, {"filter": "idealo", "limit": 2}))
        self.assertFalse(payload["filter_fallback"])
        self.assertEqual([row["portal"] for row in payload["rows"]], ["idealo.de"])
        self.assertIn("idealo.de", text)
        with mock.patch(
            "tools.get_dach_sample.get_sample",
            return_value={
                "feeds_active": 14,
                "coverage": "DE / AT / CH (Live Scraped)",
                "updated_at": "2026-12-23T05:35:02Z",
                "rows": DACH_ROWS,
            },
        ):
            payload, _ = _json_and_text(_invoke(GetDachSampleTool, {"filter": "idealo", "limit": 2}))
        self.assertTrue(payload["filter_fallback"])
        self.assertEqual([row["portal"] for row in payload["rows"]], ["idealo.de"])

    def test_plans_tool_lists_all_and_selected_vertical(self):
        with mock.patch("tools.list_feed_plans.get_plans", return_value=PLANS) as plans_mock:
            payload, text = _json_and_text(_invoke(ListFeedPlansTool, {"vertical": "all"}))
        plans_mock.assert_called_once_with("")
        self.assertEqual(len(payload["plans"]), 2)
        self.assertIn("$990/mo", text)
        with mock.patch("tools.list_feed_plans.get_plans", return_value=PLANS) as plans_mock:
            _json_and_text(_invoke(ListFeedPlansTool, {"vertical": "proptech"}))
        plans_mock.assert_called_once_with("proptech")

    def test_export_csv_tool_filters_fallback_rows(self):
        raw = (
            "dot_number,legal_name,phy_state\n"
            "9701953,AARON HERNANDEZ,TX\n"
            "6780835,RADIANT LIVE EVENTS LLC,GA\n"
        )
        with mock.patch("tools.export_feed_sample_csv.get_sample_csv", return_value=raw):
            payload, text = _json_and_text(
                _invoke(ExportFeedSampleCsvTool, {"vertical": "freight", "filter": "TX", "limit": 2})
            )
        self.assertTrue(payload["filter_fallback"])
        self.assertEqual(payload["row_count"], 1)
        self.assertEqual(payload["columns"], ["dot_number", "legal_name", "phy_state"])
        self.assertIn("9701953", text)
        self.assertNotIn("6780835", text)

    def test_client_error_returns_text_only(self):
        with mock.patch(
            "tools.get_feed_metrics.get_metrics",
            side_effect=feedrail_client.FeedRailApiError("FeedRail HTTP 503: down"),
        ):
            messages = _invoke(GetFeedMetricsTool, {})
        self.assertEqual(len(messages), 1)
        self.assertIn("Error: FeedRail HTTP 503", messages[0].message.text)

    @unittest.skipUnless(os.environ.get("FEEDRAIL_LIVE") == "1", "set FEEDRAIL_LIVE=1 for live API checks")
    def test_live_tools_return_real_rows(self):
        metrics, _ = _json_and_text(_invoke(GetFeedMetricsTool, {}))
        self.assertGreater(metrics["proptech_listings"], 0)
        rows, _ = _json_and_text(_invoke(GetProptechSampleTool, {"filter": "zumper", "limit": 2}))
        self.assertGreater(rows["row_count"], 0)
        freight, _ = _json_and_text(_invoke(GetFreightSampleTool, {"state": "TX", "limit": 2}))
        self.assertGreater(freight["row_count"], 0)
        plans, _ = _json_and_text(_invoke(ListFeedPlansTool, {"vertical": "proptech"}))
        self.assertEqual(len(plans["plans"]), 6)


if __name__ == "__main__":
    unittest.main()
