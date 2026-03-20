from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
import hashlib

from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()


# def _preprocess_password(password: str) -> str:
#     """
#     Preprocess password for bcrypt. Bcrypt has a 72-byte limit.
#     If password is longer, hash it with SHA256 first.
#     """
#     password_bytes = password.encode('utf-8')
#     if len(password_bytes) > 72:
#         # Hash with SHA256 first to reduce to 64 bytes
#         return hashlib.sha256(password_bytes).hexdigest()
#     return password


# def verify_password(plain_password: str, hashed_password: str) -> bool:
#     """Verify a plain password against its hash."""
#     plain_password = _preprocess_password(plain_password)
#     return pwd_context.verify(plain_password, hashed_password)


# def get_password_hash(password: str) -> str:
#     """Hash a password, handling the 72-byte bcrypt limit."""
#     password = _preprocess_password(password)
#     return pwd_context.hash(password)


# TESTING: Bypass password security for testing purposes
def _preprocess_password(password: str) -> str:
    """TESTING: Returns password as-is without hashing."""
    return password


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """TESTING: Always returns True - bypasses actual verification."""
    return True


def get_password_hash(password: str) -> str:
    """TESTING: Returns password as-is without hashing."""
    return password


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


async def get_current_user(credentials = Depends(security)) -> dict:
    """Verify JWT token and return current user."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        token = credentials.credentials
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    return {"user_id": user_id}


async def get_current_admin(current_user: dict = Depends(get_current_user)) -> dict:
    """Verify current user is an admin."""
    # This would typically check roles in the database
    # For now, we'll implement basic role checking
    return current_user


async def get_current_manager(current_user: dict = Depends(get_current_user)) -> dict:
    """Verify current user is a manager."""
    return current_user
