from sqlalchemy import Column, Integer, ForeignKey, DateTime, String, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class QuizResult(Base):
    __tablename__ = "quiz_results"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    topic_id = Column(Integer, ForeignKey("topics.id"), nullable=False)
    quiz_type = Column(String, nullable=False)  # mcq, fill_blank, match_pair
    score = Column(Integer, nullable=False)
    total_questions = Column(Integer, nullable=False)
    difficulty_level = Column(String, nullable=False)  # easy, medium, hard
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="quiz_results")
    topic = relationship("Topic", back_populates="quiz_results")


class ConceptMastery(Base):
    __tablename__ = "concept_mastery"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    topic_id = Column(Integer, ForeignKey("topics.id"), nullable=False)
    concept_name = Column(String, nullable=False)
    mastery_level = Column(Float, default=0.0)  # 0-100
    last_practiced = Column(DateTime, default=datetime.utcnow)
    times_reviewed = Column(Integer, default=0)
    
    # Relationships
    user = relationship("User", back_populates="concept_mastery")
    topic = relationship("Topic", back_populates="concept_mastery")
