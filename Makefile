.PHONY: help dev test lint typecheck migrate seed e2e case-coverage api-spec format

ROOT_DIR := $(shell pwd)
PYTHON := $(ROOT_DIR)/apps/api/.venv/bin/python
PYTEST := $(ROOT_DIR)/apps/api/.venv/bin/pytest
RUFF := $(ROOT_DIR)/apps/api/.venv/bin/ruff
MYPY := $(ROOT_DIR)/apps/api/.venv/bin/mypy
ALEMBIC := $(ROOT_DIR)/apps/api/.venv/bin/alembic

help:
	@echo "7teen ITC Follow-up Portal - Makefile commands:"
	@echo "  make dev           - Start full development stack"
	@echo "  make test          - Run all unit and integration tests"
	@echo "  make lint          - Run linters (Ruff and ESLint)"
	@echo "  make typecheck     - Run typecheckers (Mypy and TypeScript)"
	@echo "  make format        - Format codebase (Ruff)"
	@echo "  make migrate       - Run database migrations"
	@echo "  make seed          - Seed database with dev/test fixtures"
	@echo "  make e2e           - Run end-to-end tests"
	@echo "  make case-coverage - Check edge-case ID test coverage"
	@echo "  make api-spec      - Re-generate OpenAPI spec and typed web client"

dev:
	@echo "Starting 7teen development services..."
	@which docker-compose >/dev/null 2>&1 && docker-compose -f infra/docker-compose.yml up -d || true
	@echo "Run backend:  cd apps/api && .venv/bin/uvicorn app.main:app --reload --port 8000"
	@echo "Run worker:   cd apps/api && .venv/bin/arq app.workers.settings.WorkerSettings"
	@echo "Run frontend: cd apps/web && npm run dev"

test:
	@echo "==> Running API tests..."
	cd apps/api && $(PYTEST) -v
	@echo "==> Checking edge-case coverage..."
	python3 scripts/case_coverage.py

lint:
	@echo "==> Linting API with Ruff..."
	cd apps/api && $(RUFF) check .
	cd apps/api && $(RUFF) format --check .
	@echo "==> Linting Web with ESLint..."
	cd apps/web && npm run lint

typecheck:
	@echo "==> Typechecking API with Mypy..."
	cd apps/api && $(MYPY) app
	@echo "==> Typechecking Web with TypeScript..."
	cd apps/web && npm run typecheck

format:
	@echo "==> Formatting API..."
	cd apps/api && $(RUFF) format .
	cd apps/api && $(RUFF) check --fix .

migrate:
	@echo "==> Running Alembic migrations..."
	cd apps/api && $(ALEMBIC) upgrade head

seed:
	@echo "==> Running seed script..."
	@test -f seeds/seed.py && cd apps/api && $(PYTHON) ../../seeds/seed.py || echo "Seeds script will be populated in Phase P2"

e2e:
	@echo "==> Running E2E tests..."
	@echo "E2E suites will be executed via Playwright in later phases"

case-coverage:
	python3 scripts/case_coverage.py

api-spec:
	@echo "==> Generating OpenAPI spec..."
	cd apps/api && $(PYTHON) scripts/generate_openapi.py
	@echo "==> Generating TypeScript API client..."
	cd apps/web && npm run generate:api
