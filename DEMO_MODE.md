# 🚀 Quick Demo Setup (No Database Required)

## What This Does
This creates a simplified demo version that runs without PostgreSQL, perfect for:
- Testing the UI/UX
- Understanding the application flow
- Demonstrating to others
- Quick prototyping

## Limitations
- No persistent storage (data resets on restart)
- Simplified RAG (mock responses)
- No file upload processing

## How to Run

### 1. Start Backend (Demo Mode)
```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install fastapi uvicorn pydantic python-jose passlib python-multipart
python demo_server.py
```

### 2. Start Frontend
```powershell
cd frontend
npm install
npm run dev
```

### 3. Access Application
- Frontend: http://localhost:5173
- Backend: http://localhost:8000/docs

## For Full Production Setup
See SETUP_AND_TEST.md for complete installation with PostgreSQL.
