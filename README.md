# AI CRM Automation Dashboard

A working full-stack project scaffold for an **AI-powered CRM Automation Dashboard**. It includes a React frontend, FastAPI backend, PostgreSQL database, Redis service, Docker setup, database schema, API documentation, deployment notes, and business value explanation.

The project is designed as a portfolio-ready MVP or startup prototype. It runs locally with Docker Compose and includes mock AI automation so the app works even without an external AI API key.

---

## Table of Contents

1. [Project Summary](#project-summary)
2. [Features](#features)
3. [Architecture Diagram](#architecture-diagram)
4. [Tech Stack](#tech-stack)
5. [Project Structure](#project-structure)
6. [Database Schema](#database-schema)
7. [API Documentation](#api-documentation)
8. [Docker Setup](#docker-setup)
9. [Local Development Without Docker](#local-development-without-docker)
10. [AI Automation Design](#ai-automation-design)
11. [Deployment Notes](#deployment-notes)
12. [Security Notes](#security-notes)
13. [Business Value](#business-value)
14. [MVP Roadmap](#mvp-roadmap)
15. [Troubleshooting](#troubleshooting)

---

## Project Summary

The **AI CRM Automation Dashboard** helps sales and support teams manage leads, deals, contacts, activities, and tasks while using AI-style automation to reduce repetitive CRM work.

Core use cases:

- Track leads, contacts, companies, deals, tasks, and customer activities.
- Score leads automatically.
- Summarize customer notes and activities.
- Recommend next actions for deals.
- Draft follow-up emails.
- View dashboard analytics and sales funnel data.

Default demo login:

```txt
Email: admin@example.com
Password: admin123
```

---

## Features

### CRM Features

- User registration and login
- JWT-based authentication
- Lead management
- Company and contact management
- Deal pipeline tracking
- Task management
- Activity logging
- Sales dashboard analytics
- Sales funnel reporting

### AI Automation Features

- AI-style lead scoring
- Activity summarization
- Customer sentiment detection
- Next-action recommendations
- Email draft generation
- AI insight storage

### DevOps Features

- Dockerized frontend and backend
- PostgreSQL service
- Redis service
- Environment variable configuration
- API health check
- Auto-created database tables on startup
- Seeded demo data

---

## Architecture Diagram

```mermaid
graph TD
    A[User Browser] --> B[React CRM Dashboard]
    B --> C[FastAPI Backend]

    C --> D[Auth Module]
    C --> E[CRM Module]
    C --> F[AI Automation Module]
    C --> G[Analytics Module]

    D --> H[(PostgreSQL Database)]
    E --> H
    F --> H
    G --> H

    C --> I[Redis Cache / Queue Placeholder]
    F --> J[Optional External AI Provider]

    K[Docker Compose] --> B
    K --> C
    K --> H
    K --> I
```

### Architecture Explanation

The frontend is a React dashboard served by Vite. It communicates with the backend through REST API calls.

The backend is a FastAPI service that handles authentication, CRM data, analytics, and AI automation logic. PostgreSQL stores application data. Redis is included for future background job queues, caching, and async automation workflows.

The AI service currently uses deterministic mock logic so the project works immediately. It can be replaced with calls to an external AI model provider.

---

## Tech Stack

### Frontend

| Tool | Purpose |
|---|---|
| React | Interactive CRM dashboard UI |
| TypeScript | Safer frontend code |
| Vite | Fast frontend development server |
| CSS | Custom dashboard styling |

### Backend

| Tool | Purpose |
|---|---|
| FastAPI | REST API framework |
| SQLAlchemy | ORM and database access |
| Pydantic | Request and response validation |
| python-jose | JWT token handling |
| passlib | Password hashing |
| Uvicorn | ASGI server |

### Database and Infrastructure

| Tool | Purpose |
|---|---|
| PostgreSQL | Main CRM database |
| Redis | Queue/cache service placeholder |
| Docker | Containerization |
| Docker Compose | Local multi-service orchestration |

---

## Project Structure

```txt
ai-crm-automation-dashboard/
  README.md
  .env.example
  docker-compose.yml
  backend/
    Dockerfile
    requirements.txt
    app/
      __init__.py
      ai_service.py
      auth.py
      config.py
      database.py
      main.py
      models.py
      schemas.py
      seed.py
  frontend/
    Dockerfile
    package.json
    index.html
    tsconfig.json
    vite.config.ts
    src/
      App.tsx
      api.ts
      main.tsx
      styles.css
```

---

## Database Schema

### Entity Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ LEADS : owns
    USERS ||--o{ DEALS : owns
    USERS ||--o{ TASKS : assigned_to
    USERS ||--o{ ACTIVITIES : creates

    COMPANIES ||--o{ CONTACTS : has
    COMPANIES ||--o{ DEALS : has
    CONTACTS ||--o{ LEADS : represents
    CONTACTS ||--o{ ACTIVITIES : has
    LEADS ||--o{ DEALS : converts_to
    LEADS ||--o{ TASKS : has
    LEADS ||--o{ AI_INSIGHTS : receives
    DEALS ||--o{ TASKS : has
    DEALS ||--o{ ACTIVITIES : has
    DEALS ||--o{ AI_INSIGHTS : receives

    USERS {
        string id PK
        string name
        string email
        string password_hash
        string role
        string status
        datetime created_at
        datetime updated_at
    }

    COMPANIES {
        string id PK
        string name
        string industry
        string website
        string size
        string country
        datetime created_at
        datetime updated_at
    }

    CONTACTS {
        string id PK
        string company_id FK
        string first_name
        string last_name
        string email
        string phone
        string title
        datetime created_at
        datetime updated_at
    }

    LEADS {
        string id PK
        string owner_id FK
        string contact_id FK
        string source
        string status
        int score
        string priority
        text notes
        datetime last_contacted_at
        datetime created_at
        datetime updated_at
    }

    DEALS {
        string id PK
        string owner_id FK
        string company_id FK
        string lead_id FK
        string name
        string stage
        float value
        int probability
        date expected_close_date
        string status
        datetime created_at
        datetime updated_at
    }

    TASKS {
        string id PK
        string assigned_to FK
        string lead_id FK
        string deal_id FK
        string title
        text description
        string priority
        string status
        datetime due_at
        datetime completed_at
        datetime created_at
        datetime updated_at
    }

    ACTIVITIES {
        string id PK
        string created_by FK
        string contact_id FK
        string deal_id FK
        string type
        string subject
        text body
        datetime activity_at
        datetime created_at
    }

    AI_INSIGHTS {
        string id PK
        string lead_id FK
        string deal_id FK
        string insight_type
        text summary
        json metadata
        datetime created_at
    }
```

### Tables Included

- `users`
- `companies`
- `contacts`
- `leads`
- `deals`
- `tasks`
- `activities`
- `ai_insights`

Tables are automatically created when the backend starts.

---

## API Documentation

After starting the backend, open:

```txt
http://localhost:8000/docs
```

FastAPI automatically provides interactive Swagger documentation.

Base API URL:

```txt
http://localhost:8000/v1
```

### Health Check

```http
GET /health
```

Response:

```json
{
  "status": "ok",
  "service": "AI CRM Automation Dashboard API"
}
```

---

### Auth Endpoints

#### Register

```http
POST /v1/auth/register
```

Request:

```json
{
  "name": "Sales User",
  "email": "sales@example.com",
  "password": "password123"
}
```

#### Login

```http
POST /v1/auth/login
```

Request:

```json
{
  "email": "admin@example.com",
  "password": "admin123"
}
```

Response:

```json
{
  "access_token": "jwt_token_here",
  "token_type": "bearer"
}
```

---

### Lead Endpoints

```http
GET /v1/leads
POST /v1/leads
GET /v1/leads/{lead_id}
PATCH /v1/leads/{lead_id}
DELETE /v1/leads/{lead_id}
```

Create lead request:

```json
{
  "contact_id": "optional_contact_id",
  "source": "Website",
  "status": "new",
  "priority": "medium",
  "notes": "Interested in CRM automation."
}
```

---

### Deal Endpoints

```http
GET /v1/deals
POST /v1/deals
PATCH /v1/deals/{deal_id}/stage
```

Create deal request:

```json
{
  "company_id": "company_id",
  "lead_id": "lead_id",
  "name": "Automation Package",
  "stage": "discovery",
  "value": 12000,
  "probability": 40,
  "expected_close_date": "2026-06-30"
}
```

---

### Task Endpoints

```http
GET /v1/tasks
POST /v1/tasks
PATCH /v1/tasks/{task_id}/complete
```

Create task request:

```json
{
  "lead_id": "optional_lead_id",
  "deal_id": "optional_deal_id",
  "title": "Follow up with customer",
  "description": "Send pricing details.",
  "priority": "high",
  "due_at": "2026-05-15T15:00:00"
}
```

---

### Activity Endpoints

```http
POST /v1/activities
GET /v1/contacts/{contact_id}/activities
```

Create activity request:

```json
{
  "contact_id": "contact_id",
  "deal_id": "optional_deal_id",
  "type": "call",
  "subject": "Discovery call",
  "body": "Customer is interested and asked for pricing.",
  "activity_at": "2026-05-12T16:00:00"
}
```

---

### AI Endpoints

```http
POST /v1/ai/leads/{lead_id}/score
POST /v1/ai/activities/{activity_id}/summarize
POST /v1/ai/email-drafts
POST /v1/ai/deals/{deal_id}/next-action
```

Email draft request:

```json
{
  "lead_id": "lead_id",
  "purpose": "follow_up_after_demo",
  "tone": "professional",
  "extra_context": "Mention pricing and automation workflows."
}
```

---

### Analytics Endpoints

```http
GET /v1/analytics/dashboard
GET /v1/analytics/funnel
```

---

## Docker Setup

### 1. Copy environment file

```bash
cp .env.example .env
```

### 2. Start all services

```bash
docker compose up --build
```

### 3. Open the app

Frontend:

```txt
http://localhost:5173
```

Backend API:

```txt
http://localhost:8000
```

Swagger API docs:

```txt
http://localhost:8000/docs
```

### 4. Stop all services

```bash
docker compose down
```

### 5. Reset database completely

```bash
docker compose down -v
```

Then restart:

```bash
docker compose up --build
```

---

## Local Development Without Docker

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Without Docker, the backend uses a local SQLite database by default.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open:

```txt
http://localhost:5173
```

---

## AI Automation Design

The current implementation uses mock AI logic so the project works immediately.

### Lead Scoring

Scoring considers:

- Lead source
- Lead notes
- Status
- Keyword signals such as pricing, demo, urgent, budget, and automation

Example output:

```json
{
  "lead_id": "abc123",
  "score": 86,
  "priority": "high",
  "reasons": [
    "Strong interest keywords detected",
    "High-intent source",
    "Lead is still active"
  ]
}
```

### Activity Summary

The summarizer extracts a short summary, detects simple sentiment, and suggests next actions.

### Email Drafting

The email draft endpoint generates a subject and body using lead context, purpose, tone, and extra details.

### Replacing Mock AI With a Real Provider

Update `backend/app/ai_service.py` and replace the mock functions with external model calls.

Recommended pattern:

1. Validate and sanitize CRM input.
2. Build a short structured prompt.
3. Call the model provider.
4. Parse JSON output.
5. Store the output in `ai_insights`.
6. Return the result to the frontend.

---

## Deployment Notes

### Recommended Production Architecture

```mermaid
graph TD
    A[Client Browser] --> B[CDN / Static Hosting]
    B --> C[Frontend App]
    C --> D[API Load Balancer]
    D --> E[Backend API Containers]
    E --> F[(Managed PostgreSQL)]
    E --> G[(Managed Redis)]
    E --> H[AI Provider]
    G --> I[Worker Containers]
    I --> H
    I --> F
    E --> J[Monitoring and Logs]
```

### Production Steps

1. Create production environment variables.
2. Provision managed PostgreSQL.
3. Provision managed Redis.
4. Build backend image.
5. Build frontend image.
6. Run database migrations or table initialization.
7. Deploy backend container.
8. Deploy frontend static app or container.
9. Configure HTTPS and domain routing.
10. Set up monitoring and error tracking.
11. Run smoke tests.

### Suggested Hosts

- Render
- Railway
- Fly.io
- DigitalOcean App Platform
- AWS ECS
- Google Cloud Run
- Azure Container Apps

### Production Environment Variables

```env
DATABASE_URL=postgresql://user:password@host:5432/crm_db
REDIS_URL=redis://redis-host:6379/0
JWT_SECRET=replace_with_long_random_secret
ACCESS_TOKEN_EXPIRE_MINUTES=1440
AI_API_KEY=optional_external_ai_key
AI_MODEL=optional_model_name
VITE_API_URL=https://api.your-domain.com
```

---

## Security Notes

This project is a working MVP scaffold. Before production use:

- Replace demo secrets.
- Use a strong `JWT_SECRET`.
- Enforce HTTPS.
- Use managed secret storage.
- Add refresh tokens if needed.
- Add role-based access checks per endpoint.
- Add request rate limiting.
- Add audit logs for sensitive actions.
- Validate uploaded files if file uploads are added.
- Encrypt sensitive customer data if required.
- Use database migrations instead of automatic table creation.
- Restrict CORS origins in production.

---

## Business Value

### For Sales Teams

- Faster lead follow-up
- Less manual CRM work
- Better lead prioritization
- Cleaner customer history
- Improved task discipline

### For Managers

- Better pipeline visibility
- Easier forecasting
- Faster identification of stalled deals
- Better team performance tracking
- More consistent sales processes

### For Customers

- Faster responses
- More personalized communication
- Fewer missed follow-ups
- Better support and sales experience

### For the Business

- Higher revenue efficiency
- Better CRM data quality
- Reduced customer acquisition friction
- Improved sales conversion opportunities
- Scalable AI-assisted sales operations

---

## MVP Roadmap

### Phase 1: Current Version

- Authentication
- CRM entities
- Dashboard analytics
- Mock AI automation
- Docker setup

### Phase 2: Production CRM

- Database migrations with Alembic
- Role-based permissions
- Advanced filtering and search
- Team management
- Export reports

### Phase 3: Advanced AI

- Real AI provider integration
- Email inbox integration
- Calendar integration
- AI workflow builder
- Semantic search over CRM history
- Automated follow-up scheduling

### Phase 4: SaaS Features

- Multi-tenant organizations
- Billing
- Usage limits
- Admin audit logs
- Webhooks
- Third-party CRM integrations

---

## Troubleshooting

### Backend container cannot connect to database

Run:

```bash
docker compose logs postgres
```

Then restart:

```bash
docker compose restart backend
```

### Frontend cannot reach backend

Check that the backend is running:

```txt
http://localhost:8000/health
```

Confirm frontend environment variable:

```env
VITE_API_URL=http://localhost:8000
```

### Login does not work

Use the seeded demo account:

```txt
admin@example.com
admin123
```

Or register a new user from the login screen.

### Reset all data

```bash
docker compose down -v
docker compose up --build
```

---

## Final Notes

This project gives you a complete working base for an AI CRM Automation Dashboard. You can use it as:

- A school or portfolio project
- A startup MVP
- A business automation prototype
- A foundation for a SaaS CRM product
