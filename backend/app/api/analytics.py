"""
Analytics API routes - Progress tracking and insights
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from typing import List
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.topic import Topic
from app.models.learning import QuizResult, ConceptMastery
from app.models.conversation import Conversation, Message
from app.schemas import AnalyticsOverview, TopicMastery

router = APIRouter()


@router.get("/overview", response_model=AnalyticsOverview)
async def get_analytics_overview(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get overall analytics for the user"""
    
    # Calculate total study time (approximate from messages)
    total_messages = db.query(func.count(Message.id)).join(Conversation).filter(
        Conversation.user_id == current_user.id
    ).scalar() or 0
    
    # Rough estimate: 2 minutes per message exchange
    total_study_time_minutes = total_messages * 2
    
    # Get quiz statistics
    total_quizzes = db.query(func.count(QuizResult.id)).filter(
        QuizResult.user_id == current_user.id
    ).scalar() or 0
    
    avg_score = db.query(func.avg(QuizResult.score / QuizResult.total_questions * 100)).filter(
        QuizResult.user_id == current_user.id
    ).scalar() or 0.0
    
    # Get topics mastered (>80% average quiz score)
    topics_mastered = 0
    all_topics = db.query(Topic).filter(Topic.user_id == current_user.id).all()
    
    for topic in all_topics:
        topic_avg = db.query(func.avg(QuizResult.score / QuizResult.total_questions * 100)).filter(
            QuizResult.user_id == current_user.id,
            QuizResult.topic_id == topic.id
        ).scalar()
        
        if topic_avg and topic_avg >= 80:
            topics_mastered += 1
    
    # Get weak areas (topics with <60% average)
    weak_areas = []
    for topic in all_topics:
        topic_avg = db.query(func.avg(QuizResult.score / QuizResult.total_questions * 100)).filter(
            QuizResult.user_id == current_user.id,
            QuizResult.topic_id == topic.id
        ).scalar()
        
        if topic_avg and topic_avg < 60:
            weak_areas.append(topic.name)
    
    # Calculate streak (days with activity in last 30 days)
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    
    active_days = db.query(func.date(Message.timestamp)).join(Conversation).filter(
        Conversation.user_id == current_user.id,
        Message.timestamp >= thirty_days_ago
    ).distinct().count()
    
    # Get topic mastery details
    topic_mastery_list = []
    for topic in all_topics:
        # Get concept mastery for this topic
        concepts = db.query(ConceptMastery).filter(
            ConceptMastery.user_id == current_user.id,
            ConceptMastery.topic_id == topic.id
        ).all()
        
        if concepts:
            avg_mastery = sum(c.mastery_level for c in concepts) / len(concepts)
            mastered_count = sum(1 for c in concepts if c.mastery_level >= 80)
            last_practiced = max((c.last_practiced for c in concepts), default=None)
        else:
            # Estimate from quiz results
            topic_quiz_avg = db.query(func.avg(QuizResult.score / QuizResult.total_questions * 100)).filter(
                QuizResult.user_id == current_user.id,
                QuizResult.topic_id == topic.id
            ).scalar() or 0.0
            
            avg_mastery = topic_quiz_avg
            mastered_count = 1 if avg_mastery >= 80 else 0
            last_practiced = topic.last_accessed
        
        topic_mastery_list.append(
            TopicMastery(
                topic_id=topic.id,
                topic_name=topic.name,
                mastery_percentage=round(avg_mastery, 1),
                concepts_mastered=mastered_count,
                concepts_total=max(len(concepts), 1),
                last_practiced=last_practiced
            )
        )
    
    return AnalyticsOverview(
        total_study_time_minutes=total_study_time_minutes,
        topics_mastered=topics_mastered,
        weak_areas=weak_areas[:5],  # Top 5 weak areas
        current_streak_days=active_days,
        total_quizzes_taken=total_quizzes,
        average_quiz_score=round(avg_score, 1),
        topic_mastery=topic_mastery_list
    )


@router.get("/topic/{topic_id}")
async def get_topic_analytics(
    topic_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get detailed analytics for a specific topic"""
    
    # Verify topic ownership
    topic = db.query(Topic).filter(
        Topic.id == topic_id,
        Topic.user_id == current_user.id
    ).first()
    
    if not topic:
        raise HTTPException(
            status_code=404,
            detail="Topic not found"
        )
    
    # Get quiz history
    quiz_results = db.query(QuizResult).filter(
        QuizResult.user_id == current_user.id,
        QuizResult.topic_id == topic_id
    ).order_by(QuizResult.timestamp.desc()).limit(10).all()
    
    quiz_history = [
        {
            "id": qr.id,
            "quiz_type": qr.quiz_type,
            "score": qr.score,
            "total_questions": qr.total_questions,
            "percentage": round((qr.score / qr.total_questions) * 100, 1),
            "difficulty": qr.difficulty_level,
            "timestamp": qr.timestamp
        }
        for qr in quiz_results
    ]
    
    # Get concept mastery
    concepts = db.query(ConceptMastery).filter(
        ConceptMastery.user_id == current_user.id,
        ConceptMastery.topic_id == topic_id
    ).all()
    
    concept_list = [
        {
            "concept_name": c.concept_name,
            "mastery_level": c.mastery_level,
            "times_reviewed": c.times_reviewed,
            "last_practiced": c.last_practiced
        }
        for c in concepts
    ]
    
    # Calculate average score
    if quiz_results:
        avg_score = sum(qr.score / qr.total_questions * 100 for qr in quiz_results) / len(quiz_results)
    else:
        avg_score = 0.0
    
    return {
        "topic_id": topic.id,
        "topic_name": topic.name,
        "average_score": round(avg_score, 1),
        "total_quizzes": len(quiz_results),
        "quiz_history": quiz_history,
        "concepts": concept_list,
        "last_accessed": topic.last_accessed
    }
