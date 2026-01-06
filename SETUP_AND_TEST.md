# 🚀 Complete Setup & Testing Guide

## Quick Start with Docker (Recommended)

### Prerequisites
- Docker Desktop installed
- Google Gemini API key ([Get it here](https://makersuite.google.com/app/apikey))

### Steps

1. **Clone/Navigate to project**
   ```bash
   cd c:\Users\5530\OneDrive\Desktop\RAG
   ```

2. **Set up environment variables**
   ```bash
   # Copy the environment template
   copy .env.docker .env
   
   # Edit .env and add your GEMINI_API_KEY
   notepad .env
   ```

3. **Start all services**
   ```bash
   docker-compose up --build
   ```

4. **Access the application**
   - Frontend: http://localhost
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

That's it! The application is now running with:
- PostgreSQL database with pgvector
- Backend API with all services
- Frontend React app

---

## Manual Setup (Development)

### Backend Setup

1. **Install PostgreSQL with pgvector**
   
   **Windows:**
   ```powershell
   # Install PostgreSQL 14+ from official installer
   # Then install pgvector from source or pre-built binaries
   ```
   
   **macOS:**
   ```bash
   brew install postgresql@14 pgvector
   brew services start postgresql@14
   ```
   
   **Linux:**
   ```bash
   sudo apt-get install postgresql-14 postgresql-14-pgvector
   sudo systemctl start postgresql
   ```

2. **Create database**
   ```bash
   createdb rag_learning
   ```

3. **Install Tesseract OCR**
   
   **Windows:**
   - Download from: https://github.com/UB-Mannheim/tesseract/wiki
   - Add to PATH: `C:\Program Files\Tesseract-OCR`
   
   **macOS:**
   ```bash
   brew install tesseract
   ```
   
   **Linux:**
   ```bash
   sudo apt-get install tesseract-ocr
   ```

4. **Set up Python environment**
   ```bash
   cd backend
   
   # Create virtual environment
   python -m venv venv
   
   # Activate it
   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate
   
   # Install dependencies
   pip install -r requirements.txt
   ```

5. **Configure environment**
   ```bash
   # Copy template
   copy .env.example .env
   
   # Edit .env and set:
   # - DATABASE_URL=postgresql://postgres:password@localhost:5432/rag_learning
   # - GEMINI_API_KEY=your_key_here
   # - JWT_SECRET=random_secret_string
   ```

6. **Initialize database**
   ```bash
   python init_db.py
   ```

7. **Start backend**
   ```bash
   uvicorn main:app --reload
   ```
   
   Backend running at: http://localhost:8000

### Frontend Setup

1. **Install Node.js dependencies**
   ```bash
   cd frontend
   npm install
   ```

2. **Start development server**
   ```bash
   npm run dev
   ```
   
   Frontend running at: http://localhost:5173

---

## Testing the Application

### 1. User Registration & Onboarding

1. Open http://localhost:5173 (or http://localhost if using Docker)
2. Click "Sign up for free"
3. Register with email and password
4. Complete the onboarding wizard:
   - Select learning style (e.g., "Deep Explanations")
   - Choose pace (e.g., "Normal Pace")
   - Add subjects (e.g., "Database Management", "Machine Learning")
   - Optionally add your class/degree

### 2. Create a Topic

1. On the dashboard, click "New Topic"
2. Enter:
   - Name: "Database Management Systems"
   - Description: "DBMS concepts and SQL"
3. Click "Create Topic"

### 3. Upload Documents

1. Click the upload icon on your topic card
2. Drag and drop or select files:
   - PDF lecture notes
   - PowerPoint slides
   - Images of handwritten notes
   - Text files
3. Wait for processing (you'll see a spinner)
4. Files are automatically:
   - Text extracted (with OCR for images)
   - Chunked into smaller pieces
   - Embedded into vectors
   - Stored in the database

### 4. Chat with Your Notes

1. Click "Start Chat" on a topic
2. Try these queries:
   - "Summarize the main concepts"
   - "Explain normalization with examples"
   - "What is the difference between INNER JOIN and OUTER JOIN?"
3. Observe:
   - AI-generated answers based on your notes
   - Source citations showing which document and page
   - Follow-up question suggestions
   - Personalized explanation style

### 5. View Analytics

1. Click "Analytics" in the header
2. See:
   - Total study time
   - Topics mastered
   - Current streak
   - Average quiz score
   - Topic-wise mastery levels
   - Weak areas to improve

---

## Testing Backend API Directly

### Using Swagger UI

1. Open http://localhost:8000/docs
2. Try these endpoints:

**Authentication:**
```
POST /api/auth/register
{
  "email": "test@example.com",
  "password": "password123"
}
```

**Create Topic:**
```
POST /api/topics
{
  "name": "Test Topic",
  "description": "Testing"
}
```

**Chat Query:**
```
POST /api/chat/query
{
  "topic_id": 1,
  "query": "Explain the main concepts"
}
```

### Using curl

```bash
# Register
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'

# Login (save the token)
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'

# Create topic (use token from login)
curl -X POST http://localhost:8000/api/topics \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -d '{"name":"Test Topic","description":"Testing"}'
```

---

## Troubleshooting

### Database Connection Error
```bash
# Check if PostgreSQL is running
# Windows:
sc query postgresql-x64-14

# macOS:
brew services list

# Linux:
sudo systemctl status postgresql

# Test connection
psql -U postgres -d rag_learning
```

### pgvector Extension Error
```sql
-- Connect to database
psql -U postgres -d rag_learning

-- Enable extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Verify
\dx
```

### Tesseract Not Found
```bash
# Windows: Add to PATH
setx PATH "%PATH%;C:\Program Files\Tesseract-OCR"

# Verify installation
tesseract --version
```

### Port Already in Use
```bash
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux:
lsof -ti:8000 | xargs kill -9
```

### Frontend Can't Connect to Backend
- Check backend is running on port 8000
- Check CORS settings in `backend/app/core/config.py`
- Verify proxy settings in `frontend/vite.config.js`

---

## Sample Test Data

### Sample PDF Content
Create a simple PDF with this content to test:

```
Database Normalization

First Normal Form (1NF):
- Eliminate repeating groups
- Create separate table for each set of related data
- Identify each set of related data with a primary key

Second Normal Form (2NF):
- Must be in 1NF
- Remove partial dependencies
- Create separate tables for sets of values that apply to multiple records

Third Normal Form (3NF):
- Must be in 2NF
- Remove transitive dependencies
- No non-key field depends on another non-key field
```

### Expected Behavior
1. Upload this PDF
2. Ask: "What is normalization?"
3. Should receive answer with:
   - Explanation of normalization
   - Citations from your PDF
   - Follow-up questions like "Explain 1NF in detail"

---

## Performance Tips

### For Development
- Use small test documents initially
- Limit chunk size for faster processing
- Use local embedding model (already configured)

### For Production
- Increase worker processes in uvicorn
- Use Redis for caching
- Enable database connection pooling
- Use CDN for frontend assets
- Implement rate limiting

---

## Next Steps

1. ✅ Test basic functionality
2. ✅ Upload real study materials
3. ✅ Try different learning styles
4. 🔄 Implement web search fallback (optional)
5. 🔄 Add quiz functionality (backend ready, needs frontend)
6. 🔄 Implement video recommendations
7. 🔄 Deploy to production

---

## Support

For issues:
1. Check logs: `docker-compose logs` or console output
2. Verify environment variables
3. Check database connection
4. Review API documentation at `/docs`

Happy Learning! 🎓
