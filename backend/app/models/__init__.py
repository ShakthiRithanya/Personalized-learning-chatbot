# Import all models for Alembic
from app.models.user import User
from app.models.preference import UserPreference
from app.models.topic import Topic
from app.models.document import Document
from app.models.chunk import DocumentChunk
from app.models.conversation import Conversation, Message
from app.models.learning import QuizResult, ConceptMastery

__all__ = [
    "User",
    "UserPreference",
    "Topic",
    "Document",
    "DocumentChunk",
    "Conversation",
    "Message",
    "QuizResult",
    "ConceptMastery",
]
