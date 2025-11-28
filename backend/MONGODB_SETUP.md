# MongoDB Setup Guide

## The Problem

The error `No connection could be made because the target machine actively refused it` means MongoDB is not running on your computer.

## Solution 1: Install and Start MongoDB (Recommended)

### Windows Installation

1. **Download MongoDB Community Server**
   - Go to: https://www.mongodb.com/try/download/community
   - Select: Windows, MSI package
   - Download and run the installer

2. **Installation Options**
   - Choose "Complete" installation
   - Install as a Windows Service (recommended)
   - Install MongoDB Compass (GUI tool - optional but helpful)

3. **Verify Installation**
   ```powershell
   # Check if MongoDB service is running
   Get-Service MongoDB

   # If not running, start it
   Start-Service MongoDB
   ```

4. **Test Connection**
   ```powershell
   # Test MongoDB connection
   mongosh
   # Or if mongosh is not in PATH:
   "C:\Program Files\MongoDB\Server\7.0\bin\mongosh.exe"
   ```

### Manual Start (If Not Installed as Service)

If MongoDB is installed but not running as a service:

```powershell
# Navigate to MongoDB bin directory (adjust version number)
cd "C:\Program Files\MongoDB\Server\7.0\bin"

# Start MongoDB
.\mongod.exe --dbpath "C:\data\db"
```

**Note:** Create the data directory first:
```powershell
mkdir C:\data\db
```

## Solution 2: Use MongoDB Atlas (Cloud - No Local Installation)

If you don't want to install MongoDB locally:

1. **Sign up for MongoDB Atlas** (Free tier available)
   - Go to: https://www.mongodb.com/cloud/atlas/register

2. **Create a Free Cluster**
   - Choose free tier (M0)
   - Select a region close to you
   - Create cluster (takes a few minutes)

3. **Get Connection String**
   - Click "Connect" on your cluster
   - Choose "Connect your application"
   - Copy the connection string
   - Replace `<password>` with your database user password

4. **Update .env File**
   ```env
   MONGODB_URL=mongodb+srv://username:password@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
   MONGODB_DB_NAME=sme_analytics
   ```

5. **Whitelist Your IP**
   - In Atlas, go to Network Access
   - Add your current IP address (or 0.0.0.0/0 for development)

## Solution 3: Use Docker (If You Have Docker)

```powershell
# Pull MongoDB image
docker pull mongo

# Run MongoDB container
docker run -d -p 27017:27017 --name mongodb mongo

# Verify it's running
docker ps
```

## Verify MongoDB is Running

### Method 1: Check Service (Windows)
```powershell
Get-Service MongoDB
```

### Method 2: Test Connection
```powershell
# Try connecting with mongosh
mongosh

# Or test with Python
python -c "from pymongo import MongoClient; MongoClient('mongodb://localhost:27017').admin.command('ping')"
```

### Method 3: Check Port
```powershell
# Check if port 27017 is listening
netstat -an | findstr 27017
```

## Common Issues

### Issue: MongoDB Service Won't Start

**Solution:**
```powershell
# Check MongoDB logs
Get-Content "C:\Program Files\MongoDB\Server\7.0\log\mongod.log" -Tail 50

# Common fixes:
# 1. Check if data directory exists and has permissions
# 2. Check if another MongoDB instance is running
# 3. Reinstall MongoDB service
```

### Issue: Port 27017 Already in Use

**Solution:**
```powershell
# Find what's using the port
netstat -ano | findstr :27017

# Kill the process (replace PID with actual process ID)
taskkill /PID <PID> /F
```

### Issue: Permission Denied

**Solution:**
- Run PowerShell as Administrator
- Or change MongoDB data directory to a location you have write access to

## Quick Start (After MongoDB is Running)

Once MongoDB is running:

```powershell
# In backend directory
cd C:\Users\harsh\Desktop\sme\backend

# Activate venv
.\venv\Scripts\Activate.ps1

# Start the server
uvicorn app.main:app --reload
```

You should see:
```
INFO: Application started successfully
```

## Using MongoDB Compass (GUI Tool)

MongoDB Compass is a GUI tool that makes it easy to:
- View your databases and collections
- Run queries
- See your data visually

Download from: https://www.mongodb.com/try/download/compass

Connect to: `mongodb://localhost:27017`

## Next Steps

1. **Start MongoDB** (using one of the methods above)
2. **Restart your FastAPI server**
3. **Upload sample data** via the frontend
4. **View analytics** in the dashboard

## Production Notes

For production:
- Use MongoDB Atlas (cloud) for reliability
- Set up authentication
- Configure backups
- Use connection pooling
- Monitor performance
