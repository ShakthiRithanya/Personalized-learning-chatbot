from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import relationship
from app.core.database import Base


class UserPreference(Base):
    __tablename__ = "user_preferences"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    
    # Learning preferences
    learning_style = Column(String, nullable=False)  # summaries, deep, step_by_step, visual
    pace = Column(String, nullable=False)  # slow, normal, fast
    subjects_of_interest = Column(ARRAY(String), default=list)  # ["DBMS", "Neural Networks"]
    current_class_degree = Column(String)
    language_preference = Column(String, default="en")
    
    # Relationship
    user = relationship("User", back_populates="preferences")
