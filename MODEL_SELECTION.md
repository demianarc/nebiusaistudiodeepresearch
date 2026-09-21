# Model controls for the local booth demo

## Scope and API contract

- Load chat-capable models from Nebius Token Factory using the backend API key.
- `GET /api/models` returns model IDs, names, context lengths, sampling support, and configured defaults. It never returns credentials.
- Extend `POST /api/research` with optional `model`, `temperature` (0–2), and `max_tokens` (256–32768). Existing requests keep their defaults.
- Validate selected model IDs against the provider catalog before starting a live research request. Keep the provider URL and credentials server-side.
- Bind settings to each research client, use them for every model call, save them with the session, and reuse them when finalizing that session.
- Show a labeled model dropdown plus generation controls. Disable changes during a run and show the active model with results.
- Show model-list loading/retry states and useful provider failure messages.

## Verification

- Offline API tests: catalog filtering, invalid selections/parameters, defaults, settings isolation, and report continuation.
- Production frontend build and browser verification of selection and controls.
- Live Token Factory checks for two distinct selections; one full research run through Tavily and report generation if the providers are available.

This change targets the cookbook's v1 pipeline. Custom v2 strategies remain outside this demo.

## Tavily search controls (v1)

`POST /api/research` accepts an optional `tavily` object:

```json
{"search_depth":"basic","max_results":5,"time_range":null,"include_domains":[],"exclude_domains":[]}
```

Depth is `basic` or `advanced`; result count is 1–20; time range is null, `day`, `week`,
`month`, or `year`. Each domain list supports up to 20 domain names in this demo.
Names are trimmed, lowercased, and deduplicated. URLs, malformed domains, unknown fields,
and identical include/exclude entries return HTTP 422 before research starts.
Omitting the object preserves the existing SDK defaults. The object is run-local and is
saved as `search_configuration`; each `search_response_raw` records the outbound options.
Report continuation uses previously collected sources, so it does not run new searches.
These controls target the v1 pipeline used by this UI.
