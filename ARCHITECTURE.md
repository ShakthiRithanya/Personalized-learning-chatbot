# 🏗️ System Architecture

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER BROWSER                             │
│                     http://localhost:5173                        │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ HTTP/HTTPS
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                      FRONTEND (React)                            │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Pages: Login, Register, Onboarding, Dashboard,          │  │
│  │         Chat, Analytics                                  │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │  Context: AuthContext (JWT token management)             │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │  Services: API Client (Axios)                            │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │  Styles: Premium Design System (Glassmorphism)           │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ REST API
                             │ /api/*
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                      BACKEND (FastAPI)                           │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  API Routes (6 routers)                                  │  │
│  │  ├─ /api/auth       - Authentication                     │  │
│  │  ├─ /api/topics     - Topic & Preference Management      │  │
│  │  ├─ /api/documents  - File Upload & Processing           │  │
│  │  ├─ /api/chat       - RAG Chat Interface                 │  │
│  │  ├─ /api/learning   - Quizzes & Recommendations          │  │
│  │  └─ /api/analytics  - Progress Tracking                  │  │
│  └──────────────────────────────────────────────────────────┘  │
│                             │                                    │
│  ┌──────────────────────────▼────────────────────────────────┐ │
│  │  Core Services                                            │ │
│  │  ├─ Security: JWT, Password Hashing                      │ │
│  │  ├─ Database: SQLAlchemy Session Management              │ │
│  │  └─ Config: Environment Variables                        │ │
│  └───────────────────────────────────────────────────────────┘ │
│                             │                                    │
│  ┌──────────────────────────▼────────────────────────────────┐ │
│  │  Business Logic Services                                  │ │
│  │  ├─ Embedding Service (sentence-transformers)            │ │
│  │  ├─ Document Processor (PDF, PPT, OCR)                   │ │
│  │  ├─ RAG Service (Semantic Search)                        │ │
│  │  └─ LLM Service (Google Gemini)                          │ │
│  └───────────────────────────────────────────────────────────┘ │
└────────────────────────────┬────────────────────────────────────┘
                             │
                    ┌────────┴────────┐
                    │                 │
                    ▼                 ▼
    ┌───────────────────────┐   ┌──────────────────┐
    │  PostgreSQL + pgvector│   │  Google Gemini   │
    │                       │   │      API         │
    │  ┌─────────────────┐ │   └──────────────────┘
    │  │ Tables:         │ │
    │  │ - users         │ │
    │  │ - preferences   │ │
    │  │ - topics        │ │
    │  │ - documents     │ │
    │  │ - chunks (vec)  │ │
    │  │ - conversations │ │
    │  │ - messages      │ │
    │  │ - quiz_results  │ │
    │  └─────────────────┘ │
    └───────────────────────┘
```

## RAG Pipeline Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    DOCUMENT UPLOAD FLOW                          │
└─────────────────────────────────────────────────────────────────┘

1. User uploads file (PDF/PPT/Image/Text)
                │
                ▼
2. Document Processor extracts text
   ├─ PDF: PyPDF2 extraction
   ├─ PPT: python-pptx extraction
   ├─ Image: Tesseract OCR
   └─ Text: Direct read
                │
                ▼
3. Text Chunking (500 chars, 50 overlap)
   - Intelligent sentence boundary detection
   - Metadata preservation (page number, etc.)
                │
                ▼
4. Embedding Generation
   - sentence-transformers/all-MiniLM-L6-v2
   - Batch processing for efficiency
   - 384-dimensional vectors
                │
                ▼
5. Store in PostgreSQL
   - Document metadata in 'documents' table
   - Chunks + embeddings in 'document_chunks' table
   - pgvector index for fast similarity search


┌─────────────────────────────────────────────────────────────────┐
│                      CHAT QUERY FLOW                             │
└─────────────────────────────────────────────────────────────────┘

1. User asks question
                │
                ▼
2. Query Embedding
   - Generate vector for user's question
   - Same model as document embeddings
                │
                ▼
3. Semantic Search (RAG Service)
   - pgvector cosine similarity search
   - Retrieve top-k chunks (k=5)
   - Filter by similarity threshold (0.6)
                │
                ▼
4. Context Building
   - Combine retrieved chunks
   - Add source metadata (file, page)
   - Format with citations
                │
                ▼
5. Personalized Prompting
   - Load user preferences (learning style, pace)
   - Build system prompt
   - Add conversation history
   - Inject context from notes
                │
                ▼
6. LLM Generation (Gemini)
   - Generate answer based on context
   - Follow personalization guidelines
   - Generate follow-up questions
                │
                ▼
7. Response with Citations
   - Answer text (markdown)
   - Source citations (file, page, similarity)
   - Follow-up questions
   - Save to conversation history
```

## Data Flow Diagram

```
┌──────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐
│  User    │────▶│ Frontend │────▶│ Backend  │────▶│ Database │
│ Browser  │◀────│  React   │◀────│ FastAPI  │◀────│PostgreSQL│
└──────────┘     └──────────┘     └──────────┘     └──────────┘
                                         │
                                         │
                                         ▼
                                  ┌──────────┐
                                  │  Gemini  │
                                  │   API    │
                                  └──────────┘
```

## Component Interaction

```
Frontend Components:
├─ AuthContext ──────────────┐
│                             │
├─ Login/Register ────────────┼──▶ POST /api/auth/login
│                             │
├─ Onboarding ────────────────┼──▶ POST /api/topics/onboarding/preferences
│                             │
├─ Dashboard ─────────────────┼──▶ GET /api/topics
│   └─ TopicCard              │    POST /api/topics
│       └─ UploadModal ───────┼──▶ POST /api/documents/topics/{id}/upload
│                             │
├─ Chat ──────────────────────┼──▶ POST /api/chat/query
│   ├─ MessageList            │    GET /api/chat/conversations
│   ├─ MessageBubble          │
│   └─ ChatInput              │
│                             │
└─ Analytics ─────────────────┼──▶ GET /api/analytics/overview
                              │    GET /api/analytics/topic/{id}
                              │
                              ▼
                        Backend Services
```

## Security Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    AUTHENTICATION FLOW                           │
└─────────────────────────────────────────────────────────────────┘

1. User Registration
   Email + Password ──▶ Hash Password (bcrypt)
                    ──▶ Store in Database
                    ──▶ Generate JWT Token
                    ──▶ Return Token to Client

2. User Login
   Email + Password ──▶ Verify Password (bcrypt)
                    ──▶ Generate JWT Token
                    ──▶ Return Token to Client

3. Protected Requests
   Request + JWT ──▶ Verify Token Signature
                ──▶ Extract User ID
                ──▶ Load User from Database
                ──▶ Process Request
                ──▶ Return Response

Token Structure:
{
  "sub": user_id,
  "exp": expiration_timestamp
}
```

## Deployment Architecture (Docker)

```
┌─────────────────────────────────────────────────────────────────┐
│                      DOCKER COMPOSE                              │
└─────────────────────────────────────────────────────────────────┘

┌──────────────────┐
│   Container 1    │
│   PostgreSQL     │
│   + pgvector     │
│   Port: 5432     │
└────────┬─────────┘
         │
         │ Network: default
         │
┌────────▼─────────┐
│   Container 2    │
│   Backend        │
│   FastAPI        │
│   Port: 8000     │
└────────┬─────────┘
         │
         │ Network: default
         │
┌────────▼─────────┐
│   Container 3    │
│   Frontend       │
│   Nginx          │
│   Port: 80       │
└──────────────────┘

Volumes:
- postgres_data: Database persistence
- ./backend/uploads: File uploads persistence
```

## Technology Stack Layers

```
┌─────────────────────────────────────────────────────────────────┐
│                      PRESENTATION LAYER                          │
│  React, React Router, Axios, react-dropzone, react-markdown     │
└─────────────────────────────────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                      APPLICATION LAYER                           │
│  FastAPI, Pydantic, python-jose, passlib                        │
└─────────────────────────────────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                      BUSINESS LOGIC LAYER                        │
│  RAG Service, LLM Service, Document Processor, Embedding Service│
└─────────────────────────────────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                      DATA ACCESS LAYER                           │
│  SQLAlchemy, pgvector                                           │
└─────────────────────────────────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                      DATA LAYER                                  │
│  PostgreSQL Database                                            │
└─────────────────────────────────────────────────────────────────┘
```

## File Processing Pipeline

```
Upload File
    │
    ├─ PDF ──▶ PyPDF2 ──▶ Text Extraction ──┐
    │                                        │
    ├─ PPT ──▶ python-pptx ──▶ Text ────────┤
    │                                        │
    ├─ Image ──▶ Tesseract OCR ──▶ Text ────┤
    │                                        │
    └─ Text ──▶ Direct Read ──▶ Text ───────┤
                                             │
                                             ▼
                                    Text Chunking
                                             │
                                             ▼
                                    Embedding Generation
                                    (sentence-transformers)
                                             │
                                             ▼
                                    Store in Database
                                    (chunks + vectors)
```

This architecture ensures:
- ✅ Scalability (stateless API, containerized)
- ✅ Performance (vector search, caching ready)
- ✅ Security (JWT, password hashing, CORS)
- ✅ Maintainability (modular, separation of concerns)
- ✅ Extensibility (plugin-ready services)
