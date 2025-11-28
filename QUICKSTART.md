# Quick Start Guide

## Prerequisites

- Python 3.10+
- Node.js 18+
- **MongoDB 5.0+ (must be running)** - See `backend/MONGODB_SETUP.md` for installation

## Setup Steps

### 1. Start MongoDB ⚠️ REQUIRED

**MongoDB must be running before starting the backend!**

#### Option A: Install MongoDB Locally (Windows)

1. Download from: https://www.mongodb.com/try/download/community
2. Install as Windows Service
3. Verify it's running:
   ```powershell
   Get-Service MongoDB
   ```

#### Option B: Use MongoDB Atlas (Cloud - Free)

1. Sign up at: https://www.mongodb.com/cloud/atlas/register
2. Create free cluster
3. Get connection string
4. Update `backend/.env`:
   ```env
   MONGODB_URL=mongodb+srv://username:password@cluster0.xxxxx.mongodb.net/
   ```

**See `backend/MONGODB_SETUP.md` for detailed instructions.**

### 2. Backend Setup

```powershell
cd backend

# Create virtual environment (if not already created)
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies (if not already installed)
.\install.ps1
# Or manually:
pip install -r requirements.txt

# Create .env file (optional, defaults are fine for development)
# MONGODB_URL=mongodb://localhost:27017
# MONGODB_DB_NAME=sme_analytics

# Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend API will be available at: `http://localhost:8000`
API Documentation: `http://localhost:8000/docs`

### 3. Frontend Setup

```powershell
cd frontend

# Install dependencies
npm install

# Create .env.local file
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

# Start development server
npm run dev
```

Frontend will be available at: `http://localhost:3000`

### 4. Test the System

1. **Set Store ID**: 
   - Open browser DevTools (F12)
   - Go to Console
   - Run: `localStorage.setItem('store_id', 'default')`
   - Refresh the page

2. **Upload Sample Data**:
   - Navigate to `http://localhost:3000/upload`
   - Upload the sample file: `data/samples/sample_transactions.csv`
   - Wait for processing to complete

3. **View Analytics**:
   - Navigate to `http://localhost:3000/analytics`
   - View charts and metrics

## Sample CSV Format

```csv
date,item_name,category,quantity,unit_price,cost_price,supplier
2024-01-15,Bread,Bakery,10,2.50,1.80,Supplier A
2024-01-15,Milk,Dairy,20,3.00,2.20,Supplier B
```

## Troubleshooting

### MongoDB Connection Error

**Error:** `No connection could be made because the target machine actively refused it`

**Solution:**
1. Make sure MongoDB is installed and running
2. Check service: `Get-Service MongoDB`
3. Start service: `Start-Service MongoDB`
4. See `backend/MONGODB_SETUP.md` for detailed setup

### Network/Installation Errors

See `backend/INSTALLATION_TROUBLESHOOTING.md` and `backend/NETWORK_FIX.md`

### Port Already in Use

If port 8000 or 3000 is already in use:

```powershell
# Backend - use different port
uvicorn app.main:app --reload --port 8001

# Frontend - update .env.local
NEXT_PUBLIC_API_URL=http://localhost:8001
```

## API Usage

### Using cURL

```powershell
# Upload file
curl -X POST "http://localhost:8000/api/upload?store_id=default" `
  -H "X-Store-ID: default" `
  -F "file=@data/samples/sample_transactions.csv"

# Get analytics summary
curl "http://localhost:8000/api/analytics/summary?store_id=default" `
  -H "X-Store-ID: default"
```

## Next Steps

1. **Configure Store**: Set up your store information
2. **Upload Data**: Import your transaction files
3. **Explore Analytics**: Review charts and insights
4. **Customize**: Adjust date ranges and filters
5. **Generate Reports**: Export data for analysis

## Production Deployment

For production deployment:

1. Set `ENVIRONMENT=production` in backend `.env`
2. Use strong `SECRET_KEY` (generate with: `python -c "import secrets; print(secrets.token_urlsafe(32))"`)
3. Configure MongoDB connection string for production database
4. Set up reverse proxy (nginx) with HTTPS
5. Configure proper CORS origins
6. Set up monitoring and logging

## Support

For issues or questions:
- MongoDB setup: See `backend/MONGODB_SETUP.md`
- Installation issues: See `backend/INSTALLATION_TROUBLESHOOTING.md`
- Network issues: See `backend/NETWORK_FIX.md`
- API Documentation: `http://localhost:8000/docs`