# Backend

FastAPI REST API backed by SQLAlchemy and a local SQLite database. The database file is `backend/nexgile.db`; tables and sample records are initialized automatically at startup.

## Setup (Windows)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

- API base URL: http://127.0.0.1:8000/api
- Swagger UI: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/api/health

## API areas

- `auth`: demo login, registration, and user lookup
- `dashboard`: live counts, status/program summaries, and recent applications
- `applicants`, `programs`, `documents`, `reviews`, `students`
- `financial-aid`, `communications`, `events`
- `analytics`, `notifications`, `chatbot`

API request/response schemas are in `app/schemas.py`; SQLAlchemy entities are in `app/models.py`; seed data is in `app/seed.py`.

The login implementation is intentionally for local demonstration only. See the root README's production limitations before deploying for a client.
