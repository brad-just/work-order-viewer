# AGENTS.md

Guidance for AI coding agents (Claude Code, Codex, Cursor, Copilot, etc.) working in this repo.
Humans: see README.md.

## What this is
Flask 3 + Flask-SQLAlchemy app showing work orders per department. Postgres in Docker,
SQLite locally and in tests. All data is fictional.

## Commands
`make help` lists shortcuts (`make check` = lint + tests, `make up`, `make smoke`). Underlying commands:

| Task | Command |
|---|---|
| Install | `uv sync` (uses `uv.lock`) |
| Test | `uv run pytest -q` |
| Lint | `uv run ruff check .` (auto-fix imports: add `--fix`) |
| Run locally | `uv run flask --app wsgi seed && uv run flask --app wsgi run --debug` |
| Full stack | `docker compose up --build` (needs Docker; app on :8000) |
| Smoke test a running stack | `./scripts/smoke.sh [base_url]` |
| Tests in Docker | `docker compose --profile test run --rm --build test` |

Run `uv run ruff check .` and `uv run pytest -q` before declaring work done. Both must pass.
If Docker is unavailable locally, CI's `containers` job is the check for Dockerfile/Compose/Postgres changes; say so rather than claiming it was verified.

## Architecture
- `app/__init__.py` — `create_app(config)` factory and CLI (`seed`, `import-csv`). No import-time side effects.
- `app/models.py` — `WorkOrder`; `COLUMNS` is both the table headings and the **sort whitelist**.
- `app/services/` — pure query/import logic. Keep routes thin; put logic here.
- `app/routes.py` — one blueprint `main`. Routes are stateless: sort/direction come from query params; only `department` lives in the session.
- `tests/` — use the `app`, `client`, `custom_client` fixtures in `conftest.py` (in-memory SQLite, seeded).

## Conventions
- Python 3.12, type-annotated models, ruff (line length 100). `snake_case` everywhere.
- Add a test with every behaviour change. Prefer service-level tests; use route tests for HTTP behaviour.
- To add a sortable column: add it to the model **and** `COLUMNS`; the template picks it up.
- Schema changes: there is no migration tool yet (`db.create_all()`); say so in the PR if you change the schema, and note `docker compose down -v` is needed locally.

## Dependencies
- Manage with uv: `uv add <pkg>` / `uv add --dev <pkg>`. Never edit `uv.lock` by hand and never reintroduce `requirements.txt`.
- Commit `pyproject.toml` and `uv.lock` together.

## Do not
- Commit `.env`, real customer/ERP data, credentials, or company logos/branding. Sample data must stay fictional (`app/seed.py`).
- Build SQL by string-formatting user input; sort columns must come from `COLUMNS`.
- Add global mutable state (the original app's main bug).
- Describe the department picker as authentication — it is a demo gate.
- Add heavy dependencies (ORMs, frontend frameworks) without asking.

## Gotchas
- `/pdf/<item_id>` falls back to `data/pdfs/placeholder.pdf`; item ids are validated to alphanumerics and dashes.
- Tests use `TestConfig` (CSRF off). Real runs have CSRF on, so forms must include `form.csrf_token`.
