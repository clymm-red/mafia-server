FROM python:3.13-slim

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

COPY pyproject.toml .
COPY uv.lock .

RUN uv sync --frozen --no-cache

COPY . .

CMD ["/app/.venv/bin/uvicorn", "main:app", "--app-dir", "/app/app", "--port", "8000", "--host", "0.0.0.0", "--log-config", "/app/logging.json"]
