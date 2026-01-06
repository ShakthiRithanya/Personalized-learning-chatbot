"""
Topics API routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.topic import Topic
from app.models.preference import UserPreference
from app.schemas import TopicCreate, TopicUpdate, TopicResponse, PreferenceCreate, PreferenceResponse

router = APIRouter()


# Onboarding / Preferences
@router.post("/onboarding/preferences", response_model=PreferenceResponse, status_code=status.HTTP_201_CREATED)
async def create_preferences(
    preferences: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create or update user preferences (onboarding)"""
    print(f"DEBUG: Received preferences: {preferences}")
    print(f"DEBUG: Current User ID: {current_user.id}")
    
    # Check if preferences already exist
    existing_pref = db.query(UserPreference).filter(
        UserPreference.user_id == current_user.id
    ).first()
    
    if existing_pref:
        # Update existing preferences
        for key, value in preferences.items():
            setattr(existing_pref, key, value)
        db.commit()
        db.refresh(existing_pref)
        pref = existing_pref
    else:
        # Create new preferences
        pref = UserPreference(
            user_id=current_user.id,
            **preferences
        )
        db.add(pref)
        db.commit()
        db.refresh(pref)
    
    # Mark onboarding as completed
    current_user.onboarding_completed = True
    db.commit()
    
    return pref


@router.get("/onboarding/preferences", response_model=PreferenceResponse)
async def get_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user preferences"""
    
    pref = db.query(UserPreference).filter(
        UserPreference.user_id == current_user.id
    ).first()
    
    if not pref:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Preferences not found. Please complete onboarding."
        )
    
    return pref


# Topics CRUD
@router.get("", response_model=List[TopicResponse])
async def get_topics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all topics for current user"""
    
    topics = db.query(Topic).filter(Topic.user_id == current_user.id).all()
    
    # Add document count to each topic
    response = []
    for topic in topics:
        topic_dict = {
            "id": topic.id,
            "user_id": topic.user_id,
            "name": topic.name,
            "description": topic.description,
            "created_at": topic.created_at,
            "last_accessed": topic.last_accessed,
            "document_count": len(topic.documents)
        }
        response.append(topic_dict)
    
    return response


@router.post("", response_model=TopicResponse, status_code=status.HTTP_201_CREATED)
async def create_topic(
    topic_data: TopicCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new topic"""
    
    topic = Topic(
        user_id=current_user.id,
        name=topic_data.name,
        description=topic_data.description
    )
    
    db.add(topic)
    db.commit()
    db.refresh(topic)
    
    return {
        "id": topic.id,
        "user_id": topic.user_id,
        "name": topic.name,
        "description": topic.description,
        "created_at": topic.created_at,
        "last_accessed": topic.last_accessed,
        "document_count": 0
    }


@router.get("/{topic_id}", response_model=TopicResponse)
async def get_topic(
    topic_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific topic"""
    
    topic = db.query(Topic).filter(
        Topic.id == topic_id,
        Topic.user_id == current_user.id
    ).first()
    
    if not topic:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Topic not found"
        )
    
    return {
        "id": topic.id,
        "user_id": topic.user_id,
        "name": topic.name,
        "description": topic.description,
        "created_at": topic.created_at,
        "last_accessed": topic.last_accessed,
        "document_count": len(topic.documents)
    }


@router.put("/{topic_id}", response_model=TopicResponse)
async def update_topic(
    topic_id: int,
    topic_data: TopicUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a topic"""
    
    topic = db.query(Topic).filter(
        Topic.id == topic_id,
        Topic.user_id == current_user.id
    ).first()
    
    if not topic:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Topic not found"
        )
    
    # Update fields
    if topic_data.name is not None:
        topic.name = topic_data.name
    if topic_data.description is not None:
        topic.description = topic_data.description
    
    db.commit()
    db.refresh(topic)
    
    return {
        "id": topic.id,
        "user_id": topic.user_id,
        "name": topic.name,
        "description": topic.description,
        "created_at": topic.created_at,
        "last_accessed": topic.last_accessed,
        "document_count": len(topic.documents)
    }


@router.delete("/{topic_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_topic(
    topic_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a topic"""
    
    topic = db.query(Topic).filter(
        Topic.id == topic_id,
        Topic.user_id == current_user.id
    ).first()
    
    if not topic:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Topic not found"
        )
    
    db.delete(topic)
    db.commit()
    
    return None
