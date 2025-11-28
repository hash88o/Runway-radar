# SME Analytics System

A comprehensive analytics platform for small-to-medium enterprises (grocery stores) that processes transaction data from CSV, PDF, or Excel files, analyzes spending patterns, calculates profit/loss, identifies top-selling items, and provides visual insights for inventory management and marketing decisions.

## Features

### Core Functionality
- **File Upload & Processing**: Support for CSV, PDF, and Excel files with robust parsing
- **Transaction Management**: Store, retrieve, and manage transaction data
- **Analytics Dashboard**: Comprehensive analytics with visualizations
- **Business Insights**: AI-generated actionable recommendations
- **Profit/Loss Analysis**: Detailed P&L statements with time-series analysis

### Security & Compliance
- JWT-based authentication and authorization
- Multi-tenant data isolation
- Input sanitization and validation
- File upload security (path traversal prevention, CSV injection protection)
- Audit trail for all data changes
- GDPR compliance features

### Edge Case Handling
- Negative values (returns/refunds)
- Zero/null price handling
- Duplicate transaction detection
- Large file processing with streaming
- Multiple date formats and encodings
- Decimal precision for financial calculations
- Empty dataset handling
- Error recovery and rollback

## Tech Stack

### Backend
- **Python 3.10+**
- **FastAPI** - Modern web framework
- **MongoDB** - NoSQL database
- **Motor** - Async MongoDB driver
- **Pandas** - Data processing
- **pdfplumber** - PDF parsing
- **openpyxl** - Excel parsing

### Frontend
- **Next.js 14** - React framework with App Router
- **TypeScript** - Type safety
- **Recharts** - Data visualization
- **Tailwind CSS** - Styling
- **Axios** - HTTP client

## Project Structure

```
sme/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py            # Configuration
│   │   ├── api/routes/          # API endpoints
│   │   ├── services/            # Business logic
│   │   ├── models/              # Data models
│   │   ├── database/            # Database connection
│   │   ├── middleware/          # Auth, rate limiting, isolation
│   │   └── utils/               # Utilities
│   └── requirements.txt
├── frontend/
│   ├── app/                     # Next.js pages
│   ├── components/              # React components
│   ├── lib/                     # API client
│   └── types/                   # TypeScript types
└── README.md
```

## Installation

### Prerequisites
- Python 3.10+
- Node.js 18+
- MongoDB 5.0+

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `.env` file:
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. Run the server:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Create `.env.local` file:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

4. Run the development server:
```bash
npm run dev
```

The application will be available at `http://localhost:3000`

## Configuration

### Environment Variables

#### Backend (.env)
```env
MONGODB_URL=mongodb://localhost:27017
MONGODB_DB_NAME=sme_analytics
SECRET_KEY=your-secret-key-change-in-production
UPLOAD_DIR=./uploads
CORS_ORIGINS=http://localhost:3000
```

#### Frontend (.env.local)
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## API Endpoints

### Upload
- `POST /api/upload` - Upload CSV/PDF/Excel file
- `GET /api/upload/{batch_id}/status` - Get upload status

### Transactions
- `GET /api/transactions` - List transactions (paginated)
- `GET /api/transactions/{id}` - Get single transaction
- `DELETE /api/transactions/{id}` - Delete transaction

### Analytics
- `GET /api/analytics/summary` - Get summary statistics
- `GET /api/analytics/top-items` - Get top selling items
- `GET /api/analytics/categories` - Get category breakdown
- `GET /api/analytics/profit-loss` - Get P&L statement
- `GET /api/analytics/insights` - Get business insights

### Health
- `GET /health` - Health check
- `GET /` - API information

## Usage

### Uploading Files

1. Navigate to the Upload page
2. Drag and drop or select a CSV, PDF, or Excel file
3. Wait for processing to complete
4. Review the results including any errors or duplicates

### Expected CSV Format

```csv
date,item_name,category,quantity,unit_price,cost_price,supplier
2024-01-15,Bread,Bakery,10,2.50,1.80,Supplier A
2024-01-15,Milk,Dairy,20,3.00,2.20,Supplier B
```

### Viewing Analytics

1. Navigate to the Analytics page
2. Select date range (optional)
3. View charts and tables showing:
   - Profit & Loss over time
   - Category breakdown
   - Top selling items
   - Business insights

## Development

### Running Tests

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

### Code Quality

```bash
# Backend linting
cd backend
ruff check .
black .

# Frontend linting
cd frontend
npm run lint
```

## Production Deployment

### Docker (Optional)

```bash
docker-compose up -d
```

### Environment Setup

1. Set `ENVIRONMENT=production` in backend `.env`
2. Set secure `SECRET_KEY`
3. Configure MongoDB connection string
4. Set up reverse proxy (nginx)
5. Enable HTTPS

## Security Considerations

- All file uploads are validated and sanitized
- Store-level data isolation enforced at middleware level
- Rate limiting on all endpoints
- Input validation and sanitization
- SQL/NoSQL injection prevention
- Path traversal prevention
- Audit logging for compliance

## License

MIT License

## Support

For issues and questions, please open an issue on the repository.
