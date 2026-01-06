"""
RAG (Retrieval-Augmented Generation) service
Handles semantic search and answer generation
"""
from typing import List, Tuple, Optional
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.models.chunk import DocumentChunk
from app.models.document import Document
from app.services.embedding import embedding_service
from app.core.config import get_settings

settings = get_settings()


class RAGService:
    """Service for RAG pipeline: retrieve, re-rank, generate"""
    
    def __init__(self):
        self.embedding_service = embedding_service
    
    def semantic_search(
        self,
        db: Session,
        query: str,
        topic_id: int,
        top_k: int = None,
        similarity_threshold: float = None
    ) -> List[Tuple[DocumentChunk, float]]:
        """
        Perform semantic search over document chunks
        
        Args:
            db: Database session
            query: User's query text
            topic_id: Topic ID to search within
            top_k: Number of results to return
            similarity_threshold: Minimum similarity score
            
        Returns:
            List of tuples (chunk, similarity_score)
        """
        top_k = top_k or settings.TOP_K_RETRIEVAL
        similarity_threshold = similarity_threshold or settings.SIMILARITY_THRESHOLD
        
        # Generate query embedding
        query_embedding = self.embedding_service.encode(query)
        
        # Perform vector similarity search using pgvector
        # Using cosine distance (1 - cosine_similarity)
        sql_query = text("""
            SELECT 
                dc.id,
                dc.document_id,
                dc.chunk_text,
                dc.page_number,
                dc.chunk_index,
                dc.metadata,
                d.filename,
                d.file_type,
                1 - (dc.embedding <=> :query_embedding) as similarity
            FROM document_chunks dc
            JOIN documents d ON dc.document_id = d.id
            WHERE d.topic_id = :topic_id
            ORDER BY dc.embedding <=> :query_embedding
            LIMIT :top_k
        """)
        
        results = db.execute(
            sql_query,
            {
                "query_embedding": str(query_embedding),
                "topic_id": topic_id,
                "top_k": top_k
            }
        ).fetchall()
        
        # Filter by similarity threshold and create response
        filtered_results = []
        for row in results:
            similarity = row.similarity
            if similarity >= similarity_threshold:
                # Reconstruct chunk object
                chunk = DocumentChunk(
                    id=row.id,
                    document_id=row.document_id,
                    chunk_text=row.chunk_text,
                    page_number=row.page_number,
                    chunk_index=row.chunk_index,
                    metadata=row.metadata or {}
                )
                # Add filename to metadata for citation
                chunk.metadata['filename'] = row.filename
                chunk.metadata['file_type'] = row.file_type
                
                filtered_results.append((chunk, similarity))
        
        return filtered_results
    
    def build_context(
        self,
        chunks: List[Tuple[DocumentChunk, float]],
        max_tokens: int = 2000
    ) -> str:
        """
        Build context string from retrieved chunks
        
        Args:
            chunks: List of (chunk, similarity_score) tuples
            max_tokens: Maximum context length (approximate)
            
        Returns:
            Formatted context string
        """
        if not chunks:
            return ""
        
        context_parts = []
        current_length = 0
        
        for chunk, score in chunks:
            # Format: [Source: filename, Page X] content
            filename = chunk.metadata.get('filename', 'Unknown')
            page = chunk.page_number or 'N/A'
            
            chunk_text = f"[Source: {filename}, Page {page}]\n{chunk.chunk_text}\n"
            chunk_length = len(chunk_text.split())  # Rough token estimate
            
            if current_length + chunk_length > max_tokens:
                break
            
            context_parts.append(chunk_text)
            current_length += chunk_length
        
        return "\n---\n".join(context_parts)
    
    def extract_citations(
        self,
        chunks: List[Tuple[DocumentChunk, float]]
    ) -> List[dict]:
        """
        Extract citation information from chunks
        
        Args:
            chunks: List of (chunk, similarity_score) tuples
            
        Returns:
            List of citation dictionaries
        """
        citations = []
        
        for chunk, score in chunks:
            citation = {
                "document_id": chunk.document_id,
                "filename": chunk.metadata.get('filename', 'Unknown'),
                "page_number": chunk.page_number,
                "chunk_text": chunk.chunk_text[:200] + "..." if len(chunk.chunk_text) > 200 else chunk.chunk_text,
                "similarity_score": round(score, 3),
                "source_type": "notes"
            }
            citations.append(citation)
        
        return citations


# Global instance
rag_service = RAGService()
