"""
Database initialization script
Creates all tables and enables pgvector extension
"""
from sqlalchemy import text
from app.core.database import engine, Base
from app.models import *  # Import all models


def init_db():
    """Initialize database with pgvector extension and create all tables"""
    print("🔧 Initializing database...")
    
    # Enable pgvector extension
    with engine.connect() as conn:
        try:
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
            conn.commit()
            print("✅ pgvector extension enabled")
        except Exception as e:
            print(f"⚠️  Warning: Could not enable pgvector extension: {e}")
            print("   Make sure PostgreSQL has pgvector installed")
    
    # Create all tables
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ All tables created successfully")
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        raise
    
    print("🎉 Database initialization complete!")


if __name__ == "__main__":
    init_db()
