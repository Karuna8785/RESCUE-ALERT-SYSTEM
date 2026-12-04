# Installation Guide

## Prerequisites

- Python 3.11+ (verified on Python 3.14.1)
- Node.js 20+ and npm (verified on Node v22.7.0 / npm 10.8.2)
- Git

## Local Setup (Zero API Keys Required)

### 1. Backend Setup
```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
cd backend
..\.venv\Scripts\alembic.exe upgrade head
..\.venv\Scripts\uvicorn.exe app.main:app --host 127.0.0.1 --port 8000
```

### 2. Frontend Setup
```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

### 3. Docker Compose (Optional)
```bash
docker compose up --build
```
- Frontend: `http://localhost:3000`
- Backend: `http://localhost:8000`
