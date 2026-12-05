# AI Voice Calling Agent – Backend

FastAPI backend for the AI-Based Autonomous Voice Calling Agent project.

---

## Table of Contents

1. [Folder Structure](#folder-structure)
2. [Setup](#setup)
3. [Running the Server](#running-the-server)
4. [Running Tests](#running-tests)
5. [API Endpoints](#api-endpoints)
6. [Database Schema](#database-schema)
7. [Integration Contracts](#integration-contracts)
8. [Environment Variables](#environment-variables)
9. [GitHub Workflow](#github-workflow)

---

## Folder Structure

```
backend/
├── main.py               # FastAPI app, middleware, router registration
├── config.py             # Settings from environment variables
├── database.py           # SQLAlchemy engine, session, Base, init_db()
├── pytest.ini            # Pytest configuration
├── requirements.txt
├── .env.example          # Template – copy to .env and fill in values
│
├── models/               # SQLAlchemy ORM models
│   ├── customer.py
│   ├── campaign.py
│   ├── call_log.py
│   └── callback.py
│
├── schemas/              # Pydantic request/response schemas
│   ├── customer.py
│   ├── campaign.py
│   ├── call_log.py
│   ├── callback.py
│   └── common.py
│
├── services/             # Business logic (no FastAPI deps)
│   ├── customer_service.py
│   ├── campaign_service.py
│   ├── call_service.py
│   └── callback_service.py
│
├── routes/               # FastAPI routers
│   ├── customers.py
│   ├── campaigns.py
│   ├── calls.py
│   └── callbacks.py
│
└── tests/
    ├── conftest.py        # Shared fixtures, in-memory test DB
    ├── test_customers.py
    ├── test_campaigns.py
    ├── test_calls.py
    ├── test_callbacks.py
    └── test_health.py
```

---

## Setup

### 1. Create and activate a virtual environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
pip install "pydantic[email]"   # required for EmailStr validation
```

### 3. Configure environment

```powershell
Copy-Item .env.example .env
# Edit .env with your values
```

---

## Running the Server

```powershell
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

| URL | Description |
|---|---|
| http://localhost:8000 | **Interactive Dashboard** |
| http://localhost:8000/docs | Swagger UI (interactive API docs) |
| http://localhost:8000/redoc | ReDoc documentation |
| http://localhost:8000/openapi.json | Raw OpenAPI schema |
| http://localhost:8000/health | Health check |

---

## Running Tests

```powershell
cd backend
python -m pytest -v
```

With coverage report:

```powershell
python -m pytest -v --cov=. --cov-report=term-missing
```

Run a single test file:

```powershell
python -m pytest tests/test_customers.py -v
```

---

## API Endpoints

### Customers

| Method | Path | Description |
|---|---|---|
| `POST` | `/customers/upload` | Upload customer CSV |
| `POST` | `/customers` | Create single customer |
| `GET` | `/customers` | List/search customers |
| `GET` | `/customers/{id}` | Get customer by ID |
| `PUT` | `/customers/{id}` | Update customer |
| `DELETE` | `/customers/{id}` | Delete customer |

**CSV Upload format:**

```
name,phone_number,email,language_preference,consent_status,notes
Rahul Sharma,+919876543210,rahul@example.com,hi,given,
Priya Patel,+917654321098,,en,pending,
```

Required columns: `name`, `phone_number`
Optional columns: `email`, `language_preference`, `consent_status`, `notes`

---

### Campaigns

| Method | Path | Description |
|---|---|---|
| `POST` | `/campaigns` | Create campaign |
| `GET` | `/campaigns` | List campaigns |
| `GET` | `/campaigns/{id}` | Get campaign by ID |
| `PUT` | `/campaigns/{id}` | Update campaign |
| `DELETE` | `/campaigns/{id}` | Delete campaign |
| `POST` | `/campaigns/{id}/start` | Activate campaign |
| `POST` | `/campaigns/{id}/stop` | Pause campaign |
| `POST` | `/campaigns/{id}/enqueue` | Queue calls for all consenting customers |
| `POST` | `/campaigns/{id}/retry` | Re-queue failed/no-answer calls |

**Campaign status flow:** `draft` → `active` → `paused` → `completed`

---

### Calls

| Method | Path | Description |
|---|---|---|
| `GET` | `/calls` | List call logs |
| `GET` | `/calls/{id}` | Get call log by ID |
| `POST` | `/calls/{id}/initiate` | Initiate a queued call |
| `POST` | `/calls/{id}/ai-result` | Push AI engine analysis result |
| `POST` | `/calls/voice-callback` | Voice engine webhook |

---

### Callbacks

| Method | Path | Description |
|---|---|---|
| `POST` | `/callbacks` | Schedule a callback |
| `GET` | `/callbacks` | List callbacks |
| `GET` | `/callbacks/{id}` | Get callback by ID |
| `PUT` | `/callbacks/{id}` | Update callback |
| `DELETE` | `/callbacks/{id}` | Delete callback |

---

### Analytics & Health

| Method | Path | Description |
|---|---|---|
| `GET` | `/analytics` | Aggregated call stats |
| `GET` | `/health` | Health check |

---

## Database Schema

```
customers
  id, name, phone_number (unique), email, language_preference,
  consent_status, is_active, notes, created_at, updated_at

campaigns
  id, name, product_name, product_description, price, benefits,
  target_audience, pitch_script, language, status, created_at, updated_at

call_logs
  id, customer_id (FK), campaign_id (FK), call_status,
  call_duration_seconds, retry_count, transcript, intent, sentiment,
  final_outcome, outcome_notes, external_call_id,
  scheduled_at, started_at, ended_at, created_at

callbacks
  id, customer_id (FK), campaign_id (FK), call_log_id (FK nullable),
  scheduled_at, status, notes, reason, created_at, updated_at
```

---

## Integration Contracts

### AI Engine

After analysing a completed call, the AI engine must POST to:

```
POST /calls/{id}/ai-result
Content-Type: application/json

{
  "transcript": "Full call transcript...",
  "intent": "interested" | "not_interested" | ...,
  "sentiment": "positive" | "neutral" | "negative" | "unknown",
  "final_outcome": "interested" | "not_interested" | "callback_requested" | ...,
  "outcome_notes": "Optional notes"
}
```

### Voice Engine

When a call ends, the voice engine must POST to:

```
POST /calls/voice-callback
Content-Type: application/json

{
  "external_call_id": "<uuid from our system>",
  "call_status": "completed" | "failed" | "no_answer" | "busy",
  "call_duration_seconds": 42.5,
  "started_at": "2025-01-01T10:00:00Z",
  "ended_at": "2025-01-01T10:00:42Z",
  "raw_transcript": "Optional raw transcript"
}
```

We call the voice engine at:
```
POST {VOICE_ENGINE_BASE_URL}/calls
{
  "external_call_id": "<uuid>",
  "phone_number": "+91XXXXXXXXXX",
  "language": "en",
  "pitch_script": "...",
  "callback_url": "{our_base_url}/calls/voice-callback"
}
```

### Frontend

All public endpoints are CORS-enabled for the origins listed in `ALLOWED_ORIGINS`.
Interactive dashboard available at `/` and full API docs at `/docs`.

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./voice_calling.db` | SQLAlchemy DB URL |
| `MOCK_CALLS` | `true` | Simulate calls without real telephony |
| `ALLOWED_ORIGINS` | `http://localhost:3000,...` | Frontend CORS origins |
| `AI_ENGINE_BASE_URL` | `http://localhost:8001` | AI engine URL |
| `VOICE_ENGINE_BASE_URL` | `http://localhost:8002` | Voice engine URL |
| `MAX_RETRY_ATTEMPTS` | `3` | Max retries for failed calls |
| `MAX_CONCURRENT_CALLS` | `5` | Concurrent call limit |

> **Never commit `.env` to version control.** Only `.env.example` is committed.

---

## GitHub Workflow

```powershell
# First time
git init
git remote add origin <your-repo-url>

# Daily workflow
git add .
git commit -m "feat: add customer CSV upload and campaign management"
git push origin main

# Recommended branch strategy
git checkout -b feature/your-feature-name
# ... make changes ...
git add .
git commit -m "feat(customers): add consent validation"
git push origin feature/your-feature-name
# Open a pull request on GitHub
```

**Commit message convention:**

| Prefix | Use for |
|---|---|
| `feat:` | New feature |
| `fix:` | Bug fix |
| `docs:` | Documentation only |
| `test:` | Tests only |
| `refactor:` | Code change without feature/fix |

---

## Mock Calls

With `MOCK_CALLS=true` (the default), calling `POST /calls/{id}/initiate` immediately completes the call with synthetic data — no real phone call is made.

**A real call will never be placed** unless:
1. `MOCK_CALLS=false`
2. `VOICE_ENGINE_BASE_URL` and `VOICE_ENGINE_API_KEY` are configured
3. The customer's `consent_status` is `given`

All three conditions must be true simultaneously.
