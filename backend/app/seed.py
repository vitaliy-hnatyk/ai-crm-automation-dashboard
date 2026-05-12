from datetime import date, datetime, timedelta

from sqlalchemy.orm import Session

from app.auth import hash_password
from app.models import Activity, Company, Contact, Deal, Lead, Task, User


def seed_database(db: Session) -> None:
    existing = db.query(User).filter(User.email == "admin@example.com").first()
    if existing:
        return

    admin = User(
        name="Demo Admin",
        email="admin@example.com",
        password_hash=hash_password("admin123"),
        role="admin",
        status="active",
    )
    db.add(admin)
    db.flush()

    company = Company(
        name="Acme Automation Co",
        industry="SaaS",
        website="https://example.com",
        size="51-200",
        country="USA",
    )
    db.add(company)
    db.flush()

    contact = Contact(
        company_id=company.id,
        first_name="Maria",
        last_name="Chen",
        email="maria.chen@example.com",
        phone="+1 555 0100",
        title="Head of Sales",
    )
    db.add(contact)
    db.flush()

    lead = Lead(
        owner_id=admin.id,
        contact_id=contact.id,
        source="Website",
        status="qualified",
        score=82,
        priority="high",
        notes="Interested in CRM automation, pricing, demo, and follow-up workflows.",
        last_contacted_at=datetime.utcnow() - timedelta(days=1),
    )
    db.add(lead)
    db.flush()

    deal = Deal(
        owner_id=admin.id,
        company_id=company.id,
        lead_id=lead.id,
        name="AI CRM Automation Package",
        stage="proposal",
        value=18000,
        probability=65,
        expected_close_date=date.today() + timedelta(days=30),
        status="open",
    )
    db.add(deal)
    db.flush()

    task = Task(
        assigned_to=admin.id,
        lead_id=lead.id,
        deal_id=deal.id,
        title="Send proposal follow-up",
        description="Share pricing details and schedule final decision call.",
        priority="high",
        status="pending",
        due_at=datetime.utcnow() + timedelta(days=2),
    )
    db.add(task)

    activity = Activity(
        created_by=admin.id,
        contact_id=contact.id,
        deal_id=deal.id,
        type="call",
        subject="Discovery call",
        body="Customer is interested in automating CRM follow-ups and asked for pricing and a demo recap.",
        activity_at=datetime.utcnow() - timedelta(hours=4),
    )
    db.add(activity)

    db.commit()
