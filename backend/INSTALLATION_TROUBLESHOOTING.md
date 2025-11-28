# Installation Troubleshooting Guide

## Network Connection Issues

If you're getting network errors (`getaddrinfo failed`), try these solutions:

### Option 1: Use Pre-built Wheels Only

```bash
# Install pandas with pre-built wheels only (no source builds)
pip install pandas --only-binary :all:

# Then install other requirements
pip install -r requirements.txt
```

### Option 2: Install Dependencies One by One

```bash
# Install core dependencies first
pip install fastapi uvicorn motor pymongo

# Install data processing (with wheel preference)
pip install pandas --only-binary :all:
pip install openpyxl pdfplumber

# Install remaining dependencies
pip install python-multipart pydantic pydantic-settings
pip install python-dateutil chardet
pip install python-jose[cryptography] passlib[bcrypt]
```

### Option 3: Use Conda (Alternative Package Manager)

If pip continues to fail, use conda which has better pre-built packages:

```bash
# Install conda/miniconda first, then:
conda install pandas numpy
pip install -r requirements.txt
```

### Option 4: Offline Installation

If you have no internet on the target machine:

1. On a machine with internet:
```bash
pip download -r requirements.txt -d ./packages
```

2. Transfer the `packages` folder to target machine

3. On target machine:
```bash
pip install --no-index --find-links ./packages -r requirements.txt
```

## Python Version Issues

Ensure you're using Python 3.10 or higher:

```bash
python --version  # Should be 3.10+
```

If not, install Python 3.10+ from python.org

## Missing Build Tools (Windows)

On Windows, you may need Visual C++ Build Tools:

1. Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/
2. Install "Desktop development with C++" workload
3. Restart terminal and try again

## Alternative: Use Docker

If installation continues to fail, use Docker:

```bash
# Build and run with Docker
docker-compose up -d
```

## Minimal Installation (Without Pandas)

If pandas installation fails completely, you can modify the code to use basic CSV parsing:

1. Comment out pandas imports in `app/services/file_parser.py`
2. Use Python's built-in `csv` module instead
3. This will limit functionality but allow basic CSV parsing

## Check Your Internet Connection

The error `getaddrinfo failed` usually means:
- No internet connection
- DNS resolution issues
- Firewall blocking pip

Try:
```bash
# Test internet connection
ping pypi.org

# Test DNS
nslookup pypi.org

# Try using different DNS (8.8.8.8 or 1.1.1.1)
```

## Use Different Package Index

If PyPI is blocked, try using a mirror:

```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

Or set in pip.conf:
```ini
[global]
index-url = https://pypi.tuna.tsinghua.edu.cn/simple
```

## Verify Installation

After installation, verify:

```bash
python -c "import fastapi; import pandas; import motor; print('All imports successful!')"
```

If this works, you're ready to run the application!
