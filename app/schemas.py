from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, Field


class EventCreate(BaseModel):
    event_type: str = Field(min_length=1, max_length=50)
    page: str = Field(min_length=1, max_length=500)
    user_id: Optional[str] = Field(default=None, max_length=100)


def current_utc_time():
    return datetime.now(timezone.utc)
