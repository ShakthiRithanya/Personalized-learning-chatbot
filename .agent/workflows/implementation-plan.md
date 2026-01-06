---
description: Personalized RAG Learning Assistant Implementation Plan
---

# Personalized RAG Learning Assistant - Implementation Plan

## Project Overview
Build a full-stack AI-powered personalized learning assistant that uses RAG (Retrieval-Augmented Generation) to help students learn from their uploaded notes, with fallback to web search and model knowledge.

## Technology Stack

### Backend
- **Framework**: FastAPI (Python)
- **Database**: PostgreSQL with pgvector extension
- **Vector Embeddings**: sentence-transformers (all-MiniLM-L6-v2)
- **LLM**: Google Gemini API
- **OCR**: pytesseract + pdf2image
- **Document Processing**: PyPDF2, python-pptx, Pillow
- **Web Search**: SerpAPI or Tavily API
- **Authentication**: JWT tokens

### Frontend
- **Framework**: React with Vite
- **Styling**: Vanilla CSS with modern design system
- **State Management**: React Context API
- **HTTP Client**: Axios
- **File Upload**: react-dropzone
- **Charts**: Chart.js for analytics

### Infrastructure
- **Vector Storage**: PostgreSQL with pgvector
- **File Storage**: Local filesystem (with option to migrate to S3)
- **Session Management**: Redis (optional, can use in-memory for MVP)

## Implementation Phases

### Phase 1: Project Setup & Core Infrastructure (Steps 1-5)
1. Initialize project structure (backend + frontend)
2. Set up PostgreSQL with pgvector extension
3. Create database schema (users, topics, documents, chunks, preferences, quiz_results)
4. Set up FastAPI backend with basic routes
5. Initialize React frontend with Vite

### Phase 2: User Management & Onboarding (Steps 6-10)
6. Implement user authentication (register, login, JWT)
7. Create onboarding wizard UI (learning style, pace, subjects)
8. Build user profile management
9. Store and retrieve user preferences
10. Create personalized dashboard layout

### Phase 3: Document Upload & RAG Pipeline (Steps 11-20)
11. Implement file upload API (PDF, PPT, images, text)
12. Build document processing pipeline (text extraction)
13. Implement OCR for images (pytesseract)
14. Create text chunking strategy (semantic chunking)
15. Generate embeddings for chunks
16. Store chunks and embeddings in pgvector
17. Build topic/course management system
18. Create document library UI
19. Implement semantic search over user notes
20. Build citation and source tracking

### Phase 4: Personalized Chat Interface (Steps 21-28)
21. Create chat UI with topic selection
22. Implement RAG query pipeline (retrieve → re-rank → generate)
23. Build answer generation with personalization layer
24. Implement citation display ("From: file.pdf, page 5")
25. Add web search fallback integration
26. Create adaptive explanation styles (analogies, step-by-step, summaries)
27. Implement follow-up question suggestions
28. Add conversation history and memory

### Phase 5: Interactive Learning Features (Steps 29-35)
29. Build quiz generation system (MCQ, fill-in-blanks, match-the-pair)
30. Create quiz UI with interactive elements
31. Implement quiz result tracking and analysis
32. Build adaptive difficulty system
33. Integrate video search (YouTube API)
34. Create "learning games" suggestions
35. Add practice mode with instant feedback

### Phase 6: Personalization & Memory (Steps 36-40)
36. Implement learning style adaptation logic
37. Build topic progress tracking
38. Create "next topic" recommendation engine
39. Implement concept mastery estimation
40. Add review session scheduler

### Phase 7: Analytics & Insights (Steps 41-45)
41. Build analytics dashboard UI
42. Track study time per topic
43. Visualize topic mastery and weak areas
44. Implement streak tracking
45. Create progress reports

### Phase 8: UI/UX Polish (Steps 46-50)
46. Design and implement premium UI theme
47. Add micro-animations and transitions
48. Implement responsive mobile design
49. Add dark mode support
50. Create loading states and error handling

### Phase 9: Safety & Constraints (Steps 51-53)
51. Implement content filtering
52. Add plagiarism prevention (hint-based answers)
53. Create "Reset preferences" functionality

### Phase 10: Testing & Deployment (Steps 54-56)
54. Write unit and integration tests
55. Optimize performance (caching, indexing)
56. Deploy to production (Docker + cloud hosting)

## Database Schema

### Users Table
- id (PK)
- email
- password_hash
- created_at
- onboarding_completed

### UserPreferences Table
- id (PK)
- user_id (FK)
- learning_style (enum: summaries, deep, step_by_step, visual)
- pace (enum: slow, normal, fast)
- subjects_of_interest (JSON array)
- current_class_degree
- language_preference

### Topics Table
- id (PK)
- user_id (FK)
- name
- description
- created_at
- last_accessed

### Documents Table
- id (PK)
- topic_id (FK)
- filename
- file_path
- file_type
- upload_date
- page_count

### DocumentChunks Table
- id (PK)
- document_id (FK)
- chunk_text
- embedding (vector)
- page_number
- chunk_index
- metadata (JSON)

### Conversations Table
- id (PK)
- user_id (FK)
- topic_id (FK)
- created_at

### Messages Table
- id (PK)
- conversation_id (FK)
- role (user/assistant)
- content
- sources (JSON array)
- timestamp

### QuizResults Table
- id (PK)
- user_id (FK)
- topic_id (FK)
- quiz_type
- score
- total_questions
- difficulty_level
- timestamp

### ConceptMastery Table
- id (PK)
- user_id (FK)
- topic_id (FK)
- concept_name
- mastery_level (0-100)
- last_practiced
- times_reviewed

## API Endpoints

### Authentication
- POST /api/auth/register
- POST /api/auth/login
- GET /api/auth/me

### Onboarding
- POST /api/onboarding/preferences
- GET /api/onboarding/preferences
- PUT /api/onboarding/preferences

### Topics
- GET /api/topics
- POST /api/topics
- GET /api/topics/{id}
- PUT /api/topics/{id}
- DELETE /api/topics/{id}

### Documents
- POST /api/topics/{id}/documents
- GET /api/topics/{id}/documents
- DELETE /api/documents/{id}

### Chat
- POST /api/chat/query
- GET /api/chat/conversations
- GET /api/chat/conversations/{id}

### Learning
- POST /api/learning/generate-quiz
- POST /api/learning/submit-quiz
- GET /api/learning/videos
- GET /api/learning/next-topic

### Analytics
- GET /api/analytics/overview
- GET /api/analytics/topic/{id}
- GET /api/analytics/mastery

## Key Features Implementation Details

### RAG Pipeline
1. **Query Processing**: Clean and expand user query
2. **Retrieval**: Semantic search using cosine similarity (top-k=5)
3. **Re-ranking**: Use cross-encoder for better relevance
4. **Context Building**: Combine chunks with metadata
5. **Generation**: Pass to LLM with personalization prompt
6. **Citation**: Track and display source documents

### Personalization Layer
- Inject user preferences into system prompt
- Adjust response format based on learning style
- Use conversation history for context
- Adapt difficulty based on quiz performance

### Web Search Fallback
- Trigger when similarity score < 0.6
- Use SerpAPI to fetch top 3 educational resources
- Extract and chunk web content
- Temporarily add to context (don't persist)
- Mark clearly as "From the internet"

### Adaptive Tutoring
- Track user responses to check questions
- Adjust explanation depth dynamically
- Suggest prerequisite topics if struggling
- Offer advanced topics if mastering quickly

## Next Steps
Start with Phase 1: Project Setup & Core Infrastructure
