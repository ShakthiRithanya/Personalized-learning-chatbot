# 🎓 Personalized RAG Learning Assistant

An AI-powered personalized learning assistant that helps students learn from their uploaded notes using Retrieval-Augmented Generation (RAG), with intelligent fallback to web search and adaptive tutoring.

## ✨ Features

### 🎯 Core Capabilities
- **Personalized Onboarding**: Customize learning style, pace, and subjects
- **Smart Document Processing**: Upload PDFs, PPTs, images (with OCR), and text notes
- **RAG-Powered Chat**: Ask questions and get answers grounded in your notes
- **Web Search Fallback**: Automatically fetch educational resources when notes are insufficient
- **Adaptive Tutoring**: Explanations adjust to your learning style and progress

### 🎮 Interactive Learning
- **Auto-Generated Quizzes**: MCQ, fill-in-blanks, and match-the-pair exercises
- **Video Recommendations**: Curated YouTube videos for each concept
- **Progress Tracking**: Monitor mastery, weak areas, and study streaks
- **Adaptive Difficulty**: Questions adjust based on your performance

### 🧠 Personalization
- **Learning Styles**: Short summaries, deep explanations, step-by-step, or visual
- **Memory System**: Remembers your preferences, progress, and confusing concepts
- **Smart Suggestions**: Recommends next topics and review sessions

## 🛠️ Technology Stack

### Backend
- **FastAPI** - Modern Python web framework
- **PostgreSQL + pgvector** - Vector database for embeddings
- **sentence-transformers** - Text embeddings
- **Google Gemini API** - LLM for answer generation
- **pytesseract** - OCR for images
- **SerpAPI** - Web search integration

### Frontend
- **React + Vite** - Fast, modern UI framework
- **Vanilla CSS** - Premium custom design
- **Chart.js** - Analytics visualizations
- **Axios** - HTTP client

## 📦 Installation

### Prerequisites
- Python 3.10+
- Node.js 18+
- PostgreSQL 14+ with pgvector extension
- Tesseract OCR

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys and database credentials

# Initialize database
python init_db.py

# Run migrations
alembic upgrade head

# Start server
uvicorn main:app --reload
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

## 🔑 Environment Variables

Create a `.env` file in the backend directory:

```env
DATABASE_URL=postgresql://user:password@localhost:5432/rag_learning
GEMINI_API_KEY=your_gemini_api_key
SERP_API_KEY=your_serp_api_key
JWT_SECRET=your_jwt_secret
UPLOAD_DIR=./uploads
```

## 🚀 Usage

1. **Onboarding**: Complete the personalization wizard on first login
2. **Create Topics**: Organize your study materials by subject/course
3. **Upload Notes**: Add PDFs, slides, images, or text to each topic
4. **Ask Questions**: Chat with the AI about your notes
5. **Practice**: Generate quizzes and track your progress
6. **Review**: Check analytics to identify weak areas

## 📚 Project Structure

```
RAG/
├── backend/
│   ├── app/
│   │   ├── api/          # API routes
│   │   ├── core/         # Config, security
│   │   ├── models/       # Database models
│   │   ├── services/     # Business logic
│   │   └── utils/        # Helpers
│   ├── main.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── pages/        # Page components
│   │   ├── services/     # API clients
│   │   ├── styles/       # CSS files
│   │   └── utils/        # Helpers
│   └── package.json
└── README.md
```

## 🎨 Design Philosophy

- **Premium Aesthetics**: Modern gradients, glassmorphism, smooth animations
- **Mobile-First**: Fully responsive design
- **Accessibility**: WCAG 2.1 compliant
- **Performance**: Optimized for speed and efficiency

## 🔒 Safety & Ethics

- Educational focus only (no medical/legal advice)
- Anti-plagiarism: Provides hints instead of direct answers
- Content filtering for harmful material
- Privacy-first: Your notes stay private

## 📈 Roadmap

- [ ] Phase 1: Core infrastructure ✅
- [ ] Phase 2: User management & onboarding
- [ ] Phase 3: Document upload & RAG pipeline
- [ ] Phase 4: Personalized chat interface
- [ ] Phase 5: Interactive learning features
- [ ] Phase 6: Personalization & memory
- [ ] Phase 7: Analytics & insights
- [ ] Phase 8: UI/UX polish
- [ ] Phase 9: Safety & constraints
- [ ] Phase 10: Testing & deployment

## 📄 License

MIT License - See LICENSE file for details

## 🤝 Contributing

This is a personal learning project. Feedback and suggestions are welcome!

---

Built with ❤️ for students who want to learn smarter, not harder.
