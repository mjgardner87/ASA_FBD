.PHONY: help install dev test test-unit test-integration test-e2e test-cov \
        lint format type-check check migrate migrate-create clean build deploy

.DEFAULT_GOAL := help

help: ## Show this help message
	@echo "Collaboration Service - Available Commands"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install dependencies
	uv sync

dev: ## Start development server
	uv run uvicorn src.presentation.main:app --reload --host 0.0.0.0 --port 8004

test: ## Run all tests
	uv run pytest

test-unit: ## Run unit tests
	uv run pytest -m unit

test-integration: ## Run integration tests
	uv run pytest -m integration

test-e2e: ## Run end-to-end tests
	uv run pytest -m e2e

test-cov: ## Run tests with coverage
	uv run pytest --cov=src --cov-report=html --cov-report=term

lint: ## Lint code
	uv run ruff check src

format: ## Format code
	uv run ruff format src
	uv run ruff check --fix src

type-check: ## Type check with mypy
	uv run mypy src

check: lint type-check test ## Run all checks

migrate: ## Run database migrations
	uv run alembic upgrade head

migrate-create: ## Create new migration (use NAME=migration_name)
	@if [ -z "$(NAME)" ]; then \
		echo "Error: NAME required. Usage: make migrate-create NAME=add_user_table"; \
		exit 1; \
	fi
	uv run alembic revision --autogenerate -m "$(NAME)"

migrate-down: ## Rollback one migration
	uv run alembic downgrade -1

clean: ## Remove build artifacts
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	rm -rf htmlcov/ .coverage

build: ## Build Docker image
	docker build -t document-service:latest .

deploy: ## Deploy to Railway
	railway up

shell: ## Open Python shell with context
	uv run python

logs: ## Show logs
	tail -f logs/*.log
