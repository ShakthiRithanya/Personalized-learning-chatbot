"""
Simple database initialization - creates tables
"""
from sqlalchemy import create_engine, text, MetaData
from sqlalchemy.orm import declarative_base
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

print("Initializing database...")
print(f"Database URL: {DATABASE_URL[:50]}...")

engine = create_engine(DATABASE_URL)

# Test connection and enable pgvector
with engine.connect() as conn:
    result = conn.execute(text("SELECT version();"))
    print(f"Connected to: {result.fetchone()[0][:60]}...")
    
    try:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
        conn.commit()
        print("pgvector extension enabled")
    except Exception as e:
        print(f"Warning: {e}")

# Create tables using raw SQL for now
with engine.connect() as conn:
    # Users table
    conn.execute(text("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            email VARCHAR(255) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            onboarding_completed BOOLEAN DEFAULT FALSE
        );
    """))
    
    # User preferences
    conn.execute(text("""
        CREATE TABLE IF NOT EXISTS user_preferences (
            id SERIAL PRIMARY KEY,
            user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
            learning_style VARCHAR(50),
            pace VARCHAR(50),
            subjects_of_interest TEXT[],
            current_class_degree VARCHAR(255),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """))
    
    # Topics
    conn.execute(text("""
        CREATE TABLE IF NOT EXISTS topics (
            id SERIAL PRIMARY KEY,
            user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
            name VARCHAR(255) NOT NULL,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_accessed TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """))
    
    # Documents
    conn.execute(text("""
        CREATE TABLE IF NOT EXISTS documents (
            id SERIAL PRIMARY KEY,
            topic_id INTEGER REFERENCES topics(id) ON DELETE CASCADE,
            filename VARCHAR(255) NOT NULL,
            file_path VARCHAR(500) NOT NULL,
            file_type VARCHAR(50),
            page_count INTEGER,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """))
    
    # Document chunks with vector embeddings
    conn.execute(text("""
        CREATE TABLE IF NOT EXISTS document_chunks (
            id SERIAL PRIMARY KEY,
            document_id INTEGER REFERENCES documents(id) ON DELETE CASCADE,
            chunk_text TEXT NOT NULL,
            embedding vector(384),
            page_number INTEGER,
            chunk_index INTEGER NOT NULL,
            chunk_metadata JSONB DEFAULT '{}'
        );
    """))
    
    # Conversations
    conn.execute(text("""
        CREATE TABLE IF NOT EXISTS conversations (
            id SERIAL PRIMARY KEY,
            user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
            topic_id INTEGER REFERENCES topics(id) ON DELETE CASCADE,
            title VARCHAR(255),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_message_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """))
    
    # Messages
    conn.execute(text("""
        CREATE TABLE IF NOT EXISTS messages (
            id SERIAL PRIMARY KEY,
            conversation_id INTEGER REFERENCES conversations(id) ON DELETE CASCADE,
            role VARCHAR(50) NOT NULL,
            content TEXT NOT NULL,
            sources JSONB DEFAULT '[]',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """))
    
    # Quiz results
    conn.execute(text("""
        CREATE TABLE IF NOT EXISTS quiz_results (
            id SERIAL PRIMARY KEY,
            user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
            topic_id INTEGER REFERENCES topics(id) ON DELETE CASCADE,
            score FLOAT,
            total_questions INTEGER,
            difficulty VARCHAR(50),
            completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """))
    
    # Concept mastery
    conn.execute(text("""
        CREATE TABLE IF NOT EXISTS concept_mastery (
            id SERIAL PRIMARY KEY,
            user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
            topic_id INTEGER REFERENCES topics(id) ON DELETE CASCADE,
            concept_name VARCHAR(255) NOT NULL,
            mastery_level FLOAT DEFAULT 0.0,
            last_practiced TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            practice_count INTEGER DEFAULT 0
        );
    """))
    
    conn.commit()
    print("All tables created successfully!")

# Show created tables
with engine.connect() as conn:
    result = conn.execute(text("""
        SELECT tablename FROM pg_tables 
        WHERE schemaname = 'public'
        ORDER BY tablename;
    """))
    tables = [row[0] for row in result]
    print(f"\nCreated tables: {', '.join(tables)}")

print("\nDatabase initialization complete!")
print("You can now start the backend server!")
