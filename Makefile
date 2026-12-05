.SILENT:
.PHONY: dev lint fmt typecheck fix test

all: fmt lint typecheck test

dev:
	-uv run uvicorn main:app --app-dir app --reload --log-config logging.json

lint:
	-uv run ruff check .

fmt:
	-uv run ruff format .

typecheck:
	-uv run ty check

fix:
	-uv run ruff check --fix .
	-uv run ruff format .

test:
	-uv run pytest
