"""Authentication and authorization utilities.

This module provides authentication functionality including password hashing,
token creation and verification, and admin user authentication.
"""

from datetime import datetime, timedelta, timezone
from sqlalchemy import Column
from typing import Optional, Union
import secrets
import hashlib
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from . import models
from .database import get_db

# Configuration
SECRET_KEY: str = "secret"
ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


def get_password_hash(password: str) -> str:
    """Generate a salted hash for a password.
    
    Args:
        password: Plain text password to hash.
        
    Returns:
        str: Salted hash string in format 'salt$hash'.
    """
    salt = secrets.token_hex(16)
    hash_obj = hashlib.sha256((password + salt).encode())
    return f"{salt}${hash_obj.hexdigest()}"


def verify_password(plain_password: str, hashed_password: Union[str, Column[str]]) -> bool:
    """Verify a plain password against a stored hash.
    
    Args:
        plain_password: Plain text password to verify.
        hashed_password: Stored hash string to verify against.
        
    Returns:
        bool: True if password matches, False otherwise.
    """
    try:
        salt, stored_hash = hashed_password.split('$')
        hash_obj = hashlib.sha256((plain_password + salt).encode())
        return hash_obj.hexdigest() == stored_hash
    except:
        return False


def authenticate_admin(db: Session, username: str, password: str) -> Optional[models.Admin]:
    """Authenticate an admin user with username and password.
    
    Args:
        db: Database session.
        username: Admin username.
        password: Admin password.
        
    Returns:
        Optional[models.Admin]: Admin object if authentication successful, None otherwise.
    """
    admin = db.query(models.Admin).filter(models.Admin.username == username).first()
    if not admin:
        return None
    if not verify_password(password, admin.hashed_password):
        return None
    return admin


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a simple access token with expiration.
    
    Args:
        data: Token payload data.
        expires_delta: Optional custom expiration time.
        
    Returns:
        str: JWT-like token string.
    """
    token_data = data.copy()

    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    token_data["exp"] = expire.isoformat()

    message = f"{token_data.get('sub', '')}.{token_data['exp']}"
    signature = hashlib.sha256((message + SECRET_KEY).encode()).hexdigest()

    token = f"{message}.{signature}"
    return token


def verify_access_token(token: str) -> Optional[dict]:
    """Verify and decode an access token.
    
    Args:
        token: Token string to verify.
        
    Returns:
        Optional[dict]: Token payload if valid, None otherwise.
    """
    try:
        # Split token into message and signature
        message, signature = token.rsplit('.', 1)

        # Verify signature
        expected_signature = hashlib.sha256((message + SECRET_KEY).encode()).hexdigest()
        if signature != expected_signature:
            return None

        # Parse message: username.exp
        username, exp_str = message.split('.', 1)

        # Check expiration
        exp_time = datetime.fromisoformat(exp_str)
        if datetime.now(timezone.utc) > exp_time:
            return None

        return {"sub": username, "exp": exp_str}
    except:
        return None


async def get_current_admin(
    token: str = Depends(oauth2_scheme), 
    db: Session = Depends(get_db)
) -> models.Admin:
    """Get the current authenticated admin user.
    
    Args:
        token: Access token from request.
        db: Database session.
        
    Returns:
        models.Admin: Current authenticated admin user.
        
    Raises:
        HTTPException: If authentication fails.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    # Verify token
    payload = verify_access_token(token)
    if payload is None:
        raise credentials_exception
    
    username = payload.get("sub")
    if username is None:
        raise credentials_exception
    
    # Get admin from database
    admin = db.query(models.Admin).filter(models.Admin.username == username).first()
    if admin is None:
        raise credentials_exception
    
    return admin
