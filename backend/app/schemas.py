from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(min_length=6)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: str
    name: str
    email: EmailStr
    role: str
    status: str

    class Config:
        from_attributes = True


class CompanyCreate(BaseModel):
    name: str
    industry: str = "Technology"
    website: str = ""
    size: str = "1-50"
    country: str = "USA"


class CompanyOut(CompanyCreate):
    id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ContactCreate(BaseModel):
    company_id: str | None = None
    first_name: str
    last_name: str
    email: EmailStr
    phone: str = ""
    title: str = ""


class ContactOut(ContactCreate):
    id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class LeadCreate(BaseModel):
    contact_id: str | None = None
    source: str = "Website"
    status: str = "new"
    priority: str = "medium"
    notes: str = ""


class LeadUpdate(BaseModel):
    contact_id: str | None = None
    source: str | None = None
    status: str | None = None
    priority: str | None = None
    score: int | None = None
    notes: str | None = None
    last_contacted_at: datetime | None = None


class LeadOut(BaseModel):
    id: str
    owner_id: str
    contact_id: str | None
    source: str
    status: str
    score: int
    priority: str
    notes: str
    last_contacted_at: datetime | None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DealCreate(BaseModel):
    company_id: str | None = None
    lead_id: str | None = None
    name: str
    stage: str = "discovery"
    value: float = 0.0
    probability: int = 20
    expected_close_date: date | None = None


class DealOut(BaseModel):
    id: str
    owner_id: str
    company_id: str | None
    lead_id: str | None
    name: str
    stage: str
    value: float
    probability: int
    expected_close_date: date | None
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DealStageUpdate(BaseModel):
    stage: str


class TaskCreate(BaseModel):
    lead_id: str | None = None
    deal_id: str | None = None
    title: str
    description: str = ""
    priority: str = "medium"
    due_at: datetime | None = None


class TaskOut(BaseModel):
    id: str
    assigned_to: str
    lead_id: str | None
    deal_id: str | None
    title: str
    description: str
    priority: str
    status: str
    due_at: datetime | None
    completed_at: datetime | None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ActivityCreate(BaseModel):
    contact_id: str | None = None
    deal_id: str | None = None
    type: str = "note"
    subject: str
    body: str = ""
    activity_at: datetime | None = None


class ActivityOut(BaseModel):
    id: str
    created_by: str
    contact_id: str | None
    deal_id: str | None
    type: str
    subject: str
    body: str
    activity_at: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class EmailDraftRequest(BaseModel):
    lead_id: str | None = None
    purpose: str = "follow_up"
    tone: str = "professional"
    extra_context: str = ""


class AIInsightOut(BaseModel):
    id: str
    lead_id: str | None
    deal_id: str | None
    insight_type: str
    summary: str
    metadata_json: dict[str, Any]
    created_at: datetime

    class Config:
        from_attributes = True
