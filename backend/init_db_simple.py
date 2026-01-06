"""
Initialize database - Simplified version
Creates tables without pgvector extension for now
"""
import sys
from sqlalchemy import create_engine, text
from app.core.config import settings

def init_database():
    print("🗄️  Initializing database...")
    
    try:
        # Create engine
        engine = create_engine(settings.DATABASE_URL)
        
        # Test connection
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version();"))
            version = result.fetchone()[0]
            print(f"✅ Connected to: {version}")
            
            # Try to create pgvector extension
            try:
                conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
                conn.commit()
                print("✅ pgvector extension enabled")
            except Exception as e:
                print(f"⚠️  pgvector extension not available: {e}")
                print("   Continuing without vector support...")
            
            # Import models to create tables
            from app.models import Base
            
            # Create all tables
            Base.metadata.create_all(bind=engine)
            print("✅ Database tables created successfully!")
            
            # Show created tables
            result = conn.execute(text("""
                SELECT tablename FROM pg_tables 
                WHERE schemaname = 'public'
                ORDER BY tablename;
            """))
            tables = [row[0] for row in result]
            print(f"\n📊 Created tables: {', '.join(tables)}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
    
    print("\n🎉 Database initialization complete!")
    print("You can now start the backend server with: uvicorn main:app --reload")

if __name__ == "__main__":
    init_database()
