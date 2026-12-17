# syntax=docker/dockerfile:1
# Test runner image: Python + pinned packages + Chromium/chromedriver for headless web UI tests.
# Build (from the project root):  docker build -f infra/docker/Dockerfile -t briefcam-tests .
# Run:    docker run --rm --shm-size=1g -v "${PWD}/output:/app/output" briefcam-tests

# Fixed Python minor version and Debian release, so every build starts from the same base.
FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Chromium and its matching chromedriver come from the same Debian package set,
# so their versions always agree and nothing is downloaded when the tests run.
RUN apt-get update \
 && apt-get install -y --no-install-recommends chromium chromium-driver fonts-liberation \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Dependencies first: this layer is cached and rebuilt only when requirements.txt changes.
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# Defaults for running inside the container; each one can be overridden with `docker run -e NAME=value`.
ENV HEADLESS=true \
    CHROME_BINARY=/usr/bin/chromium \
    CHROMEDRIVER_PATH=/usr/bin/chromedriver \
    CHROME_ARGS="--no-sandbox --disable-dev-shm-usage --disable-gpu" \
    OUTPUT_DIR=/app/output \
    LOG_LEVEL=INFO \
    SE_AVOID_STATS=true

# Reports, logs and screenshots are written here; mount a host folder on it to keep them.
VOLUME ["/app/output"]

# `docker run IMAGE <pytest args>` replaces CMD, e.g. `-m api` or `-m webui`.
ENTRYPOINT ["python", "-m", "pytest", "-p", "no:cacheprovider"]
CMD ["-v"]
