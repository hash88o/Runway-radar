# Network Connection Fix

## The Problem

The error `getaddrinfo failed` means your computer cannot connect to PyPI (Python Package Index) to download packages. This is a network/DNS issue.

## Quick Fixes

### 1. Check Your Internet Connection

```powershell
# Test internet connectivity
Test-NetConnection pypi.org -Port 443

# Or try pinging
ping google.com
```

If these fail, you need to:
- Connect to the internet
- Check your network settings
- Disable VPN if it's blocking connections
- Check firewall settings

### 2. Fix DNS Issues

If ping works but pip doesn't, it's a DNS problem:

**Option A: Use Google DNS**
1. Open Network Settings
2. Change DNS to: `8.8.8.8` and `8.8.4.4`
3. Restart your computer

**Option B: Use Cloudflare DNS**
1. Change DNS to: `1.1.1.1` and `1.0.0.1`
2. Restart your computer

### 3. Use a Different Package Index (Mirror)

If PyPI is blocked, use a mirror:

```powershell
# Use Tsinghua mirror (China)
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# Or use Aliyun mirror
pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/
```

### 4. Configure Proxy (If Behind Corporate Firewall)

If you're behind a corporate firewall:

```powershell
# Set proxy (replace with your proxy address)
$env:HTTP_PROXY="http://proxy.company.com:8080"
$env:HTTPS_PROXY="http://proxy.company.com:8080"

# Then try installing
pip install -r requirements.txt
```

### 5. Offline Installation (If You Have Packages)

If you have the packages downloaded elsewhere:

```powershell
# Copy packages to a folder (e.g., ./packages)
# Then install from local folder
pip install --no-index --find-links ./packages -r requirements.txt
```

## Step-by-Step Installation (Once Network is Fixed)

Once you have internet connectivity:

```powershell
# 1. Make sure you're in the backend directory
cd C:\Users\harsh\Desktop\sme\backend

# 2. Activate virtual environment (if not already)
.\venv\Scripts\Activate.ps1

# 3. Run the fixed installation script
.\install.ps1
```

Or install manually:

```powershell
# Upgrade pip
python -m pip install --upgrade pip

# Install core packages
python -m pip install fastapi uvicorn motor pymongo

# Install pandas (pre-built wheels only)
python -m pip install pandas --only-binary :all:

# Install remaining packages
python -m pip install python-multipart pydantic pydantic-settings
python -m pip install pdfplumber openpyxl
python -m pip install python-dateutil chardet
python -m pip install python-jose[cryptography] passlib[bcrypt]
```

## Verify Network Connection

Run this to test:

```powershell
# Test 1: Can you reach PyPI?
Test-NetConnection pypi.org -Port 443

# Test 2: Can pip reach PyPI?
python -m pip search fastapi 2>&1 | Select-String -Pattern "fastapi"

# Test 3: Try downloading a simple package
python -m pip install --dry-run requests
```

If all three work, you should be able to install packages.

## Still Having Issues?

1. **Check Windows Firewall**: Make sure Python/pip is allowed
2. **Check Antivirus**: Some antivirus blocks pip
3. **Try Different Network**: Use mobile hotspot to test
4. **Contact IT**: If on corporate network, ask IT to whitelist pypi.org

## Alternative: Use Conda

If pip continues to fail, try conda:

```powershell
# Install Miniconda first from: https://docs.conda.io/en/latest/miniconda.html
# Then:
conda install pandas numpy
pip install -r requirements.txt
```
