# ClickHouse Event Tracker

A compact event-ingestion and analytics API built with FastAPI and ClickHouse.

## Features

- Record individual events or ingest batches of up to 500 events.
- Store event timestamps, event type, page, and optional user ID.
- Query total events and unique users.
- Query popular pages and event-type counts.
- Database-aware health endpoint.
- Docker Compose, pytest, and GitHub Actions CI.

## Stack

Python 3.12 · FastAPI · ClickHouse · clickhouse-connect · Docker Compose · pytest

## Run with Docker

```bash
git clone https://github.com/krishnagupta-007/clickhouse-event-tracker.git
cd clickhouse-event-tracker
docker compose up --build
```

API: http://localhost:8000  
Interactive docs: http://localhost:8000/docs

## Try it

Single event:

```bash
curl -X POST http://localhost:8000/events \
  -H 'Content-Type: application/json' \
  -d '{"event_type":"page_view","page":"/","user_id":"user-1"}'
```

Batch ingestion:

```bash
curl -X POST http://localhost:8000/events/batch \
  -H 'Content-Type: application/json' \
  -d '[{"event_type":"page_view","page":"/"},{"event_type":"signup","page":"/join"}]'
```

Analytics:

```bash
curl http://localhost:8000/analytics/summary
curl http://localhost:8000/analytics/pages
curl http://localhost:8000/analytics/event-types
```

## Tests

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -q
```

Unit tests use a fake ClickHouse client; they do not replace an integration test against a running ClickHouse server.

## Configuration

Copy `.env.example` to `.env` when running locally and configure the ClickHouse host, port, user, password, and database. Docker Compose supplies container-network settings for the API.

## Notes

The MergeTree sorting key starts with `event_type` to support event-type filtering and grouping. The project remains a learning demo; production ingestion would also need authentication, rate limiting, retention policies, and workload-specific schema benchmarking.
