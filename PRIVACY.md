# Privacy Policy for FeedRail B2B Data Feeds Dify Plugin

Last updated: 2026-12-23

This plugin is operated by Listingrail for FeedRail (`https://getfeedrail.com`). It connects Dify to FeedRail's public sample endpoints at `https://getfeedrail.com`.

## Data the plugin sends

When a tool runs, the plugin sends the tool parameters you provide (vertical, portal, country, city, state or feed filter text, and row limit) as query parameters to `getfeedrail.com` over HTTPS. It sends no API key, account credentials, prompts, conversation history, Dify project data or workspace content. Freight state names are converted to two-letter state codes on the plugin host before the request.

## Data the plugin receives

The API returns public B2B data records:

- PropTech listing facts: source portal, rent or sale kind, address, city, region, postal code, country, price, currency, price period, beds, baths, area, property type, listing timestamp and URL.
- US FMCSA motor carrier records: USDOT number, legal and DBA name, business city, state and ZIP, business phone and email from public FMCSA filings, company officer name, power units, drivers, fleet tier, operation class, cargo JSON, authority date and new-authority flag.
- DACH price feed rows: feed type, portal, SKU or EAN, category, title, best and previous EUR price, delta percent, merchant count, stock status, URL and capture timestamp.
- Pipeline counts from `/api/metrics` and plan prices from `/api/plans`.

## Storage and logging

The plugin does not collect, store, persist or log tool inputs, responses or credentials on its runtime host. Requests are processed in memory and returned to Dify. No user account is created and no API key exists. Dify may retain tool inputs and outputs in your own workflow run logs according to your Dify configuration.

## Third parties

Requests from the plugin go only to `getfeedrail.com`, operated by Listingrail. FeedRail's own pipelines read publicly available property listings, public US Department of Transportation FMCSA records, and public DACH price pages. The plugin does not share data with any other third party.

## Contact

Questions about this policy: `ben@listingrail.com`.
