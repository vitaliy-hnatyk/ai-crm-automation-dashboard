import uuid
from datetime import datetime, date

from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, String, Text, JSON
from sqlalchemy.orm import relationship

from app.database import Base


def uuid_str() -> str:
    return str(uuid.uuid4())


class TimestampMixin:
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=uuid_str)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(Text, nullable=False)
    role = Column(String(40), default="sales_rep", nullable=False)
    status = Column(String(40), default="active", nullable=False)

    leads = relationship("Lead", back_populates="owner")
    deals = relationship("Deal", back_populates="owner")
    tasks = relationship("Task", back_populates="assignee")


class Company(Base, TimestampMixin):
    __tablename__ = "companies"

    id = Column(String, primary_key=True, default=uuid_str)
    name = Column(String(180), nullable=False)
    industry = Column(String(120), default="Technology")
    website = Column(String(255), default="")
    size = Column(String(80), default="1-50")
    country = Column(String(80), default="USA")

    contacts = relationship("Contact", back_populates="company")
    deals = relationship("Deal", back_populates="company")


class Contact(Base, TimestampMixin):
    __tablename__ = "contacts"

    id = Column(String, primary_key=True, default=uuid_str)
    company_id = Column(String, ForeignKey("companies.id"), nullable=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(255), index=True, nullable=False)
    phone = Column(String(80), default="")
    title = Column(String(120), default="")

    company = relationship("Company", back_populates="contacts")
    leads = relationship("Lead", back_populates="contact")
    activities = relationship("Activity", back_populates="contact")


class Lead(Base, TimestampMixin):
    __tablename__ = "leads"

    id = Column(String, primary_key=True, default=uuid_str)
    owner_id = Column(String, ForeignKey("users.id"), nullable=False)
    contact_id = Column(String, ForeignKey("contacts.id"), nullable=True)
    source = Column(String(100), default="Website")
    status = Column(String(80), default="new", index=True)
    score = Column(Integer, default=50, index=True)
    priority = Column(String(40), default="medium")
    notes = Column(Text, default="")
    last_contacted_at = Column(DateTime, nullable=True)

    owner = relationship("User", back_populates="leads")
    contact = relationship("Contact", back_populates="leads")
    deals = relationship("Deal", back_populates="lead")
    tasks = relationship("Task", back_populates="lead")
    ai_insights = relationship("AIInsight", back_populates="lead")


class Deal(Base, TimestampMixin):
    __tablename__ = "deals"

    id = Column(String, primary_key=True, default=uuid_str)
    owner_id = Column(String, ForeignKey("users.id"), nullable=False)
    company_id = Column(String, ForeignKey("companies.id"), nullable=True)
    lead_id = Column(String, ForeignKey("leads.id"), nullable=True)
    name = Column(String(180), nullable=False)
    stage = Column(String(80), default="discovery", index=True)
    value = Column(Float, default=0.0)
    probability = Column(Integer, default=20)
    expected_close_date = Column(Date, nullable=True)
    status = Column(String(60), default="open", index=True)

    owner = relationship("User", back_populates="deals")
    company = relationship("Company", back_populates="deals")
    lead = relationship("Lead", back_populates="deals")
    tasks = relationship("Task", back_populates="deal")
    activities = relationship("Activity", back_populates="deal")
    ai_insights = relationship("AIInsight", back_populates="deal")


class Task(Base, TimestampMixin):
    __tablename__ = "tasks"

    id = Column(String, primary_key=True, default=uuid_str)
    assigned_to = Column(String, ForeignKey("users.id"), nullable=False)
    lead_id = Column(String, ForeignKey("leads.id"), nullable=True)
    deal_id = Column(String, ForeignKey("deals.id"), nullable=True)
    title = Column(String(180), nullable=False)
    description = Column(Text, default="")
    priority = Column(String(40), default="medium")
    status = Column(String(40), default="pending", index=True)
    due_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    assignee = relationship("User", back_populates="tasks")
    lead = relationship("Lead", back_populates="tasks")
    deal = relationship("Deal", back_populates="tasks")


class Activity(Base):
    __tablename__ = "activities"

    id = Column(String, primary_key=True, default=uuid_str)
    created_by = Column(String, ForeignKey("users.id"), nullable=False)
    contact_id = Column(String, ForeignKey("contacts.id"), nullable=True)
    deal_id = Column(String, ForeignKey("deals.id"), nullable=True)
    type = Column(String(60), default="note")
    subject = Column(String(180), nullable=False)
    body = Column(Text, default="")
    activity_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    contact = relationship("Contact", back_populates="activities")
    deal = relationship("Deal", back_populates="activities")


class AIInsight(Base):
    __tablename__ = "ai_insights"

    id = Column(String, primary_key=True, default=uuid_str)
    lead_id = Column(String, ForeignKey("leads.id"), nullable=True)
    deal_id = Column(String, ForeignKey("deals.id"), nullable=True)
    insight_type = Column(String(80), nullable=False)
    summary = Column(Text, default="")
    metadata_json = Column("metadata", JSON, default={})
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    lead = relationship("Lead", back_populates="ai_insights")
    deal = relationship("Deal", back_populates="ai_insights")
