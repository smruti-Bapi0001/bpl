# Nursing Management UI

A patient-monitoring application with a React frontend and a FastAPI backend. The backend provides patient and vital-sign APIs backed by PostgreSQL.

## Requirements

- Node.js and npm
- Python 3.10 or later
- PostgreSQL

## Frontend

From this directory:

```powershell
npm install
npm run dev
```

Vite serves the frontend at [http://localhost:5173](http://localhost:5173). In development, requests under `/api/v1` are proxied to the backend at `http://localhost:8000`.

To create a production build, run `npm run build`. The output is written to `dist/`.

## Backend

Start PostgreSQL and create the database configured in `backend/.env`. The environment file is local-only; use `backend/.env.example` as a template and never commit credentials.

In a PowerShell terminal:

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
uvicorn app.main:app --reload --port 8000
```

Configure the database values in `backend/.env` before starting the API. If `.env` already exists, keep it and update only the values you need; do not overwrite local credentials. Interactive API documentation is available at [http://localhost:8000/api/v1/docs](http://localhost:8000/api/v1/docs), and the health check is at [http://localhost:8000/health](http://localhost:8000/health).

## Project layout

- `src/` - React patient list and monitoring views
- `backend/app/` - FastAPI routes, schemas, database models, and CRUD logic
- `backend/generate_mock_data.py` - Mock patient and vital-sign data generator
