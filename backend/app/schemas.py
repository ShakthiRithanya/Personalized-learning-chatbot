from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime


# User schemas
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    created_at: datetime
    onboarding_completed: bool
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# Preference schemas
class PreferenceCreate(BaseModel):
    learning_style: str
    pace: str
    subjects_of_interest: List[str] = []
    current_class_degree: Optional[str] = None
    language_preference: str = "en"


class PreferenceResponse(BaseModel):
    id: int
    user_id: int
    learning_style: str
    pace: str
    subjects_of_interest: List[str]
    current_class_degree: Optional[str]
    language_preference: str
    
    class Config:
        from_attributes = True


# Topic schemas
class TopicCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None


class TopicUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None


class TopicResponse(BaseModel):
    id: int
    user_id: int
    name: str
    description: Optional[str]
    created_at: datetime
    last_accessed: datetime
    document_count: int = 0
    
    class Config:
        from_attributes = True


# Document schemas
class DocumentResponse(BaseModel):
    id: int
    topic_id: int
    filename: str
    file_type: str
    upload_date: datetime
    page_count: int
    chunk_count: int = 0
    
    class Config:
        from_attributes = True


# Chat schemas
class ChatQuery(BaseModel):
    topic_id: int
    query: str = Field(..., min_length=1)
    conversation_id: Optional[int] = None


class SourceCitation(BaseModel):
    document_id: int
    filename: str
    page_number: Optional[int]
    chunk_text: str
    similarity_score: float
    source_type: str = "notes"  # notes or web


class ChatResponse(BaseModel):
    conversation_id: int
    message_id: int
    answer: str
    sources: List[SourceCitation]
    follow_up_questions: List[str] = []
    timestamp: datetime


# Quiz schemas
class QuizGenerate(BaseModel):
    topic_id: int
    quiz_type: str = Field(..., pattern="^(mcq|fill_blank|match_pair)$")
    num_questions: int = Field(5, ge=1, le=20)
    difficulty: Optional[str] = Field("medium", pattern="^(easy|medium|hard)$")


class QuizQuestion(BaseModel):
    question: str
    options: Optional[List[str]] = None  # For MCQ
    correct_answer: str
    explanation: str


class QuizSubmit(BaseModel):
    topic_id: int
    quiz_type: str
    answers: List[str]
    difficulty_level: str


class QuizResultResponse(BaseModel):
    id: int
    score: int
    total_questions: int
    percentage: float
    feedback: str
    timestamp: datetime
    
    class Config:
        from_attributes = True


# Analytics schemas
class TopicMastery(BaseModel):
    topic_id: int
    topic_name: str
    mastery_percentage: float
    concepts_mastered: int
    concepts_total: int
    last_practiced: Optional[datetime]


class AnalyticsOverview(BaseModel):
    total_study_time_minutes: int
    topics_mastered: int
    weak_areas: List[str]
    current_streak_days: int
    total_quizzes_taken: int
    average_quiz_score: float
    topic_mastery: List[TopicMastery]
