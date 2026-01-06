# Install pgvector for PostgreSQL 16 on Windows

Write-Host "Installing pgvector extension for PostgreSQL 16..." -ForegroundColor Cyan

# Download pgvector precompiled binary for Windows
$pgvectorUrl = "https://github.com/pgvector/pgvector/releases/download/v0.5.1/pgvector-0.5.1-windows-x64-postgres16.zip"
$downloadPath = "$env:TEMP\pgvector.zip"
$extractPath = "$env:TEMP\pgvector"

Write-Host "Downloading pgvector..." -ForegroundColor Yellow
Invoke-WebRequest -Uri $pgvectorUrl -OutFile $downloadPath

Write-Host "Extracting..." -ForegroundColor Yellow
Expand-Archive -Path $downloadPath -DestinationPath $extractPath -Force

Write-Host "Installing to PostgreSQL..." -ForegroundColor Yellow
$pgPath = "C:\Program Files\PostgreSQL\16"

# Copy files
Copy-Item "$extractPath\vector.dll" "$pgPath\lib\" -Force
Copy-Item "$extractPath\vector.control" "$pgPath\share\extension\" -Force
Copy-Item "$extractPath\vector--*.sql" "$pgPath\share\extension\" -Force

Write-Host "✅ pgvector installed successfully!" -ForegroundColor Green
Write-Host "Now creating the extension in the database..." -ForegroundColor Yellow

# Create extension
$env:PGPASSWORD = 'Fantasy@07'
& "$pgPath\bin\psql.exe" -U postgres -d rag_learning -c "CREATE EXTENSION IF NOT EXISTS vector;"

Write-Host "✅ All done!" -ForegroundColor Green
