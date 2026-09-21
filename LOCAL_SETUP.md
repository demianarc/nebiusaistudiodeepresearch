# Local Nebius × Tavily demo

This demo builds on [Universal Deep Research](https://github.com/demianarc/nebiusaistudiodeepresearch)
at upstream commit `7d0cb16`.

## First-time setup

Use Python 3.12, [uv](https://docs.astral.sh/uv/), and Node.js 20 or newer.
Run the commands below from the repository root.

Create `backend/.env` with the following values, replacing the two key placeholders:

```dotenv
NEBIUS_API_KEY=your-nebius-api-key
TAVILY_API_KEY=your-tavily-api-key
HOST=127.0.0.1
PORT=8000
FRONTEND_URL=http://localhost:3004
DEFAULT_MODEL=nebius-kimi-k2
NEBIUS_BASE_URL=https://api.tokenfactory.nebius.com/v1/
NEBIUS_MODEL=moonshotai/Kimi-K2.6
MAX_TOPICS=1
MAX_SEARCH_PHRASES=1
COPY_INTO_STDOUT=false
```

Create `frontend/.env.local` before building:

```dotenv
NEXT_PUBLIC_BACKEND_BASE_URL=http://localhost
NEXT_PUBLIC_BACKEND_PORT=8000
NEXT_PUBLIC_API_VERSION=v1
NEXT_PUBLIC_ENABLE_V2_API=false
NEXT_PUBLIC_DRY_RUN=false
NEXT_PUBLIC_FRONTEND_PORT=3004
NEXT_PUBLIC_FRONTEND_HOST=localhost
```

Both environment files are ignored by Git. The v1 settings are required for this demo's
model and search controls. `FRONTEND_URL` enables backend requests from the UI on port 3004.

Install dependencies and build the frontend:

```bash
uv venv --python 3.12 backend/venv
uv pip install --python backend/venv/bin/python -r backend/requirements.txt
npm --prefix frontend ci
npm --prefix frontend run build
```

## Start

1. Complete the first-time setup above.
2. Run from this directory:

   ```bash
   ./start-demo.sh
   ```

3. Open http://localhost:3004 and enter a research question.

Choose a **Model** in the Nebius Token Factory panel before starting research.
The list comes from your key's live Nebius catalog and excludes embedding models.
Temperature (when listed as supported by Nebius) and the output token limit per model call
are shown directly below the model selector. Controls are locked while a run is active.
The selected model appears with the research progress and is saved with the session,
including when continuing report generation later.

The Tavily panel exposes `search_depth` (`basic` or `advanced`), `max_results`
(3, 5, 10, 15, or 20), `time_range`, `include_domains`, and `exclude_domains`.
Enter domain names without URLs, separated by commas. Filters apply to every search in the run
and are saved in the session artifacts. The UI defaults are `search_depth: basic`,
`max_results: 5`, `time_range: null`, `include_domains: []`, and `exclude_domains: []`.
Full source content stays enabled
for the research pipeline. See the [Tavily Search reference](https://docs.tavily.com/documentation/api-reference/endpoint/search).

Keep the terminal open. Ctrl+C stops both services. Restart after editing backend environment settings.
Logs are in `backend/logs/local-backend.log` and `backend/logs/local-frontend.log`.
Research artifacts are in `backend/instances/`.

## Configuration

- Backend: Python 3.12 virtual environment, FastAPI, loopback port 8000.
- Frontend: Next.js, loopback port 3004.
- The cookbook's v1 pipeline is enabled, with real search (`NEXT_PUBLIC_DRY_RUN=false`).
- `NEBIUS_BASE_URL` points to `https://api.tokenfactory.nebius.com/v1/`.
- `NEBIUS_MODEL` sets the initial UI selection, currently `moonshotai/Kimi-K2.6`.
- Initial research limits: one topic and one search phrase. Change `MAX_TOPICS` and `MAX_SEARCH_PHRASES` in `backend/.env` for longer runs.
- Strategy controls belong to v2 and are hidden while v1 is selected.

## Rebuild

```bash
npm --prefix frontend run build
```

Stop the demo before rebuilding. Rebuild after changing frontend source or any
`NEXT_PUBLIC_*` environment values, then run `./start-demo.sh` again.

## Verification boundary

The production frontend build and 15 offline tests pass, including independent model settings,
catalog filtering, invalid input, and saved-model report continuation.
Short live inference checks returned matching model IDs for Kimi K2.6 and Qwen3 30B.
The browser completed a live Qwen3 30B research run with temperature 0.5 and 4,096 output tokens:
one Tavily search, nine processed sources, and a rendered report with source links.
Session: `20260915T130257Z-8a5f1cca`. The browser console had no warnings or errors.

The September 19 UI update was verified with a live Qwen3 30B run, 4,096 output tokens,
`search_depth: advanced`, `max_results: 3`, `time_range: year`,
`include_domains: [nebius.com]`, and `exclude_domains: [reddit.com]`.
All three returned sources were on nebius.com; the final report rendered successfully.
Session: `20260919T132045Z-6dce4458`. Offline checks cover validation, independent filters,
API-to-Tavily forwarding, and unchanged behavior when search settings are omitted.
The final frontend build passed. Browser checks confirmed visible domain-validation errors,
keyboard navigation, and no horizontal overflow at 320, 768, 1024, and 1440px.

Known model limitation: the upstream prompt-decomposition parser expects exactly two paragraphs.
Some reasoning-model responses (observed with Nemotron 3.5 Lightning) violate this format;
the new visual/search controls do not resolve that model-specific compatibility issue.

Run the offline regression checks with:

```bash
cd backend
venv/bin/python -m unittest discover -v
```
