from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    name: str = Field(
        min_length=2,
        max_length=100
    )

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=100
    )

    country: str = Field(
        min_length=2,
        max_length=2
    )


class UserUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    country: str | None = Field(
        default=None,
        min_length=2,
        max_length=2
    )


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    country: str
    role: str
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str


class ActivityResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int | None
    method: str
    endpoint: str
    status_code: int
    response_time_ms: float
    server_id: str
    ip_address: str | None
    created_at: datetime


class SegmentResponse(BaseModel):
    user_id: int
    segment: str
    reason: str
    links: dict[str, Any]