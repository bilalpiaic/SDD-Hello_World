"""
Xero Chatbot FastAPI Backend
Main application entry point with OAuth authentication.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

# Import configuration
from app.config import get_settings
from app.database import init_db

# Import routes
from app.routes import auth_router, session_router

# Import middleware
from app.middleware import AuthMiddleware, CSRFMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    settings = get_settings()
    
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
    
    # Store settings in app state
    app.state.config = settings
    
    yield
    # Shutdown
    print("Shutting down application")


# Get settings
settings = get_settings()

# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="FastAPI backend for Xero Chatbot with OAuth authentication and AI agent integration",
    version=settings.VERSION,
    docs_url="/api/docs" if settings.ENVIRONMENT != "production" else None,
    redoc_url="/api/redoc" if settings.ENVIRONMENT != "production" else None,
    lifespan=lifespan,
)

# Configure CORS (must be first middleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add custom middleware (order matters: CSRF before Auth)
app.add_middleware(AuthMiddleware)
app.add_middleware(CSRFMiddleware)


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


# Include routers
app.include_router(auth_router)
app.include_router(session_router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.ENVIRONMENT == "development",
    )
