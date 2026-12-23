# Repository Guidelines

## Project Structure & Module Organization

The Python package lives in `src/massive_lakehouse/`. Its modules cover API access (`client.py`), pagination (`paginator.py`), ingestion (`ingestion.py`), and output sinks (`sinks.py`). Phase-based runnable examples are in `scripts/`; automated tests are in `tests/`. `landing/` is local output and is ignored by Git. The README tracks the project roadmap.

## Build, Test, and Development Commands

Use Python 3.10 or newer. Create and activate a virtual environment, then install the package with development tools:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

Run the test suite with `python -m pytest`. Check style with `ruff check src tests`. Install the optional Databricks integration dependencies with `python -m pip install -e ".[databricks]"`. Run a phase script from the repository root, for example `python scripts/phase2c_run.py`.

## Coding Style & Naming Conventions

Follow Ruff's configured 100-character line limit and standard Python conventions: four-space indentation, `snake_case` for modules, functions, and variables, and `PascalCase` for classes. Keep package code in `src/massive_lakehouse/`; scripts should orchestrate the package rather than duplicate its logic.

## Testing Guidelines

Tests use pytest and are located in `tests/`, with filenames matching `test_*.py`. Add or update focused tests for changes to API handling, pagination, retries, ingestion, or sinks. Run `python -m pytest` from the repository root before submitting changes.

## Commit & Pull Request Guidelines

Recent commits use short, imperative-style subjects, often prefixed with a type such as `feat:` or `chore:` (for example, `feat: phase 2a pagination`). Keep each commit focused. Pull requests should explain the change and its motivation, list validation performed, and link a related issue when applicable. Include sample output or screenshots when a change affects user-visible results.

## Security & Configuration

Keep credentials in a local `.env` file and use `.env.example` to document required variable names. Never commit API keys, tokens, or generated landing data. Ensure `.env` values are loaded through the existing configuration approach when adding scripts or integrations.

## Architecture & Invariants
- `MassiveClient` handles HTTP only (auth, throttling, retries). `CursorPaginator` follows
  `next_url`. `TickerIngestionJob` decides file layout. A sink decides where the bytes go.
  Keep these responsibilities separate.
- Raw pages are written exactly as the API returned them. Do not clean or reshape data at
  landing; that belongs in bronze/silver.
- The landing layout is a contract with the Phase 4 Auto Loader job:
  `tickers/snapshot_date=YYYY-MM-DD/run_id=<id>/page_NNNNN.json`, with `_manifest.json`
  written last as the completion marker.
- New destinations are new sink classes exposing `write_text(relative_path, content)`.
  Do not add destination logic to the job.

## API & Rate Limits
- The free tier allows 5 requests/minute; `MassiveClient` waits about 13 s between calls.
  Use a small `max_pages` for manual runs.
- Retry only 429, 5xx and network errors. Never retry other 4xx (e.g. 401).
- Tests must never call the real API. Use fake clients, paginators and sinks.

## Secrets
- The API key travels as the `apiKey` query parameter, so request URLs are sensitive.
  Never print or log a URL, `response.url` or request params. Do not use
  `raise_for_status()`: its message includes the URL. Raise errors containing only the status.
- Package code receives the key as an argument. Only scripts call `load_dotenv()` and read
  `MASSIVE_API_KEY`.

## Environment Notes
- Developed on Windows PowerShell with Python 3.11. Do not chain commands with `&&`
  (unsupported in Windows PowerShell 5.1); use separate lines or `;`.
- Databricks target: Free Edition, volume `/Volumes/workspace/stocks/raw/massive`,
  CLI profile `DEFAULT`.