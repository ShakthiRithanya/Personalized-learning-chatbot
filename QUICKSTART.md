# 🚀 Quick Start Guide

## Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.10+** - [Download](https://www.python.org/downloads/)
- **Node.js 18+** - [Download](https://nodejs.org/)
- **PostgreSQL 14+** - [Download](https://www.postgresql.org/download/)
- **Tesseract OCR** - [Installation Guide](https://github.com/tesseract-ocr/tesseract)

### Installing PostgreSQL with pgvector

#### Windows
```powershell
# Install PostgreSQL from official installer
# Then install pgvector:
git clone https://github.com/pgvector/pgvector.git
cd pgvector
# Follow Windows build instructions from pgvector repo
```

#### macOS
```bash
brew install postgresql@14
brew install pgvector
```

#### Linux
```bash
sudo apt-get install postgresql-14 postgresql-14-pgvector
```

## Setup Steps

### 1. Database Setup

```bash
# Create database
createdb rag_learning

# Or using psql:
psql -U postgres
CREATE DATABASE rag_learning;
\q
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
copy .env.example .env  # Windows
# OR
cp .env.example .env    # macOS/Linux

# Edit .env and add your API keys:
# - DATABASE_URL
# - GEMINI_API_KEY (get from https://makersuite.google.com/app/apikey)
# - SERP_API_KEY (optional, get from https://serpapi.com/)
# - JWT_SECRET (generate a random string)

# Initialize database
python init_db.py

# Start backend server
uvicorn main:app --reload
```

Backend will run on http://localhost:8000

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will run on http://localhost:5173

## First Time Use

1. **Register**: Create a new account at http://localhost:5173/register
2. **Onboarding**: Complete the personalization wizard
3. **Create Topic**: Add your first study topic
4. **Upload Notes**: Upload PDFs, PPTs, or images
5. **Start Learning**: Ask questions and get personalized answers!

## API Documentation

Once the backend is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Troubleshooting

### pgvector extension error
```sql
-- Connect to your database and run:
CREATE EXTENSION IF NOT EXISTS vector;
```

### Tesseract not found
Make sure Tesseract is in your system PATH. On Windows, add the installation directory (usually `C:\Program Files\Tesseract-OCR`) to your PATH environment variable.

### Port already in use
```bash
# Backend (port 8000)
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux:
lsof -ti:8000 | xargs kill -9

# Frontend (port 5173)
# Similar process for port 5173
```

## Environment Variables

### Backend (.env)
```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/rag_learning
GEMINI_API_KEY=your_key_here
SERP_API_KEY=your_key_here  # Optional
JWT_SECRET=your_secret_here
```

## Next Steps

- Check the implementation plan: `.agent/workflows/implementation-plan.md`
- Explore the API documentation
- Start building your knowledge base!

## Support

For issues or questions, check the README.md or create an issue in the repository.
