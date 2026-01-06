"""
Demo Server - Simplified version without database
Perfect for testing UI/UX without PostgreSQL setup
"""
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime, timedelta
from jose import jwt
import secrets

# Configuration
SECRET_KEY = "demo-secret-key-change-in-production"
ALGORITHM = "HS256"

app = FastAPI(title="RAG Learning Assistant - Demo Mode")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()

# In-memory storage
users_db = {}
topics_db = {}
conversations_db = {}
user_counter = 0
topic_counter = 0
conversation_counter = 0

# Schemas
class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserResponse(BaseModel):
    id: int
    email: str
    created_at: datetime
    onboarding_completed: bool

class PreferenceCreate(BaseModel):
    learning_style: str
    pace: str
    subjects_of_interest: List[str] = []
    current_class_degree: Optional[str] = None

class TopicCreate(BaseModel):
    name: str
    description: Optional[str] = None

class ChatQuery(BaseModel):
    topic_id: int
    query: str
    conversation_id: Optional[int] = None

# Helper functions
def create_token(user_id: int) -> str:
    expire = datetime.utcnow() + timedelta(days=7)
    to_encode = {"sub": str(user_id), "exp": expire}  # Convert to string
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(payload.get("sub"))  # Convert string back to int
        if user_id not in users_db:
            print(f"User ID {user_id} not found in database")
            raise HTTPException(status_code=401, detail="User not found")
        return users_db[user_id]
    except jwt.JWTError as e:
        print(f"JWT Error: {e}")
        raise HTTPException(status_code=401, detail=f"Invalid token: {str(e)}")
    except Exception as e:
        print(f"Auth Error: {e}")
        raise HTTPException(status_code=401, detail="Authentication failed")

# Routes
@app.get("/")
def root():
    return {
        "message": "RAG Learning Assistant - Demo Mode",
        "note": "Running without database - data is temporary",
        "docs": "/docs"
    }

@app.post("/api/auth/register", response_model=Token)
def register(user_data: UserCreate):
    global user_counter
    
    # Check if user exists
    for user in users_db.values():
        if user["email"] == user_data.email:
            raise HTTPException(status_code=400, detail="Email already registered")
    
    user_counter += 1
    user = {
        "id": user_counter,
        "email": user_data.email,
        "password": user_data.password,  # In demo, not hashing
        "created_at": datetime.utcnow(),
        "onboarding_completed": False,
        "preferences": None
    }
    users_db[user_counter] = user
    
    token = create_token(user_counter)
    return Token(access_token=token)

@app.post("/api/auth/login", response_model=Token)
def login(credentials: UserLogin):
    for user in users_db.values():
        if user["email"] == credentials.email and user["password"] == credentials.password:
            token = create_token(user["id"])
            return Token(access_token=token)
    
    raise HTTPException(status_code=401, detail="Incorrect email or password")

@app.get("/api/auth/me", response_model=UserResponse)
def get_me(current_user = Depends(get_current_user)):
    return UserResponse(
        id=current_user["id"],
        email=current_user["email"],
        created_at=current_user["created_at"],
        onboarding_completed=current_user["onboarding_completed"]
    )

@app.post("/api/topics/onboarding/preferences")
def create_preferences(prefs: PreferenceCreate, current_user = Depends(get_current_user)):
    current_user["preferences"] = prefs.dict()
    current_user["onboarding_completed"] = True
    return current_user["preferences"]

@app.get("/api/topics/onboarding/preferences")
def get_preferences(current_user = Depends(get_current_user)):
    if not current_user["preferences"]:
        raise HTTPException(status_code=404, detail="Preferences not found")
    return current_user["preferences"]

@app.get("/api/topics")
def get_topics(current_user = Depends(get_current_user)):
    user_topics = [t for t in topics_db.values() if t["user_id"] == current_user["id"]]
    return user_topics

@app.post("/api/topics")
def create_topic(topic_data: TopicCreate, current_user = Depends(get_current_user)):
    global topic_counter
    topic_counter += 1
    
    topic = {
        "id": topic_counter,
        "user_id": current_user["id"],
        "name": topic_data.name,
        "description": topic_data.description,
        "created_at": datetime.utcnow(),
        "last_accessed": datetime.utcnow(),
        "document_count": 0
    }
    topics_db[topic_counter] = topic
    return topic

@app.get("/api/topics/{topic_id}")
def get_topic(topic_id: int, current_user = Depends(get_current_user)):
    if topic_id not in topics_db:
        raise HTTPException(status_code=404, detail="Topic not found")
    
    topic = topics_db[topic_id]
    if topic["user_id"] != current_user["id"]:
        raise HTTPException(status_code=404, detail="Topic not found")
    
    return topic

@app.delete("/api/topics/{topic_id}")
def delete_topic(topic_id: int, current_user = Depends(get_current_user)):
    if topic_id not in topics_db:
        raise HTTPException(status_code=404, detail="Topic not found")
    
    topic = topics_db[topic_id]
    if topic["user_id"] != current_user["id"]:
        raise HTTPException(status_code=404, detail="Topic not found")
    
    del topics_db[topic_id]
    return None

@app.post("/api/chat/query")
def chat_query(query: ChatQuery, current_user = Depends(get_current_user)):
    global conversation_counter
    
    # Get topic
    if query.topic_id not in topics_db:
        raise HTTPException(status_code=404, detail="Topic not found")
    
    topic = topics_db[query.topic_id]
    
    # Create conversation if needed
    if not query.conversation_id:
        conversation_counter += 1
        conv_id = conversation_counter
    else:
        conv_id = query.conversation_id
    
    # Generate demo response
    answer = f"""Based on your notes about **{topic['name']}**, here's what I found:

{query.query}

This is a **demo response**. In the full version with database:
- I would search through your uploaded documents
- Find relevant passages using semantic search
- Generate personalized answers based on your learning style
- Provide exact citations from your notes

**To enable full functionality:**
1. Install PostgreSQL with pgvector
2. Follow the setup guide in SETUP_AND_TEST.md
3. Upload your study materials

For now, you can explore the UI and see how the application works!"""
    
    # Mock sources
    sources = [
        {
            "document_id": 1,
            "filename": f"{topic['name']}_notes.pdf",
            "page_number": 1,
            "chunk_text": "This is a demo source citation...",
            "similarity_score": 0.85,
            "source_type": "notes"
        }
    ]
    
    # Mock follow-up questions
    follow_ups = [
        f"Can you explain more about {topic['name']}?",
        "What are the key concepts I should focus on?",
        "Can you give me some practice questions?"
    ]
    
    return {
        "conversation_id": conv_id,
        "message_id": secrets.randbelow(10000),
        "answer": answer,
        "sources": sources,
        "follow_up_questions": follow_ups,
        "timestamp": datetime.utcnow()
    }

@app.get("/api/chat/conversations")
def get_conversations(current_user = Depends(get_current_user)):
    return []

@app.get("/api/learning/next-topic")
def get_next_topic(current_user = Depends(get_current_user)):
    user_topics = [t for t in topics_db.values() if t["user_id"] == current_user["id"]]
    if not user_topics:
        return {"message": "Create your first topic to get started!"}
    
    return {
        "topic_id": user_topics[0]["id"],
        "topic_name": user_topics[0]["name"],
        "reason": "You haven't studied this topic recently. Time for a review!"
    }

@app.get("/api/analytics/overview")
def get_analytics(current_user = Depends(get_current_user)):
    user_topics = [t for t in topics_db.values() if t["user_id"] == current_user["id"]]
    
    topic_mastery = []
    for topic in user_topics:
        topic_mastery.append({
            "topic_id": topic["id"],
            "topic_name": topic["name"],
            "mastery_percentage": 75.0,
            "concepts_mastered": 3,
            "concepts_total": 4,
            "last_practiced": datetime.utcnow()
        })
    
    return {
        "total_study_time_minutes": 120,
        "topics_mastered": len([t for t in topic_mastery if t["mastery_percentage"] >= 80]),
        "weak_areas": ["Advanced Concepts"],
        "current_streak_days": 5,
        "total_quizzes_taken": 10,
        "average_quiz_score": 78.5,
        "topic_mastery": topic_mastery
    }

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Demo Server...")
    print("📝 Note: Running in demo mode without database")
    print("🌐 Access at: http://localhost:8000")
    print("📚 API Docs: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
