# Work Order Viewer

A small Flask app that shows factory work orders in a sortable table, filtered by department,
with an inline viewer for each item's production drawing (PDF).

> **History:** this started as a school-era project (2019) that read an ERP text export from a
> hardcoded path and kept sort state in a global object. It has since been rewritten: app
> factory, a real database, stateless sorting, tests, and Docker. All data in this repo is
> fictional.

## Running it

You can run the app two ways. Both give you the same app at <http://localhost:8000> (Docker)
or <http://127.0.0.1:5000> (local Flask dev server).

### Option A: With Docker (app + Postgres)

Requires Docker with Compose v2 (Docker Desktop, OrbStack, Colima, or Docker Engine).

```bash
docker compose up --build
```

Open <http://localhost:8000>, pick a department, and click column headers to sort.
On first start the app creates the tables and seeds 60 fictional orders into Postgres.
Data lives in a named volume, so it survives restarts.

| Command | What it does |
|---|---|
| `docker compose up --build -d` | Run in the background |
| `docker compose logs -f web` | Follow the app logs |
| `docker compose exec web flask seed --reset` | Replace data with fresh sample data |
| `docker compose --profile test run --rm --build test` | Lint and run the test suite in a container |
| `./scripts/smoke.sh` | End-to-end check against the running stack (login, sort, PDF) |
| `docker compose down` | Stop (keeps the data) |
| `docker compose down -v` | Stop and delete the database volume |

Copy `.env.example` to `.env` to change ports or credentials. If port 8000 is taken,
set `WEB_PORT=8080` in `.env`.

### Option B: Without Docker (SQLite)

Requires [uv](https://docs.astral.sh/uv/) (it installs the right Python for you).

```bash
uv sync                                 # create .venv from uv.lock
uv run flask --app wsgi seed            # create + fill ./instance/workorders.sqlite3
uv run flask --app wsgi run --debug     # http://127.0.0.1:5000
uv run pytest                           # run the tests
```

To point the non-Docker app at your own Postgres instead, set `DATABASE_URL`, for example
`DATABASE_URL=postgresql+psycopg://user:pass@localhost:5432/workorders`.

### How it is verified

GitHub Actions (`.github/workflows/ci.yml`) runs two jobs on every push and pull request:

1. **test**: `ruff` and `pytest` via uv.
2. **containers**: builds the image, runs the tests inside the container, starts the full
   Compose stack with Postgres, runs `scripts/smoke.sh`, then restarts the web container and
   checks the data is not duplicated.

### Shortcuts (`make`)

Run `make help` for the full list. The common ones:

| Command | What it does |
|---|---|
| `make run` | Install, seed if empty, and start the local dev server (no Docker) |
| `make check` | Lint + tests |
| `make up` / `make down` | Start / stop the Docker stack |
| `make smoke` | End-to-end check against the running stack |
| `make docker-test` | Lint + tests inside a container |
| `make docker-reset` | Wipe the Postgres volume and start fresh |
| `make shell-db` | Open `psql` on the Docker database |
| `make import FILE=... DELIM=';'` | Import a delimited ERP export |
| `make clean` | Remove local DB, caches, and `.venv` |

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `SECRET_KEY` | `dev-only-not-secret` | Session signing. **Set a real value outside local demos.** |
| `DATABASE_URL` | local SQLite file | SQLAlchemy URL (Compose points this at Postgres) |
| `PDF_DIR` | `data/pdfs` | Folder of `<ItemID>.pdf` drawings; `placeholder.pdf` is served when missing |

## Importing your own data

```bash
uv run flask --app wsgi import-csv data/sample_export.txt --delimiter ";"
```

Required columns are listed in `app/services/importer.py`. Numbers like `3.0` become integers
and `... 00:00:00` timestamps become dates (carried over from the original converter).

## Dependencies

Managed with [uv](https://docs.astral.sh/uv/). Dependencies live in `pyproject.toml`
(`dev` tools in the `dev` dependency group) and are pinned in `uv.lock`.

```bash
uv add <package>          # add a runtime dependency
uv add --dev <package>    # add a dev dependency
uv lock --upgrade         # refresh pins
```

Commit both `pyproject.toml` and `uv.lock`. The Docker image and CI install with `--locked`,
so a stale lockfile fails the build.

## Layout

```
app/
  __init__.py        app factory + CLI commands
  config.py          env-driven config (Config, TestConfig)
  models.py          WorkOrder model + sortable COLUMNS whitelist
  routes.py          pages, /health, /pdf/<item_id>
  seed.py            deterministic fictional sample data
  services/          orders.py (queries), importer.py (text export -> DB)
  templates/ static/
tests/               pytest suite (in-memory SQLite)
data/pdfs/           placeholder drawing
```

## Known limitations

- The department "login" is a demo gate, **not authentication**. Don't expose it publicly
  with real data.
- Bootstrap/jQuery load from a CDN.
- Possible next steps: real auth, pagination, filtering/search, Alembic migrations.

## License

MIT
