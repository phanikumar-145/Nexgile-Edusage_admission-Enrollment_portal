# Nexgile EduSage

Admission and enrollment management demo with a FastAPI/SQLite backend and two independently runnable frontends (React and Angular). Both frontends call the same backend and use the same database.

## Requirements

- Windows 10/11
- Python 3.12 recommended (Python 3.11+ supported)
- Node.js 20.19+ and npm

## Quick start (Windows)

### One-click startup

Run `start_all.bat` to open the backend and React frontend in separate windows. To use Angular instead, start the backend with `start_backend.bat`, then run `start_angular.bat`.

Run `.\check_services.ps1` in PowerShell to check the backend and React frontend are responding.

### Start services separately

Open terminals from this project directory:

1. Run `start_backend.bat`
2. Run `start_react.bat` for the React UI, or `start_angular.bat` for the Angular UI.

Only one frontend is required. Each frontend connects to the same API and SQLite database.

## Run manually

### Backend

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

The database is created and demo data is inserted on the first backend start.

### React frontend

```powershell
cd react-frontend
npm ci
npm run dev
```

### Angular frontend

```powershell
cd angular-frontend
npm ci
npm start
```

## Local URLs

| Service | Address |
|---|---|
| Backend API | http://127.0.0.1:8000 |
| Interactive API docs | http://127.0.0.1:8000/docs |
| React | http://127.0.0.1:5173 |
| Angular | http://127.0.0.1:4200 |

## Demo accounts

| Role | Email | Password |
|---|---|---|
| Administrator | `admin@nexgile.com` | `admin123` |
| Reviewer | `reviewer@nexgile.com` | `review123` |
| Student | `student@nexgile.com` | `student123` |
| Admission Officer | `officer@nexgile.com` | `officer123` |

These are demo credentials only. Do not reuse them or expose the demo service to a public network.

## Included modules

Dashboard and analytics, applicant CRUD and status updates, programs, document records, reviews, student enrollment, financial aid, communications, events and registration, notifications, and a predefined FAQ chatbot.

## Verification commands

```powershell
cd backend
.\.venv\Scripts\python.exe -m compileall -q app
```

```powershell
cd react-frontend
npm run build
```

```powershell
cd angular-frontend
npm run build
npx tsc --noEmit -p tsconfig.app.json
```

## Important demo limitations

This repository is a demonstration/MVP, not a production-hardened admissions system. Authentication currently uses demo credentials and placeholder tokens; it does not provide production-grade password hashing, signed JWT validation, or role-based API enforcement. Before client production use, implement secure authentication and authorization, move secrets to managed configuration, add database backups/migrations, review privacy and retention requirements, and deploy behind HTTPS with appropriate access controls.
