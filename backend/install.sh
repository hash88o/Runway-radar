#!/bin/bash
# Bash installation script for Linux/Mac
# This script installs dependencies with better error handling

echo "Installing SME Analytics Backend Dependencies..."

# Check Python version
echo "Python version: $(python3 --version)"

# Upgrade pip first
echo ""
echo "Upgrading pip..."
python3 -m pip install --upgrade pip

# Install core dependencies first (these usually have pre-built wheels)
echo ""
echo "Installing core dependencies..."
python3 -m pip install fastapi uvicorn motor pymongo --no-cache-dir

# Install pandas with pre-built wheels only (avoids building from source)
echo ""
echo "Installing pandas (pre-built wheels only)..."
python3 -m pip install pandas --only-binary :all: --no-cache-dir

# Install remaining dependencies
echo ""
echo "Installing remaining dependencies..."
python3 -m pip install python-multipart pydantic pydantic-settings --no-cache-dir
python3 -m pip install pdfplumber openpyxl --no-cache-dir
python3 -m pip install python-dateutil chardet --no-cache-dir
python3 -m pip install python-jose[cryptography] passlib[bcrypt] --no-cache-dir

echo ""
echo "Installation complete!"
echo "Verifying installation..."

# Verify installation
python3 -c "import fastapi; import pandas; import motor; print('✓ All imports successful!')"

if [ $? -eq 0 ]; then
    echo ""
    echo "✓ Installation verified successfully!"
else
    echo ""
    echo "✗ Installation verification failed. Please check errors above."
fi
