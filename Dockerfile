FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    QCORE_HOST=0.0.0.0 \
    QCORE_PORT=8000 \
    QCORE_DATABASE=/data/qcore.sqlite3

WORKDIR /opt/qcore
COPY pyproject.toml README.md ./
COPY src ./src

RUN python -m pip install --no-cache-dir ".[app]" \
    && useradd --create-home --uid 10001 qcore \
    && mkdir -p /data \
    && chown -R qcore:qcore /data /opt/qcore

USER qcore
EXPOSE 8000
VOLUME ["/data"]

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/v1/health', timeout=3).read()" || exit 1

CMD ["python", "-m", "qcore", "serve", "--host", "0.0.0.0", "--port", "8000"]
