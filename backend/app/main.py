"""FastAPI application main entry point."""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pymongo.errors import ConnectionFailure

from app.config import settings
from app.database.mongodb import connect_to_mongo, close_mongo_connection
from app.database.indexes import create_indexes
from app.api.routes import upload, transactions, analytics, health, compliance
from app.utils.logger import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Starting up application...")
    try:
        await connect_to_mongo()
        await create_indexes()
        logger.info("Application started successfully")
    except Exception as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
        logger.warning("Application started but MongoDB is not available. Some features may not work.")
        logger.warning("Please ensure MongoDB is running. See MONGODB_SETUP.md for instructions.")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application...")
    try:
        await close_mongo_connection()
    except Exception:
        pass  # Ignore errors on shutdown
    logger.info("Application shut down")


app = FastAPI(
    title="SME Analytics API",
    description="Analytics system for small-to-medium enterprises",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware (must be added before routers)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Global exception handlers
@app.exception_handler(ConnectionFailure)
async def mongodb_connection_exception_handler(request: Request, exc: ConnectionFailure):
    """Handle MongoDB connection failures."""
    logger.error(f"MongoDB connection error: {exc}")
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={
            "error": "Database connection unavailable",
            "detail": "MongoDB is not available. Please check your connection string and ensure MongoDB is running.",
            "status_code": 503
        }
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle all other exceptions."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal server error",
            "detail": str(exc) if settings.debug else "An unexpected error occurred",
            "status_code": 500
        }
    )

# Include routers
app.include_router(upload.router)
app.include_router(transactions.router)
app.include_router(analytics.router)
app.include_router(health.router)
app.include_router(compliance.router)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "SME Analytics API",
        "version": "1.0.0",
        "docs": "/docs"
    }


