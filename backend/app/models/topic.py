from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class Topic(Base):
    __tablename__ = "topics"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_accessed = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="topics")
    documents = relationship("Document", back_populates="topic", cascade="all, delete-orphan")
    conversations = relationship("Conversation", back_populates="topic", cascade="all, delete-orphan")
    quiz_results = relationship("QuizResult", back_populates="topic", cascade="all, delete-orphan")
    concept_mastery = relationship("ConceptMastery", back_populates="topic", cascade="all, delete-orphan")
