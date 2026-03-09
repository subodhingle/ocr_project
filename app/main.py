"""Main FastAPI application entry point."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.utils.config import settings
from app.utils.logging import setup_logging, get_logger
from app.utils.database import init_db
from app.api import api_router

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    setup_logging()
    logger.info("Starting Prescription Digitizer Backend")
    init_db()
    yield
    # Shutdown
    logger.info("Shutting down Prescription Digitizer Backend")


# Create FastAPI application
app = FastAPI(
    title="AI-Powered Medical Prescription Digitizer Backend",
    description="FastAPI backend for processing handwritten prescription images",
    version="0.1.0",
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS if settings.CORS_ORIGINS else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": "0.1.0"}


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "AI-Powered Medical Prescription Digitizer Backend",
        "version": "0.1.0",
        "docs": "/docs",
    }
