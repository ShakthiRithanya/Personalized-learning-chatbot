"""
Simple database initialization
"""
from sqlalchemy import create_engine, text
import os

# Database URL (@ in password is URL-encoded as %40)
DATABASE_URL = "postgresql://postgres:Fantasy%4007@localhost:5432/rag_learning"

def init_database():
    print("🗄️  Initializing database...")
    
    try:
        # Create engine
        engine = create_engine(DATABASE_URL)
        
        # Test connection
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version();"))
            version = result.fetchone()[0]
            print(f"✅ Connected to PostgreSQL")
            print(f"   Version: {version[:50]}...")
            
            # Try to create pgvector extension
            try:
                conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
                conn.commit()
                print("✅ pgvector extension enabled")
                has_vector = True
            except Exception as e:
                print(f"⚠️  pgvector extension not available")
                print(f"   Will continue without vector support for now")
                has_vector = False
            
            # Check user_preferences table
            print("\n📊 Checking user_preferences table:")
            result = conn.execute(text("""
                SELECT column_name, data_type, udt_name
                FROM information_schema.columns 
                WHERE table_name = 'user_preferences';
            """))
            columns = result.fetchall()
            for col in columns:
                print(f"   - {col[0]}: {col[1]} ({col[2]})")
            
            print("\n✅ Database is ready!")
            
    except Exception as e:
        print(f"❌ Error connecting to database: {e}")
        print("\nPlease check:")
        print("1. PostgreSQL is running")
        print("2. Password in DATABASE_URL is correct")
        print("3. Database 'rag_learning' exists")
        return False
    
    return True

if __name__ == "__main__":
    success = init_database()
    if success:
        print("\n🎉 Ready to start the application!")
    else:
        print("\n❌ Please fix the issues above and try again")
