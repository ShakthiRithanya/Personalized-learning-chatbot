# RAG Learning Assistant - Quick Setup Script
# This script helps you get started quickly

Write-Host "🎓 RAG Learning Assistant - Setup Helper" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is installed
Write-Host "Checking prerequisites..." -ForegroundColor Yellow
$dockerInstalled = Get-Command docker -ErrorAction SilentlyContinue
if (-not $dockerInstalled) {
    Write-Host "❌ Docker is not installed!" -ForegroundColor Red
    Write-Host "Please install Docker Desktop from: https://www.docker.com/products/docker-desktop" -ForegroundColor Yellow
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit
}

Write-Host "✅ Docker is installed" -ForegroundColor Green
Write-Host ""

# Check if .env file exists
if (-not (Test-Path ".env")) {
    Write-Host "Creating .env file from template..." -ForegroundColor Yellow
    Copy-Item ".env.docker" ".env"
    Write-Host "✅ .env file created" -ForegroundColor Green
    Write-Host ""
    
    Write-Host "⚠️  IMPORTANT: You need to add your API keys to .env file" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Required:" -ForegroundColor Cyan
    Write-Host "  1. GEMINI_API_KEY - Get it from: https://makersuite.google.com/app/apikey" -ForegroundColor White
    Write-Host ""
    Write-Host "Optional:" -ForegroundColor Cyan
    Write-Host "  2. SERP_API_KEY - Get it from: https://serpapi.com/ (for web search)" -ForegroundColor White
    Write-Host ""
    
    $openEnv = Read-Host "Do you want to open .env file now? (y/n)"
    if ($openEnv -eq "y" -or $openEnv -eq "Y") {
        notepad .env
        Write-Host ""
        Write-Host "Please add your GEMINI_API_KEY and save the file" -ForegroundColor Yellow
        Read-Host "Press Enter when done"
    }
} else {
    Write-Host "✅ .env file already exists" -ForegroundColor Green
}

Write-Host ""
Write-Host "Choose an option:" -ForegroundColor Cyan
Write-Host "1. Start with Docker (Recommended - Everything in containers)" -ForegroundColor White
Write-Host "2. Manual setup (Development mode)" -ForegroundColor White
Write-Host "3. Exit" -ForegroundColor White
Write-Host ""

$choice = Read-Host "Enter your choice (1-3)"

switch ($choice) {
    "1" {
        Write-Host ""
        Write-Host "🐳 Starting Docker containers..." -ForegroundColor Cyan
        Write-Host "This will:" -ForegroundColor Yellow
        Write-Host "  - Build backend and frontend images" -ForegroundColor White
        Write-Host "  - Start PostgreSQL with pgvector" -ForegroundColor White
        Write-Host "  - Initialize the database" -ForegroundColor White
        Write-Host "  - Start all services" -ForegroundColor White
        Write-Host ""
        Write-Host "This may take a few minutes on first run..." -ForegroundColor Yellow
        Write-Host ""
        
        docker-compose up --build
        
        Write-Host ""
        Write-Host "🎉 Application is running!" -ForegroundColor Green
        Write-Host ""
        Write-Host "Access the application at:" -ForegroundColor Cyan
        Write-Host "  Frontend: http://localhost" -ForegroundColor White
        Write-Host "  Backend API: http://localhost:8000" -ForegroundColor White
        Write-Host "  API Docs: http://localhost:8000/docs" -ForegroundColor White
        Write-Host ""
    }
    
    "2" {
        Write-Host ""
        Write-Host "📖 Manual Setup Instructions" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "Please follow the detailed guide in SETUP_AND_TEST.md" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "Quick summary:" -ForegroundColor Cyan
        Write-Host "1. Install PostgreSQL with pgvector" -ForegroundColor White
        Write-Host "2. Install Tesseract OCR" -ForegroundColor White
        Write-Host "3. Set up backend:" -ForegroundColor White
        Write-Host "   cd backend" -ForegroundColor Gray
        Write-Host "   python -m venv venv" -ForegroundColor Gray
        Write-Host "   venv\Scripts\activate" -ForegroundColor Gray
        Write-Host "   pip install -r requirements.txt" -ForegroundColor Gray
        Write-Host "   python init_db.py" -ForegroundColor Gray
        Write-Host "   uvicorn main:app --reload" -ForegroundColor Gray
        Write-Host ""
        Write-Host "4. Set up frontend (in new terminal):" -ForegroundColor White
        Write-Host "   cd frontend" -ForegroundColor Gray
        Write-Host "   npm install" -ForegroundColor Gray
        Write-Host "   npm run dev" -ForegroundColor Gray
        Write-Host ""
    }
    
    "3" {
        Write-Host "Goodbye! 👋" -ForegroundColor Cyan
        exit
    }
    
    default {
        Write-Host "Invalid choice. Exiting." -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "📚 Additional Resources:" -ForegroundColor Cyan
Write-Host "  - README.md - Project overview" -ForegroundColor White
Write-Host "  - QUICKSTART.md - Quick setup guide" -ForegroundColor White
Write-Host "  - SETUP_AND_TEST.md - Complete testing guide" -ForegroundColor White
Write-Host "  - PROJECT_COMPLETE.md - Full feature list" -ForegroundColor White
Write-Host ""

Read-Host "Press Enter to exit"
