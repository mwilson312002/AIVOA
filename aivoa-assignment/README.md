# AIVOA Complaint Management

Single setup guide for the full project.

## Project structure
- Backend: FastAPI + SQLAlchemy + LangGraph
- Frontend: React + Vite + Redux Toolkit

## Prerequisites
- Node.js 18+
- Python 3.11+ (tested in local virtual environment)

## Backend setup and run
Run all commands from [Backend](Backend).

```powershell
cd Backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

Backend URLs:
- API root: `http://127.0.0.1:8000`
- Docs: `http://127.0.0.1:8000/docs`
- Health: `http://127.0.0.1:8000/health`

## Frontend setup and run
Run all commands from [Frontend](Frontend).

```powershell
cd Frontend
npm install
npm run dev
```

Frontend URL:
- App: `http://127.0.0.1:5173`

If needed, set API base URL in [Frontend/src/api/client.ts](Frontend/src/api/client.ts).

## How the intake flow works
1. Open the app.
2. Enter complaint details in Copilot chat or upload a document.
3. AI extracts details and auto-fills the complaint form.
4. Complaint is persisted and appears in saved complaints.

No sample complaint text is pre-filled on load.

## Environment variables
Use [Backend/.env.example](Backend/.env.example):
- `GROQ_API_KEY`
- `GROQ_MODEL`
- `DATABASE_URL`
- `CORS_ORIGINS`

## Common run error and fix
Error:
- `No module named uvicorn`

Cause:
- Running backend with system Python instead of [Backend/venv](Backend/venv/).

Fix:
- Activate [Backend/venv](Backend/venv/) and run `uvicorn app.main:app --reload` again.
