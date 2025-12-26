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

## API Endpoints

### Profile

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/profile` | Get user profile |
| PATCH | `/api/v1/profile` | Update profile |

### Categories

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/categories` | List all categories |
| GET | `/api/v1/categories/{id}` | Get single category |
| POST | `/api/v1/categories` | Create custom category |
| PATCH | `/api/v1/categories/{id}` | Update category |
| DELETE | `/api/v1/categories/{id}` | Soft delete category |

### Transactions

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/transactions` | List transactions (paginated) |
| GET | `/api/v1/transactions/{id}` | Get single transaction |
| POST | `/api/v1/transactions` | Create transaction |
| PATCH | `/api/v1/transactions/{id}` | Update transaction |
| DELETE | `/api/v1/transactions/{id}` | Delete transaction |

Query params: `page`, `page_size`, `category_id`, `type`, `start_date`, `end_date`, `min_amount`, `max_amount`

### Budgets

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/budgets` | List budgets for month |
| GET | `/api/v1/budgets/vs-actual` | Budget vs actual spending |
| POST | `/api/v1/budgets` | Create/update budget |
| PATCH | `/api/v1/budgets/{id}` | Update budget amount |
| DELETE | `/api/v1/budgets/{id}` | Delete budget |
| POST | `/api/v1/budgets/copy` | Copy budgets to new month |

### Analytics

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/analytics/dashboard` | Dashboard summary |
| GET | `/api/v1/analytics/summary` | Monthly income/expense summary |
| GET | `/api/v1/analytics/breakdown` | Category breakdown (pie chart) |
| GET | `/api/v1/analytics/trends` | Spending trends (line chart) |
| GET | `/api/v1/analytics/overspent` | Overspent categories |

## Authentication

All endpoints except `/health` require a valid Supabase JWT token.

```bash
curl -H "Authorization: Bearer YOUR_SUPABASE_ACCESS_TOKEN" \
  http://localhost:8000/api/v1/profile
```

## Production Deployment

### Docker

```bash
docker build -t budget-tracker-api .
docker run -p 8000:8000 --env-file .env budget-tracker-api
```

### Environment Variables

Set `ENVIRONMENT=production` to:
- Disable Swagger docs
- Set appropriate log levels

## Future: AI Integration

The schema and API are designed to support future LLM integration:

1. Transaction descriptions stored for context
2. Category patterns available for analysis
3. Historical data accessible via trends endpoint
4. Clean data structure for RAG implementation
