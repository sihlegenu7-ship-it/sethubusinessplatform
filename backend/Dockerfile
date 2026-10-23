# syntax=docker/dockerfile:1
# FastAPI backend for Sethu's Studio. Dependencies come from uv.lock via uv (same as local and Render).

FROM ghcr.io/astral-sh/uv:0.12.23 AS uv

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    UV_PROJECT_ENVIRONMENT=/app/.venv

WORKDIR /app
COPY --from=uv /uv /usr/local/bin/uv

# Dependencies first so code changes don't reinstall them.
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --locked --no-dev --no-install-project

# Application code only: no .env, databases, backups or virtualenvs (see .dockerignore).
COPY alembic.ini ./
COPY alembic ./alembic
COPY src ./src
RUN uv sync --locked --no-dev

COPY --chmod=755 docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh
# Guard against Windows line endings in the entrypoint script.
RUN sed -i 's/\r$//' /usr/local/bin/docker-entrypoint.sh \
    && useradd --create-home --uid 10001 app \
    && mkdir -p /data \
    && chown app:app /data

USER app

# SQLite lives on /data, which should be a mounted volume. ENVIRONMENT=production keeps
# the credential checks on: SECRET_KEY and ADMIN_PASSWORD must be supplied at run time.
ENV PATH="/app/.venv/bin:$PATH" \
    PORT=8002 \
    ENVIRONMENT=production \
    DATABASE_URL=sqlite:////data/sethu_studio.db \
    RUN_MIGRATIONS=true

EXPOSE 8002

HEALTHCHECK --interval=10s --timeout=3s --start-period=20s --retries=3 \
    CMD python -c "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:%s/api/health' % os.environ.get('PORT', '8002'), timeout=3)"

ENTRYPOINT ["docker-entrypoint.sh"]
