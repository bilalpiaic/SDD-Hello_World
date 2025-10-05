"""
Database Connection and Session Management
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Create declarative base for models
Base = declarative_base()

# Global engine and session variables
engine = None
SessionLocal = None


def init_db(database_url: str = None, **engine_kwargs):
    """
    Initialize database engine and session factory.
    
    Args:
        database_url: Database URL (if None, loads from settings)
        **engine_kwargs: Additional arguments for create_engine
    """
    global engine, SessionLocal
    
    if engine is None:
        # Import settings only when needed (avoids circular imports and test issues)
        if database_url is None:
            from app.config import settings
            database_url = settings.DATABASE_URL
            
            # Use settings defaults if not provided
            engine_kwargs.setdefault('pool_size', settings.DATABASE_POOL_SIZE)
            engine_kwargs.setdefault('max_overflow', settings.DATABASE_MAX_OVERFLOW)
            engine_kwargs.setdefault('pool_pre_ping', True)
            engine_kwargs.setdefault('echo', settings.ENVIRONMENT == "development")
        
        # Create database engine
        engine = create_engine(database_url, **engine_kwargs)
        
        # Create session factory
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    return engine


def get_db():
    """
    Dependency function to get database session.
    Use with FastAPI Depends().
    """
    if SessionLocal is None:
        # Auto-initialize if not already done (for non-test environments)
        init_db()
    
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

