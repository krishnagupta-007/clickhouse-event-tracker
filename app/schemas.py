"""Validated request models for event ingestion."""
from pydantic import BaseModel, Field


class EventCreate(BaseModel):
    event_type: str = Field(min_length=1, max_length=100)
    page: str = Field(min_length=1, max_length=500)
    user_id: str = Field(default="", max_length=100)
