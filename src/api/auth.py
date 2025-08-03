"""
Authentication module for the Credit Score API.
Provides JWT token-based authentication and rate limiting.
"""

from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import yaml
import time
from collections import defaultdict
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Security configuration
SECURITY_CONFIG = {
    "secret_key": "your-secret-key-here-change-in-production",
    "algorithm": "HS256",
    "access_token_expire_minutes": 30
}

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Token bearer
security = HTTPBearer()

# Rate limiting storage (in production, use Redis)
rate_limit_storage = defaultdict(list)


class AuthManager:
    """Authentication manager for the API."""
    
    def __init__(self, config_path: str = "config/settings.yaml"):
        """Initialize authentication manager."""
        try:
            with open(config_path, 'r') as file:
                config = yaml.safe_load(file)
                self.secret_key = config['security']['secret_key']
                self.algorithm = config['security']['algorithm']
                self.access_token_expire_minutes = config['security']['access_token_expire_minutes']
                self.rate_limit_requests = config['rate_limit']['requests_per_minute']
                self.rate_limit_burst = config['rate_limit']['burst_size']
        except Exception as e:
            logger.warning(f"Could not load config file, using defaults: {e}")
            self.secret_key = SECURITY_CONFIG["secret_key"]
            self.algorithm = SECURITY_CONFIG["algorithm"]
            self.access_token_expire_minutes = SECURITY_CONFIG["access_token_expire_minutes"]
            self.rate_limit_requests = 60
            self.rate_limit_burst = 10
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash."""
        return pwd_context.verify(plain_password, hashed_password)
    
    def get_password_hash(self, password: str) -> str:
        """Hash a password."""
        return pwd_context.hash(password)
    
    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Create a JWT access token."""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Dict[str, Any]:
        """Verify and decode a JWT token."""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            username: str = payload.get("sub")
            if username is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Could not validate credentials",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            return payload
        except JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
    
    def check_rate_limit(self, client_id: str) -> bool:
        """Check if client has exceeded rate limit."""
        current_time = time.time()
        window_start = current_time - 60  # 1 minute window
        
        # Clean old requests
        rate_limit_storage[client_id] = [
            req_time for req_time in rate_limit_storage[client_id] 
            if req_time > window_start
        ]
        
        # Check if within limits
        if len(rate_limit_storage[client_id]) >= self.rate_limit_requests:
            return False
        
        # Add current request
        rate_limit_storage[client_id].append(current_time)
        return True


# Global auth manager instance
auth_manager = AuthManager()


class User:
    """User model for authentication."""
    
    def __init__(self, username: str, hashed_password: str, role: str = "user"):
        self.username = username
        self.hashed_password = hashed_password
        self.role = role


# Mock user database (in production, use a real database)
users_db = {
    "admin": User(
        username="admin",
        hashed_password=auth_manager.get_password_hash("admin123"),
        role="admin"
    ),
    "partner1": User(
        username="partner1",
        hashed_password=auth_manager.get_password_hash("partner123"),
        role="partner"
    ),
    "partner2": User(
        username="partner2",
        hashed_password=auth_manager.get_password_hash("partner456"),
        role="partner"
    )
}


def authenticate_user(username: str, password: str) -> Optional[User]:
    """Authenticate a user with username and password."""
    user = users_db.get(username)
    if not user:
        return None
    if not auth_manager.verify_password(password, user.hashed_password):
        return None
    return user


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> User:
    """Get the current authenticated user from JWT token."""
    token = credentials.credentials
    payload = auth_manager.verify_token(token)
    username: str = payload.get("sub")
    
    if username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user = users_db.get(username)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user


def check_rate_limit_dependency(current_user: User = Depends(get_current_user)) -> bool:
    """Dependency to check rate limiting."""
    if not auth_manager.check_rate_limit(current_user.username):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded. Please try again later.",
        )
    return True


def require_admin_role(current_user: User = Depends(get_current_user)) -> User:
    """Require admin role for certain endpoints."""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return current_user


def require_partner_role(current_user: User = Depends(get_current_user)) -> User:
    """Require partner role for certain endpoints."""
    if current_user.role not in ["admin", "partner"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Partner access required",
        )
    return current_user 