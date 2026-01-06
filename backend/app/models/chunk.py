from sqlalchemy import Column, Integer, String, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
try:
    from pgvector.sqlalchemy import Vector
except ImportError:
    # Fallback if pgvector not available
    from sqlalchemy import LargeBinary as Vector
from app.core.database import Base


class DocumentChunk(Base):
    __tablename__ = "document_chunks"
    
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    chunk_text = Column(Text, nullable=False)
    embedding = Column(Vector(384))  # Dimension for all-MiniLM-L6-v2
    page_number = Column(Integer)
    chunk_index = Column(Integer, nullable=False)
    chunk_metadata = Column(JSON, default=dict)  # Renamed from metadata to avoid conflict
    
    # Relationship
    document = relationship("Document", back_populates="chunks")
