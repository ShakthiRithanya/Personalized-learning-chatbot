"""
Chat API routes - Core RAG functionality
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.topic import Topic
from app.models.preference import UserPreference
from app.models.conversation import Conversation, Message
from app.schemas import ChatQuery, ChatResponse, SourceCitation
from app.services.rag import rag_service
from app.services.llm import llm_service

router = APIRouter()


@router.post("/query", response_model=ChatResponse)
async def chat_query(
    query: ChatQuery,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Process a chat query using RAG"""
    
    # Verify topic ownership
    topic = db.query(Topic).filter(
        Topic.id == query.topic_id,
        Topic.user_id == current_user.id
    ).first()
    
    if not topic:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Topic not found"
        )
    
    # Update topic last accessed
    topic.last_accessed = datetime.utcnow()
    
    # Get or create conversation
    if query.conversation_id:
        conversation = db.query(Conversation).filter(
            Conversation.id == query.conversation_id,
            Conversation.user_id == current_user.id
        ).first()
        
        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found"
            )
    else:
        # Create new conversation
        conversation = Conversation(
            user_id=current_user.id,
            topic_id=query.topic_id
        )
        db.add(conversation)
        db.flush()
    
    # Get conversation history
    history_messages = db.query(Message).filter(
        Message.conversation_id == conversation.id
    ).order_by(Message.timestamp.desc()).limit(10).all()
    
    conversation_history = [
        {"role": msg.role, "content": msg.content}
        for msg in reversed(history_messages)
    ]
    
    # Save user message
    user_message = Message(
        conversation_id=conversation.id,
        role="user",
        content=query.query,
        sources=[]
    )
    db.add(user_message)
    
    # Perform semantic search
    retrieved_chunks = rag_service.semantic_search(
        db=db,
        query=query.query,
        topic_id=query.topic_id
    )
    
    # Build context from retrieved chunks
    context = rag_service.build_context(retrieved_chunks)
    
    # Extract citations
    citations = rag_service.extract_citations(retrieved_chunks)
    
    # Get user preferences
    preferences = db.query(UserPreference).filter(
        UserPreference.user_id == current_user.id
    ).first()
    
    # Generate answer using LLM
    answer = llm_service.generate_answer(
        query=query.query,
        context=context,
        user_preferences=preferences,
        conversation_history=conversation_history
    )
    
    # Generate follow-up questions
    follow_ups = llm_service.generate_follow_up_questions(
        query=query.query,
        answer=answer,
        context=context
    )
    
    # Save assistant message
    assistant_message = Message(
        conversation_id=conversation.id,
        role="assistant",
        content=answer,
        sources=citations
    )
    db.add(assistant_message)
    
    db.commit()
    db.refresh(assistant_message)
    
    return ChatResponse(
        conversation_id=conversation.id,
        message_id=assistant_message.id,
        answer=answer,
        sources=[SourceCitation(**c) for c in citations],
        follow_up_questions=follow_ups,
        timestamp=assistant_message.timestamp
    )


@router.get("/conversations", response_model=List[dict])
async def get_conversations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all conversations for the current user"""
    
    conversations = db.query(Conversation).filter(
        Conversation.user_id == current_user.id
    ).order_by(Conversation.created_at.desc()).all()
    
    result = []
    for conv in conversations:
        # Get first message as preview
        first_message = db.query(Message).filter(
            Message.conversation_id == conv.id,
            Message.role == "user"
        ).first()
        
        result.append({
            "id": conv.id,
            "topic_id": conv.topic_id,
            "topic_name": conv.topic.name,
            "created_at": conv.created_at,
            "preview": first_message.content[:100] if first_message else "",
            "message_count": len(conv.messages)
        })
    
    return result


@router.get("/conversations/{conversation_id}", response_model=dict)
async def get_conversation(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific conversation with all messages"""
    
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == current_user.id
    ).first()
    
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )
    
    messages = db.query(Message).filter(
        Message.conversation_id == conversation_id
    ).order_by(Message.timestamp).all()
    
    return {
        "id": conversation.id,
        "topic_id": conversation.topic_id,
        "topic_name": conversation.topic.name,
        "created_at": conversation.created_at,
        "messages": [
            {
                "id": msg.id,
                "role": msg.role,
                "content": msg.content,
                "sources": msg.sources,
                "timestamp": msg.timestamp
            }
            for msg in messages
        ]
    }
