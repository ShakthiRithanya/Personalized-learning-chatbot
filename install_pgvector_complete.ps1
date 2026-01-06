# pgvector Installation Script for PostgreSQL 16
# Run this script as Administrator

Write-Host "Installing pgvector for PostgreSQL 16..." -ForegroundColor Cyan
Write-Host ""

# Download URL
$url = "https://github.com/andreiramani/pgvector_pgsql_windows/releases/download/0.8.1_16/vector.v0.8.1-pg16.zip"
$zipFile = "$PSScriptRoot\pgvector.zip"
$extractPath = "$PSScriptRoot\pgvector_extracted"

# Download
Write-Host "Downloading pgvector..." -ForegroundColor Yellow
try {
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -Uri $url -OutFile $zipFile -UseBasicParsing
    Write-Host "Downloaded successfully" -ForegroundColor Green
}
catch {
    Write-Host "Download failed: $_" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please download manually from:" -ForegroundColor Yellow
    Write-Host $url
    Write-Host ""
    Write-Host "Then extract and run the installation part of this script" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit
}

# Extract
Write-Host "Extracting files..." -ForegroundColor Yellow
Expand-Archive -Path $zipFile -DestinationPath $extractPath -Force
Write-Host "Extracted" -ForegroundColor Green

# Install
Write-Host "Installing to PostgreSQL..." -ForegroundColor Yellow
$pgPath = "C:\Program Files\PostgreSQL\16"

try {
    # Copy DLL files
    Copy-Item "$extractPath\lib\*.dll" "$pgPath\lib\" -Force
    Write-Host "  Copied DLL files" -ForegroundColor Green
    
    # Copy extension files
    Copy-Item "$extractPath\share\extension\*" "$pgPath\share\extension\" -Force
    Write-Host "  Copied extension files" -ForegroundColor Green
    
    Write-Host "Installation complete!" -ForegroundColor Green
}
catch {
    Write-Host "Installation failed: $_" -ForegroundColor Red
    Write-Host "Please run this script as Administrator" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit
}

# Enable extension in database
Write-Host ""
Write-Host "Enabling extension in database..." -ForegroundColor Yellow
$env:PGPASSWORD = 'Fantasy@07'
try {
    & "$pgPath\bin\psql.exe" -U postgres -d rag_learning -c "CREATE EXTENSION IF NOT EXISTS vector;"
    Write-Host "Extension enabled!" -ForegroundColor Green
}
catch {
    Write-Host "Could not enable extension automatically" -ForegroundColor Yellow
    Write-Host "Please run this command manually:" -ForegroundColor Yellow
    Write-Host 'psql -U postgres -d rag_learning -c "CREATE EXTENSION vector;"' -ForegroundColor Cyan
}

# Cleanup
Write-Host ""
Write-Host "Cleaning up..." -ForegroundColor Yellow
Remove-Item $zipFile -Force -ErrorAction SilentlyContinue
Remove-Item $extractPath -Recurse -Force -ErrorAction SilentlyContinue

Write-Host ""
Write-Host "pgvector installation complete!" -ForegroundColor Green
Write-Host ""
Read-Host "Press Enter to continue"
