# PowerShell installation script for Windows
# This script installs dependencies with better error handling

Write-Host "Installing SME Analytics Backend Dependencies..." -ForegroundColor Green

# Check Python version
$pythonVersion = python --version 2>&1
Write-Host "Python version: $pythonVersion" -ForegroundColor Cyan

# Upgrade pip first
Write-Host "`nUpgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip

# Install core dependencies first (these usually have pre-built wheels)
Write-Host "`nInstalling core dependencies..." -ForegroundColor Yellow
python -m pip install fastapi uvicorn motor pymongo --no-cache-dir

# Install pandas with pre-built wheels only (avoids building from source)
Write-Host "`nInstalling pandas (pre-built wheels only)..." -ForegroundColor Yellow
python -m pip install pandas --only-binary :all: --no-cache-dir

# Install remaining dependencies
Write-Host "`nInstalling remaining dependencies..." -ForegroundColor Yellow
python -m pip install python-multipart pydantic pydantic-settings --no-cache-dir
python -m pip install pdfplumber openpyxl --no-cache-dir
python -m pip install python-dateutil chardet --no-cache-dir
python -m pip install python-jose[cryptography] passlib[bcrypt] --no-cache-dir

Write-Host "`nInstallation complete!" -ForegroundColor Green
Write-Host "Verifying installation..." -ForegroundColor Yellow

# Verify installation
python -c "import fastapi; import pandas; import motor; print('✓ All imports successful!')"

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n✓ Installation verified successfully!" -ForegroundColor Green
} else {
    Write-Host "`n✗ Installation verification failed. Please check errors above." -ForegroundColor Red
}
