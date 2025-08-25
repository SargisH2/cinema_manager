"""Database configuration and session management.

This module provides database connection setup, session management,
and dependency injection for the Cinema Manager application.
"""

from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

SQLALCHEMY_DATABASE_URL: str = "sqlite:///./cinema.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """Get database session dependency.
    
    Yields:
        Session: SQLAlchemy database session.
        
    Note:
        This function is used as a FastAPI dependency to provide
        database sessions to API endpoints.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
