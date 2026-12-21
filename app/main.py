from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.database import get_client, init_db


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="ClickHouse Event Tracker",
    description="A tiny API for collecting events and querying analytics.",
    version="1.0.0",
    lifespan=lifespan,
)


class EventIn(BaseModel):
    event_type: str = Field(min_length=1, max_length=100)
    page: str = Field(min_length=1, max_length=500)
    user_id: str = Field(default="", max_length=100)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/events", status_code=201)
def track_event(event: EventIn):
    try:
        get_client().insert(
            "events",
            [[datetime.now(timezone.utc), event.event_type, event.page, event.user_id]],
            column_names=["event_time", "event_type", "page", "user_id"],
        )
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Could not save event") from exc
    return {"message": "Event recorded"}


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
