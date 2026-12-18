.DEFAULT_GOAL := help
.PHONY: help install run seed reseed import test lint fix check smoke \
        up down logs restart docker-test docker-reset shell-db clean

APP := uv run flask --app wsgi
URL ?= http://localhost:8000

help:  ## Show this help
	@awk 'BEGIN {FS = ":.*## "} /^[a-zA-Z_-]+:.*## / {printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

##@ Local (no Docker, SQLite)
install:  ## Install dependencies from uv.lock
	uv sync

run: install  ## Seed if empty, then run the dev server on :5000
	$(APP) seed
	$(APP) run --debug

seed:  ## Seed sample data (no-op if data exists)
	$(APP) seed

reseed:  ## Replace all data with fresh sample data
	$(APP) seed --reset

import:  ## Import a delimited export: make import FILE=data/sample_export.txt DELIM=';'
	$(APP) import-csv $(FILE) --delimiter "$(or $(DELIM),;)"

##@ Quality
test:  ## Run the test suite
	uv run pytest -q

lint:  ## Lint with ruff
	uv run ruff check .

fix:  ## Auto-fix lint issues
	uv run ruff check . --fix

check: lint test  ## Everything CI's fast job runs

##@ Docker (app + Postgres on :8000)
up:  ## Build and start the stack in the background
	docker compose up --build -d --wait

down:  ## Stop the stack (keeps data)
	docker compose down

logs:  ## Follow web logs
	docker compose logs -f web

restart:  ## Restart the web container
	docker compose restart web

smoke:  ## End-to-end check of a running stack (URL=... to override)
	./scripts/smoke.sh $(URL)

docker-test:  ## Lint + tests inside a container
	docker compose --profile test run --rm --build test

docker-reset:  ## Wipe the Postgres volume and start fresh
	docker compose down -v
	$(MAKE) up

shell-db:  ## Open psql against the running Postgres
	docker compose exec db sh -c 'psql -U "$$POSTGRES_USER" -d "$$POSTGRES_DB"'

##@ Housekeeping
clean:  ## Remove local DB, caches, and the virtualenv
	rm -rf instance .venv .pytest_cache .ruff_cache
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
