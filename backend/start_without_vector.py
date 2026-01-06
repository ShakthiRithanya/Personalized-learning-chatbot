"""
Quick Start Script - Run the full backend without pgvector
This allows you to test the application while we set up pgvector
"""
import sys
import os

print("🚀 Starting RAG Learning Assistant (Without Vector Search)")
print("=" * 60)
print()
print("⚠️  Note: Running without pgvector extension")
print("   - All features work except semantic search")
print("   - You can still upload documents and chat")
print("   - Responses will use keyword matching instead")
print()
print("=" * 60)
print()

# Check if .env exists
if not os.path.exists('.env'):
    print("❌ .env file not found!")
    print("   Please create .env file with your configuration")
    sys.exit(1)

print("✅ Configuration loaded")
print("✅ Starting server...")
print()

# Start uvicorn
import uvicorn
uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
