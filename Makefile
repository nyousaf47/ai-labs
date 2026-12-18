.PHONY: help install db-up db-down db-reset db-ps db-logs db-psql ingest test lint format check

COMPOSE := docker compose -f docker-compose.yml
SERVICE := ai-labs-postgres

help:      ## Show these commands
	@grep -E '^[a-z-]+:.*##' Makefile | sed 's/:.*## /\t/'

install:   ## Install dependencies
	uv sync

db-up:     ## Build and start Postgres in Docker, remove leftover old containers
	$(COMPOSE) up -d --build --remove-orphans

db-down:   ## Stop and remove the container (data and image are kept)
	$(COMPOSE) down --remove-orphans

db-reset:  ## Delete container, data and image, then build and start fresh
	$(COMPOSE) down --remove-orphans --volumes --rmi all
	$(COMPOSE) up -d --build

db-ps:     ## Show the container and its health
	$(COMPOSE) ps

db-logs:   ## Show the last 50 lines of the Postgres log
	$(COMPOSE) logs --tail 50 $(SERVICE)

db-psql:   ## Open a SQL prompt inside the container (\q to quit)
	$(COMPOSE) exec $(SERVICE) psql -U labs -d labs

ingest:    ## Save the help article chunks in Postgres (needs db-up)
	uv run python 05-rag/ingest.py

test:      ## Run the tests, one lesson at a time (no key, network or database)
	@for lesson in 0*/; do \
		if ls $$lesson/test_*.py >/dev/null 2>&1; then \
			echo "== $$lesson"; uv run pytest -q $$lesson || exit 1; \
		fi; \
	done

lint:      ## Check code style
	uv run ruff check
	uv run ruff format --check

format:    ## Fix code style
	uv run ruff check --fix
	uv run ruff format

check: lint test  ## Everything that must pass before a commit
