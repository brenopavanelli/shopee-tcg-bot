FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DATA_DIR=/app/data \
    DRY_RUN_FILE=/app/dry_run_offers.json

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src ./src
COPY data/dry_run_offers.json /app/dry_run_offers.json

RUN pip install --no-cache-dir . \
    && mkdir -p /app/data \
    && useradd --create-home --uid 1000 tcgbot \
    && chown -R tcgbot:tcgbot /app

USER tcgbot

CMD ["tcgbot-publish"]
