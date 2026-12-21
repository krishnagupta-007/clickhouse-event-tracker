"""FastAPI endpoints for collecting and querying product events."""
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import Body, FastAPI, HTTPException
from pydantic import Field

from app.database import get_client, init_db
from app.schemas import EventCreate


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="ClickHouse Event Tracker",
    description="A small API for collecting events and querying analytics.",
    version="1.1.0",
    lifespan=lifespan,
)


def _insert_events(events: list[EventCreate]) -> None:
    rows = [
        [datetime.now(timezone.utc), event.event_type, event.page, event.user_id]
        for event in events
    ]
    get_client().insert(
        "events",
        rows,
        column_names=["event_time", "event_type", "page", "user_id"],
    )


@app.get("/health")
def health():
    try:
        if not get_client().ping():
            raise RuntimeError("ClickHouse ping failed")
    except Exception as exc:
        raise HTTPException(status_code=503, detail="ClickHouse unavailable") from exc
    return {"status": "ok", "database": "reachable"}


@app.post("/events", status_code=201)
def track_event(event: EventCreate):
    try:
        _insert_events([event])
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Could not save event") from exc
    return {"message": "Event recorded", "accepted": 1}


@app.post("/events/batch", status_code=201)
def track_events(events: list[EventCreate] = Body(..., min_length=1, max_length=500)):
    try:
        _insert_events(events)
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Could not save events") from exc
    return {"message": "Events recorded", "accepted": len(events)}


@app.get("/analytics/summary")
def analytics_summary():
    try:
        result = get_client().query(
            "SELECT count() AS total_events, "
            "uniqExactIf(user_id, user_id != '') AS unique_users FROM events"
        )
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Could not query analytics") from exc
    total, users = result.result_rows[0]
    return {"total_events": total, "unique_users": users}


@app.get("/analytics/pages")
def popular_pages():
    try:
        result = get_client().query(
            "SELECT page, count() AS views FROM events "
            "GROUP BY page ORDER BY views DESC LIMIT 10"
        )
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Could not query analytics") from exc
    return {"pages": [{"page": page, "views": views} for page, views in result.result_rows]}


@app.get("/analytics/event-types")
def event_types():
    try:
        result = get_client().query(
            "SELECT event_type, count() AS total FROM events "
            "GROUP BY event_type ORDER BY total DESC"
        )
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Could not query analytics") from exc
    return {
        "event_types": [
            {"event_type": kind, "total": total}
            for kind, total in result.result_rows
        ]
    }
