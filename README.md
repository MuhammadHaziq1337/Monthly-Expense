# Budget Tracker API

Production-ready FastAPI backend for personal finance tracking.

## Tech Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL via Supabase
- **Authentication**: Supabase Auth (JWT)
- **Validation**: Pydantic v2

## Project Structure

```
budget-tracker-api/
├── app/
│   ├── api/              # Route handlers
│   │   ├── analytics.py
│   │   ├── budgets.py
│   │   ├── categories.py
│   │   ├── profile.py
│   │   └── transactions.py
│   ├── core/             # Config, auth, database
│   │   ├── auth.py
│   │   ├── config.py
│   │   ├── database.py
│   │   └── exceptions.py
│   ├── schemas/          # Pydantic models
│   ├── services/         # Business logic
│   └── main.py           # App entry point
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Setup

### 1. Clone and Install

```bash
cd budget-tracker-api
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env`:

```
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
SUPABASE_SERVICE_KEY=your-service-role-key
JWT_SECRET=your-jwt-secret-from-supabase
ENVIRONMENT=development
```

Get these values from: Supabase Dashboard > Settings > API

### 3. Run Database Migrations

Execute the SQL schema in Supabase SQL Editor (see `budget_tracker_schema_v2.sql`).

### 4. Start Development Server

```bash
uvicorn app.main:app --reload
```

API available at: http://localhost:8000
Docs available at: http://localhost:8000/docs


The schema and API are designed to support future LLM integration:

1. Transaction descriptions stored for context
2. Category patterns available for analysis
3. Historical data accessible via trends endpoint
4. Clean data structure for RAG implementation
