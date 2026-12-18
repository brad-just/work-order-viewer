FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.10 /uv /uvx /bin/

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=0 UV_LINK_MODE=copy UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:$PATH"
WORKDIR /srv

# Install locked dependencies first so this layer is cached until the lockfile changes.
# INSTALL_DEV=true also installs the dev group (pytest, ruff) for the `test` service.
ARG INSTALL_DEV=false
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-install-project $([ "$INSTALL_DEV" = "true" ] || echo --no-dev)

COPY . .
RUN useradd --create-home appuser && chown -R appuser /srv
USER appuser

ENV FLASK_APP=wsgi.py
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --retries=5 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"

# Seeds on first start (no-op once data exists), then serves.
CMD ["sh", "-c", "flask seed && exec gunicorn -b 0.0.0.0:8000 -w 2 wsgi:app"]
