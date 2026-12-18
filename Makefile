.PHONY: up down test lint seed shell dev
up:        ## Start app + Postgres at http://localhost:8000
	docker compose up --build -d
down:      ## Stop and remove containers (add -v to wipe the DB)
	docker compose down
test:      ## Lint + tests in a container
	docker compose --profile test run --rm --build test
seed:      ## Re-seed Postgres with fresh sample data
	docker compose exec web flask seed --reset
dev:       ## Run locally without Docker (SQLite)
	uv sync && uv run flask --app wsgi seed && uv run flask --app wsgi run --debug
lint:
	uv run ruff check .
