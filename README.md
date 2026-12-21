# ClickHouse Event Tracker

A small beginner-friendly analytics API built with **FastAPI** and **ClickHouse**. Send events to the API, then query page views and event statistics.

## What it does

- Records events with an event type, page, optional user ID, and timestamp.
- Stores events in a ClickHouse MergeTree table.
- Shows total events and unique users.
- Lists the most-viewed pages and event-type counts.

## Tech stack

Python 3.12 · FastAPI · ClickHouse · clickhouse-connect · Docker Compose · pytest

## Run with Docker

You need Docker Engine and the Docker Compose plugin.

```bash
git clone https://github.com/krishnagupta-007/clickhouse-event-tracker.git
cd clickhouse-event-tracker
docker compose up --build
```

The API is available at http://localhost:8000. Interactive API docs: http://localhost:8000/docs.

## Try it

Record an event:

```bash
curl -X POST http://localhost:8000/events \
  -H "Content-Type: application/json" \
  -d '{"event_type":"page_view","page":"/","user_id":"user-1"}'
```

Get the summary:

```bash
curl http://localhost:8000/analytics/summary
```

Get popular pages:

```bash
curl http://localhost:8000/analytics/pages
```

Get event-type counts:

```bash
curl http://localhost:8000/analytics/event-types
```

## Run tests locally

Create and activate a virtual environment, then install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -q
```

The tests use a fake ClickHouse client, so a running ClickHouse server is not needed for the unit tests.

## API reference

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/health` | Health check |
| POST | `/events` | Record an event |
| GET | `/analytics/summary` | Total events and unique users |
| GET | `/analytics/pages` | Top 10 pages by views |
| GET | `/analytics/event-types` | Counts grouped by event type |

## Notes

- ClickHouse data is persisted in the `clickhouse_data` Docker volume.
- The API creates the `events` table automatically when it starts.
- This is a learning project, not a production-ready analytics platform.
