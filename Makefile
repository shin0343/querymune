.PHONY: install api web test lint typecheck build check

install:
	uv sync --project apps/api --locked
	npm --prefix apps/web ci

api:
	uv run --project apps/api --locked uvicorn querymune.main:app --host 127.0.0.1

web:
	npm --prefix apps/web run dev

test:
	uv run --project apps/api --locked pytest -c apps/api/pyproject.toml tests

lint:
	uv run --project apps/api --locked ruff check apps/api/src tests benchmarks
	uv run --project apps/api --locked ruff format --check apps/api/src tests benchmarks
	npm --prefix apps/web run lint

typecheck:
	npm --prefix apps/web run typecheck

build:
	npm --prefix apps/web run build

check:
	$(MAKE) test lint typecheck build
