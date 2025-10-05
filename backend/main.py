"""
Xero Chatbot FastAPI Backend
Main application entry point with OAuth authentication.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

# Import configuration
from app.config import settings
from app.database import init_db

# Import routes (will be created in later tasks)
# from app.routes import auth, session


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    print(f"Starting {settings.APP_NAME} v{settings.VERSION}")
    print(f"Environment: {settings.ENVIRONMENT}")
    
    # Initialize database (skip if in test mode)
    import sys
    if 'pytest' not in sys.modules:
        init_db()
        print("Database initialized")
    else:
        print("Test mode detected - skipping database initialization")
    
    yield
    # Shutdown
    print("Shutting down application")


# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="FastAPI backend for Xero Chatbot with OAuth authentication and AI agent integration",
    version=settings.VERSION,
    docs_url="/api/docs" if settings.ENVIRONMENT != "production" else None,
    redoc_url="/api/redoc" if settings.ENVIRONMENT != "production" else None,
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
    }


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Xero Chatbot API",
        "version": settings.VERSION,
        "docs": "/api/docs" if settings.ENVIRONMENT != "production" else "disabled",
    }


# Include routers (will be uncommented in later tasks)
# app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
# app.include_router(session.router, prefix="/api/session", tags=["Session"])


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.ENVIRONMENT == "development",
    )
