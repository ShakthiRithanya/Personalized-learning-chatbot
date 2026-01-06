# pgvector Installation Guide for PostgreSQL 16 on Windows

## Manual Installation Steps

Since automated download isn't working, please follow these steps:

### Step 1: Download pgvector

1. Open your browser and go to:
   https://github.com/pgvector/pgvector/releases

2. Find the latest release (v0.7.0 or newer)

3. Download the file for Windows PostgreSQL 16:
   Look for: `pgvector-vX.X.X-windows-x64-postgres16.zip`
   
   OR download directly from:
   https://github.com/pgvector/pgvector/releases/latest

4. Save it to: C:\Users\5530\OneDrive\Desktop\RAG\

### Step 2: Extract and Install

Once downloaded, run these commands:

```powershell
# Extract the zip file
Expand-Archive -Path "C:\Users\5530\OneDrive\Desktop\RAG\pgvector-*.zip" -DestinationPath "C:\Users\5530\OneDrive\Desktop\RAG\pgvector" -Force

# Copy files to PostgreSQL directory
Copy-Item "C:\Users\5530\OneDrive\Desktop\RAG\pgvector\*.dll" "C:\Program Files\PostgreSQL\16\lib\" -Force
Copy-Item "C:\Users\5530\OneDrive\Desktop\RAG\pgvector\*.control" "C:\Program Files\PostgreSQL\16\share\extension\" -Force
Copy-Item "C:\Users\5530\OneDrive\Desktop\RAG\pgvector\*.sql" "C:\Program Files\PostgreSQL\16\share\extension\" -Force

# Enable the extension in the database
$env:PGPASSWORD='Fantasy@07'
& "C:\Program Files\PostgreSQL\16\bin\psql.exe" -U postgres -d rag_learning -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

### Alternative: Build from Source (Advanced)

If the above doesn't work, you can build from source:
1. Install Visual Studio Build Tools
2. Clone the pgvector repository
3. Build using nmake

Let me know when you've downloaded the file and I'll help you install it!
