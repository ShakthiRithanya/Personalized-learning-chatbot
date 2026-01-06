"""
Documents API routes
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
import os
import shutil
from pathlib import Path
from app.core.database import get_db
from app.core.security import get_current_user
from app.core.config import get_settings
from app.models.user import User
from app.models.topic import Topic
from app.models.document import Document
from app.models.chunk import DocumentChunk
from app.schemas import DocumentResponse
from app.services.document_processor import document_processor
from app.services.embedding import embedding_service

router = APIRouter()
settings = get_settings()


def get_file_type(filename: str) -> str:
    """Determine file type from extension"""
    ext = Path(filename).suffix.lower()
    
    if ext in ['.pdf']:
        return 'pdf'
    elif ext in ['.ppt', '.pptx']:
        return 'ppt'
    elif ext in ['.png', '.jpg', '.jpeg', '.gif', '.bmp']:
        return 'image'
    elif ext in ['.txt', '.md']:
        return 'text'
    else:
        raise ValueError(f"Unsupported file type: {ext}")


@router.post("/topics/{topic_id}/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    topic_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload a document to a topic"""
    
    # Verify topic ownership
    topic = db.query(Topic).filter(
        Topic.id == topic_id,
        Topic.user_id == current_user.id
    ).first()
    
    if not topic:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Topic not found"
        )
    
    # Check file size
    file.file.seek(0, 2)  # Seek to end
    file_size = file.file.tell()
    file.file.seek(0)  # Reset to beginning
    
    if file_size > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Maximum size is {settings.MAX_UPLOAD_SIZE / (1024*1024)}MB"
        )
    
    # Determine file type
    try:
        file_type = get_file_type(file.filename)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    # Create user-specific upload directory
    user_upload_dir = os.path.join(settings.UPLOAD_DIR, str(current_user.id), str(topic_id))
    os.makedirs(user_upload_dir, exist_ok=True)
    
    # Save file
    file_path = os.path.join(user_upload_dir, file.filename)
    
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error saving file: {str(e)}"
        )
    
    # Process document and extract text
    try:
        pages = document_processor.process_document(file_path, file_type)
        
        if not pages:
            # Clean up file
            os.remove(file_path)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Could not extract text from document"
            )
        
        # Create document record
        document = Document(
            topic_id=topic_id,
            filename=file.filename,
            file_path=file_path,
            file_type=file_type,
            page_count=len(pages)
        )
        
        db.add(document)
        db.flush()  # Get document ID without committing
        
        # Process and store chunks
        all_chunks = []
        for page_text, page_num in pages:
            # Chunk the text
            chunks = document_processor.chunk_text(page_text)
            
            for idx, chunk_text in enumerate(chunks):
                # Generate embedding
                embedding = embedding_service.encode(chunk_text)
                
                # Create chunk record
                chunk = DocumentChunk(
                    document_id=document.id,
                    chunk_text=chunk_text,
                    embedding=embedding,
                    page_number=page_num,
                    chunk_index=idx,
                    metadata={"page": page_num, "chunk_idx": idx}
                )
                all_chunks.append(chunk)
        
        # Bulk insert chunks
        db.bulk_save_objects(all_chunks)
        db.commit()
        db.refresh(document)
        
        return {
            "id": document.id,
            "topic_id": document.topic_id,
            "filename": document.filename,
            "file_type": document.file_type,
            "upload_date": document.upload_date,
            "page_count": document.page_count,
            "chunk_count": len(all_chunks)
        }
    
    except Exception as e:
        # Clean up on error
        db.rollback()
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing document: {str(e)}"
        )


@router.get("/topics/{topic_id}/documents", response_model=List[DocumentResponse])
async def get_documents(
    topic_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all documents for a topic"""
    
    # Verify topic ownership
    topic = db.query(Topic).filter(
        Topic.id == topic_id,
        Topic.user_id == current_user.id
    ).first()
    
    if not topic:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Topic not found"
        )
    
    documents = db.query(Document).filter(Document.topic_id == topic_id).all()
    
    response = []
    for doc in documents:
        response.append({
            "id": doc.id,
            "topic_id": doc.topic_id,
            "filename": doc.filename,
            "file_type": doc.file_type,
            "upload_date": doc.upload_date,
            "page_count": doc.page_count,
            "chunk_count": len(doc.chunks)
        })
    
    return response


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a document"""
    
    # Get document and verify ownership through topic
    document = db.query(Document).join(Topic).filter(
        Document.id == document_id,
        Topic.user_id == current_user.id
    ).first()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    # Delete file from filesystem
    if os.path.exists(document.file_path):
        os.remove(document.file_path)
    
    # Delete from database (cascades to chunks)
    db.delete(document)
    db.commit()
    
    return None
