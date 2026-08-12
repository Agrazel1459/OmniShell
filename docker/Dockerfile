# syntax=docker/dockerfile:1
FROM python:3.14-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

FROM base AS builder
COPY pyproject.toml requirements.txt ./
COPY omnishell ./omnishell
RUN pip install --no-cache-dir .

FROM base AS runtime
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin/omnishell /usr/local/bin/omnishell
COPY config ./config

RUN useradd --create-home --uid 1000 omnishell
USER omnishell

ENTRYPOINT ["omnishell"]
CMD ["--help"]
