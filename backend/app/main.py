from datetime import datetime
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func
from sqlalchemy.orm import Session

from app import ai_service
from app.auth import create_access_token, get_current_user, hash_password, verify_password
from app.config import settings
from app.database import Base, engine, get_db
from app.models import AIInsight, Activity, Company, Contact, Deal, Lead, Task, User
from app.schemas import (
    ActivityCreate,
    ActivityOut,
    CompanyCreate,
    CompanyOut,
    ContactCreate,
    ContactOut,
    DealCreate,
    DealOut,
    DealStageUpdate,
    EmailDraftRequest,
    LeadCreate,
    LeadOut,
    LeadUpdate,
    LoginRequest,
    TaskCreate,
    TaskOut,
    TokenResponse,
    UserCreate,
    UserOut,
)
from app.seed import seed_database

app = FastAPI(title="AI CRM Automation Dashboard API", version="1.0.0")

origins = [origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()]
origins.extend(["http://localhost:3000", "http://127.0.0.1:3000"])

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup() -> None:
    Base.metadata.create_all(bind=engine)
    db = next(get_db())
    try:
        seed_database(db)
    finally:
        db.close()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "AI CRM Automation Dashboard API"}


@app.post("/v1/auth/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, db: Session = Depends(get_db)) -> User:
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")
    user = User(
        name=payload.name,
        email=payload.email,
        password_hash=hash_password(payload.password),
        role="sales_rep",
        status="active",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/v1/auth/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return TokenResponse(access_token=create_access_token(user.id))


@app.get("/v1/users/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@app.get("/v1/companies", response_model=list[CompanyOut])
def list_companies(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Company]:
    return db.query(Company).order_by(Company.created_at.desc()).all()


@app.post("/v1/companies", response_model=CompanyOut, status_code=status.HTTP_201_CREATED)
def create_company(
    payload: CompanyCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Company:
    company = Company(**payload.model_dump())
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


@app.get("/v1/contacts", response_model=list[ContactOut])
def list_contacts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Contact]:
    return db.query(Contact).order_by(Contact.created_at.desc()).all()


@app.post("/v1/contacts", response_model=ContactOut, status_code=status.HTTP_201_CREATED)
def create_contact(
    payload: ContactCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Contact:
    contact = Contact(**payload.model_dump())
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact


@app.get("/v1/leads", response_model=list[LeadOut])
def list_leads(
    status_filter: str | None = Query(default=None, alias="status"),
    priority: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Lead]:
    query = db.query(Lead)
    if status_filter:
        query = query.filter(Lead.status == status_filter)
    if priority:
        query = query.filter(Lead.priority == priority)
    return query.order_by(Lead.created_at.desc()).all()


@app.post("/v1/leads", response_model=LeadOut, status_code=status.HTTP_201_CREATED)
def create_lead(
    payload: LeadCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Lead:
    lead = Lead(owner_id=current_user.id, **payload.model_dump())
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return lead


@app.get("/v1/leads/{lead_id}", response_model=LeadOut)
def get_lead(
    lead_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Lead:
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead


@app.patch("/v1/leads/{lead_id}", response_model=LeadOut)
def update_lead(
    lead_id: str,
    payload: LeadUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Lead:
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(lead, key, value)
    db.commit()
    db.refresh(lead)
    return lead


@app.delete("/v1/leads/{lead_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_lead(
    lead_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    db.delete(lead)
    db.commit()


@app.get("/v1/deals", response_model=list[DealOut])
def list_deals(
    stage: str | None = None,
    status_filter: str | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Deal]:
    query = db.query(Deal)
    if stage:
        query = query.filter(Deal.stage == stage)
    if status_filter:
        query = query.filter(Deal.status == status_filter)
    return query.order_by(Deal.created_at.desc()).all()


@app.post("/v1/deals", response_model=DealOut, status_code=status.HTTP_201_CREATED)
def create_deal(
    payload: DealCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Deal:
    deal = Deal(owner_id=current_user.id, **payload.model_dump())
    db.add(deal)
    db.commit()
    db.refresh(deal)
    return deal


@app.patch("/v1/deals/{deal_id}/stage", response_model=DealOut)
def update_deal_stage(
    deal_id: str,
    payload: DealStageUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Deal:
    deal = db.query(Deal).filter(Deal.id == deal_id).first()
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    deal.stage = payload.stage
    if payload.stage == "won":
        deal.status = "won"
        deal.probability = 100
    elif payload.stage == "lost":
        deal.status = "lost"
        deal.probability = 0
    db.commit()
    db.refresh(deal)
    return deal


@app.get("/v1/tasks", response_model=list[TaskOut])
def list_tasks(
    status_filter: str | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Task]:
    query = db.query(Task)
    if status_filter:
        query = query.filter(Task.status == status_filter)
    return query.order_by(Task.created_at.desc()).all()


@app.post("/v1/tasks", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Task:
    task = Task(assigned_to=current_user.id, **payload.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@app.patch("/v1/tasks/{task_id}/complete", response_model=TaskOut)
def complete_task(
    task_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Task:
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    task.status = "completed"
    task.completed_at = datetime.utcnow()
    db.commit()
    db.refresh(task)
    return task


@app.post("/v1/activities", response_model=ActivityOut, status_code=status.HTTP_201_CREATED)
def create_activity(
    payload: ActivityCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Activity:
    data = payload.model_dump()
    if data.get("activity_at") is None:
        data["activity_at"] = datetime.utcnow()
    activity = Activity(created_by=current_user.id, **data)
    db.add(activity)
    db.commit()
    db.refresh(activity)
    return activity


@app.get("/v1/contacts/{contact_id}/activities", response_model=list[ActivityOut])
def list_contact_activities(
    contact_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Activity]:
    return db.query(Activity).filter(Activity.contact_id == contact_id).order_by(Activity.activity_at.desc()).all()


@app.get("/v1/activities", response_model=list[ActivityOut])
def list_activities(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Activity]:
    return db.query(Activity).order_by(Activity.activity_at.desc()).limit(50).all()


@app.post("/v1/ai/leads/{lead_id}/score")
def ai_score_lead(
    lead_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    result = ai_service.score_lead(lead)
    lead.score = result["score"]
    lead.priority = result["priority"]
    insight = AIInsight(
        lead_id=lead.id,
        insight_type="lead_score",
        summary=f"Lead scored {result['score']} with {result['priority']} priority.",
        metadata_json=result,
    )
    db.add(insight)
    db.commit()
    return result


@app.post("/v1/ai/activities/{activity_id}/summarize")
def ai_summarize_activity(
    activity_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    activity = db.query(Activity).filter(Activity.id == activity_id).first()
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
    result = ai_service.summarize_activity(activity)
    insight = AIInsight(
        deal_id=activity.deal_id,
        insight_type="activity_summary",
        summary=result["summary"],
        metadata_json=result,
    )
    db.add(insight)
    db.commit()
    return result


@app.post("/v1/ai/email-drafts")
def ai_email_draft(
    payload: EmailDraftRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, str]:
    lead = None
    if payload.lead_id:
        lead = db.query(Lead).filter(Lead.id == payload.lead_id).first()
    return ai_service.draft_email(lead, payload.purpose, payload.tone, payload.extra_context)


@app.post("/v1/ai/deals/{deal_id}/next-action")
def ai_next_action(
    deal_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    deal = db.query(Deal).filter(Deal.id == deal_id).first()
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    result = ai_service.recommend_next_action(deal)
    insight = AIInsight(
        deal_id=deal.id,
        insight_type="next_action",
        summary=result["recommended_action"],
        metadata_json=result,
    )
    db.add(insight)
    db.commit()
    return result


@app.get("/v1/analytics/dashboard")
def dashboard_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    total_pipeline = db.query(func.coalesce(func.sum(Deal.value), 0)).filter(Deal.status == "open").scalar() or 0
    open_deals = db.query(Deal).filter(Deal.status == "open").count()
    won_deals = db.query(Deal).filter(Deal.status == "won").count()
    total_deals = db.query(Deal).count()
    leads = db.query(Lead).count()
    completed_tasks = db.query(Task).filter(Task.status == "completed").count()
    pending_tasks = db.query(Task).filter(Task.status == "pending").count()
    ai_insights = db.query(AIInsight).count()

    return {
        "total_pipeline_value": float(total_pipeline),
        "open_deals": open_deals,
        "won_deals": won_deals,
        "lead_count": leads,
        "conversion_rate": round(won_deals / total_deals, 2) if total_deals else 0,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "ai_insights_created": ai_insights,
    }


@app.get("/v1/analytics/funnel")
def funnel_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    stages = ["new", "contacted", "qualified", "discovery", "demo", "proposal", "negotiation", "won", "lost"]
    lead_counts = {stage: db.query(Lead).filter(Lead.status == stage).count() for stage in stages[:3]}
    deal_counts = {stage: db.query(Deal).filter(Deal.stage == stage).count() for stage in stages[3:]}
    data = [{"stage": stage, "count": lead_counts.get(stage, deal_counts.get(stage, 0))} for stage in stages]
    return {"stages": data}
