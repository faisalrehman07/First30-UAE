# First30 UAE 🇦🇪

Your first 30 days in the Emirates, sorted — a newcomer companion for Dubai and Abu Dhabi.

**Live:** https://first30-uae.onrender.com (Render free tier — first load may take ~1 minute to wake)

## Features
- Onboarding (arrival, city, purpose, budget, nationality, visa expiry) → personalised 30-day checklist, Today's 3 things, progress
- AED cost estimator (Budget/Comfortable, shared/studio) — clearly labelled estimates
- Document tracker with visa-expiry countdown and warnings
- Area guides: Yas Island, Corniche, Al Reem, Khalifa City, Dubai Marina, Deira, Al Barsha
- Ask First30 — grounded Q&A over UAE newcomer guides with official links
- Saved progress per device (SQLite backend state)

> Estimates and summaries only — not legal advice. Confirm on official UAE portals (u.ae, ICP, RTA).

## Tech stack
React + TypeScript + Vite frontend · FastAPI (Python) backend · SQLite · Docker · Render blueprint (`render.yaml`) · pytest

## Run locally (Windows)
Prerequisites: Python 3.11+, Node.js 18+.

```powershell
# Backend (terminal 1)
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Frontend (terminal 2)
cd frontend
npm install
npm run dev
```
Open http://localhost:5173 (API docs at http://localhost:8000/docs).

## Docker
```powershell
docker compose up --build
```
Open http://localhost:8000

## Tests
```powershell
cd backend
pip install -r requirements-dev.txt
pytest -q
```

## Deploy on Render
This repo includes `render.yaml`. In Render: New → Blueprint → select this repo → Apply.
Service `first30-uae` builds from the Dockerfile, health check `/health`.
