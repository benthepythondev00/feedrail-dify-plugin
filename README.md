# FeedRail B2B Data Feeds for Dify

FeedRail B2B Data Feeds gives Dify agents, Chatflows and Workflows live sample rows from three FeedRail pipelines at `https://getfeedrail.com`: PropTech rental and sale listings, newly authorized US FMCSA motor carriers, and German, Austrian and Swiss price feeds. The plugin exposes six read-only tools. Every sample endpoint is public and keyless, so a workflow can return real rows, pipeline counts and current plan prices without an account or API key.

The plugin is for data buyers and workflow builders who want to preview the exact FeedRail fields inside Dify before buying a managed feed, or who need sample records for lead qualification, carrier research and price comparison workflows. FeedRail offers both $750-$990/mo managed data feeds and $39-$59 one-time MCP & Automation Starter Packs at https://getfeedrail.com/store/packs.

## Setup

1. Install **FeedRail B2B Data Feeds** from the Dify Marketplace.
2. Add any of the six tools to an Agent, Chatflow or Workflow.
3. No API key or account is required. Call `get_feed_metrics` first to see current pipeline counts, or call one of the sample tools directly with a filter such as `rightmove`, `TX` or `idealo`.

## Credentials

No API key, token or account is required. All six tools call the public endpoints listed below over HTTPS. Paid FeedRail managed data feeds and one-time MCP & Automation Starter Packs are sold separately at `https://getfeedrail.com/store/packs` and are not needed to use this plugin.

## Connection requirements

Outbound HTTPS access to `getfeedrail.com` on port 443 is required. The plugin contacts only `getfeedrail.com` and uses a 30 second request timeout. The package declares only `getfeedrail.com` under `network.domains`. Prompts, conversation history and workspace data stay in Dify; only the tool parameters you pass are sent as query parameters.

## Tools

| Tool | What it does |
| --- | --- |
| `get_feed_metrics` | Return live pipeline totals: PropTech listings and portals, FMCSA carrier and new-authority counts, active DACH feeds, SLA and update timestamp. |
| `get_proptech_sample` | Return live PropTech sample rows from up to 15 portals. Filter by portal, ISO country code or city; limit 1 to 50 rows. |
| `get_freight_sample` | Return live newly authorized US FMCSA motor carrier rows. Filter by two-letter state code or state name; limit 1 to 50 rows. |
| `get_dach_sample` | Return live DACH price rows with current price, previous price, delta percent, merchant count and stock status. Filter by portal or feed type. |
| `list_feed_plans` | Return current FeedRail plans and prices for all three verticals or one vertical. |
| `export_feed_sample_csv` | Return the same live sample rows as CSV text for a selected vertical, with the same state or portal filter. |

## Usage examples

- "Show me the current FeedRail pipeline totals and the last update time."
- "Pull three live Zumper rental listings with price, city and listing URL."
- "Find newly authorized FMCSA motor carriers in Texas and list USDOT number, legal name, fleet tier and authority date."
- "Show idealo.de price drops in the DACH feed, including previous price and delta percent."
- "Compare FeedRail PropTech and Freight monthly and annual plan prices."
- "Export five live Freight sample rows as CSV for a Code node."

### In a workflow

1. Start with `get_feed_metrics` to confirm the pipeline data is current.
2. Use `get_proptech_sample`, `get_freight_sample` or `get_dach_sample` with a filter and limit. Each tool returns a JSON message with the full rows and metadata, plus a short text summary.
3. Pass the JSON output to a Code or LLM node. Use `export_feed_sample_csv` when a node expects CSV text.
4. Use `list_feed_plans` when the workflow needs current prices for a proposal or comparison.

## Data sources and fields

- **PropTech:** live rows from FeedRail's PropTech pipeline across 15 portals, including Rightmove, Zoopla, Apartments.com, Zumper, Idealista, ImmobilienScout24, Redfin, Realtor and Bayut. Row fields: `source`, `kind`, `address`, `city`, `region`, `postal_code`, `country`, `price`, `currency`, `price_period`, `beds`, `baths`, `area`, `area_unit`, `property_type`, `listed_at`, `url`.
- **US Freight:** public FMCSA motor carrier records from the US Department of Transportation. Row fields: `dot_number`, `legal_name`, `dba_name`, `phy_city`, `phy_state`, `phy_zip`, `phone`, `email_address`, `company_officer`, `power_units`, `total_drivers`, `fleet_tier`, `operation_class`, `cargo_json`, `add_date`, `is_new_authority`.
- **DACH:** public German, Austrian and Swiss price feed rows. Row fields: `feed_type`, `portal`, `sku_or_ean`, `category`, `title`, `best_price_eur`, `prev_price_eur`, `delta_pct`, `merchants_count`, `in_stock`, `url`, `captured_at`.
- **Metrics:** `proptech_listings`, `proptech_portals`, `freight_carriers`, `freight_new_authorities`, `dach_feeds_active`, `sla_uptime`, `async_proof_eta_hours`, `updated_at`.

The public sample endpoint returns unfiltered rows when a filter matches nothing. The plugin checks each returned row against the requested portal, state or feed filter and drops non-matching rows, setting `filter_fallback: true` in the JSON output so a workflow can tell the difference.

## Pricing

The plugin and all sample tools are free. Paid FeedRail managed feeds are listed at `https://getfeedrail.com/api/plans`:

- PropTech from $990/mo ($9,900/yr)
- Freight from $750/mo ($7,500/yr)
- DACH from EUR 990/mo (EUR 9,900/yr)
- Dedicated pipelines and enterprise clusters from $2,950/mo

Annual prepaid plans cost 10x the monthly price (2 months free). Use `list_feed_plans` for the complete live list.

FeedRail also offers one-time MCP & Automation Starter Packs at $39-$59 and a catalog of 24 MCP & Automation packs from $39 to $79 at https://getfeedrail.com/store/packs. Starter pack pricing is separate from this free Dify plugin and its sample tools.

## Limitations

- Public sample endpoints return at most 50 rows per call and are a subset of the full managed feed. They are for previews, enrichment tests and workflow prototypes, not bulk delivery.
- The sample filter matches substrings for PropTech and DACH rows, and exact two-letter state codes for Freight rows. The plugin rejects an unknown state instead of letting the endpoint fall back to nationwide rows.
- Freight rows are public FMCSA business records that can include a business phone, email address and company officer name. Buyers are responsible for TCPA and CAN-SPAM compliance when using them for outreach.
- PropTech and DACH rows contain publicly listed facts. The plugin is not affiliated with or endorsed by any source portal, FMCSA or the US Department of Transportation.
- The public endpoints do not require an account and the plugin stores no data. Dify may retain tool inputs and outputs in your own workflow run logs.

## Links

- Website: https://getfeedrail.com
- PropTech feed: https://getfeedrail.com/proptech
- Freight feed: https://getfeedrail.com/freight
- DACH feed: https://getfeedrail.com/dach
- Live plans: https://getfeedrail.com/api/plans
- MCP & Automation Starter Packs: https://getfeedrail.com/store/packs
- Privacy policy: https://getfeedrail.com/privacy
- Terms: https://getfeedrail.com/terms
- Source repository: https://github.com/benthepythondev00/feedrail-dify-plugin
- Contact: ben@listingrail.com
