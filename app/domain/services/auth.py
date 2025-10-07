"""
Authentication service implementing business logic.
Follows Single Responsibility and Dependency Inversion principles.
"""
from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import jwt, JWTError
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.config import settings
from app.infrastructure.database.models import User


class PasswordHasher:
    """Handles password hashing operations (Single Responsibility)."""
    
    def __init__(self):
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    def _truncate_password(self, password: str) -> str:
        """Truncate password to 72 bytes for bcrypt compatibility."""
        password_bytes = password.encode('utf-8')
        print(len(password_bytes))
        if len(password_bytes) <= 72:
            return password

        truncated_bytes = password_bytes[:72]
        
        while truncated_bytes:
            try:
                truncated_bytes.decode('utf-8')
                break
            except UnicodeDecodeError:
                truncated_bytes = truncated_bytes[:-1]
                
        return truncated_bytes.decode('utf-8')
    
    def hash_password(self, password: str) -> str:
        """Hash a password."""
        truncated_password = self._truncate_password(password)
        return self.pwd_context.hash(truncated_password)
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash."""
        truncated_password = self._truncate_password(plain_password)
        return self.pwd_context.verify(truncated_password, hashed_password)


class TokenManager:
    """Manages JWT token creation and validation (Single Responsibility)."""
    
    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Create JWT access token."""
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
        
        to_encode.update({"exp": expire, "type": "access"})
        return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    
    def create_refresh_token(self, data: dict) -> str:
        """Create JWT refresh token."""
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_expire_days)
        to_encode.update({"exp": expire, "type": "refresh"})
        return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    
    def decode_token(self, token: str) -> Optional[dict]:
        """Decode and validate JWT token."""
        try:
            payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
            return payload
        except JWTError:
            return None


class AuthService:
    """
    Authentication service coordinating auth operations.
    Implements Facade pattern for authentication complexity.
    """
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.password_hasher = PasswordHasher()
        self.token_manager = TokenManager()
    
    async def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """Authenticate user with email and password."""
        result = await self.session.execute(
            select(User).where(User.email == email)
        )
        user = result.scalars().first()
        
        if not user or not user.hashed_password:
            return None
        
        if not self.password_hasher.verify_password(password, user.hashed_password):
            return None
        
        # Update last login
        user.last_login = datetime.now(timezone.utc)
        # await self.session.commit()
        await self.session.flush()
        
        return user
    
    async def create_user(
        self,
        email: str,
        password: str,
        username: Optional[str] = None,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None
    ) -> User:
        """Create new user with hashed password."""
        hashed_password = self.password_hasher.hash_password(password)
        
        user = User(
            email=email,
            username=username,
            hashed_password=hashed_password,
            first_name=first_name,
            last_name=last_name
        )
        self.session.add(user)
        # await self.session.commit()
        await self.session.flush()
        await self.session.refresh(user)
        
        return user
    
    async def create_oauth_user(
        self,
        email: str,
        oauth_provider: str,
        oauth_id: str,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None
    ) -> User:
        """Create user from OAuth provider."""
        user = User(
            email=email,
            oauth_provider=oauth_provider,
            oauth_id=oauth_id,
            first_name=first_name,
            last_name=last_name,
            last_login=datetime.now(timezone.utc)
        )
        
        self.session.add(user)
        # await self.session.commit()
        await self.session.flush()
        await self.session.refresh(user)
        
        return user
    
    async def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        result = await self.session.execute(
            select(User).where(User.email == email)
        )
        return result.scalars().first()
    
    async def get_user_by_oauth(self, provider: str, oauth_id: str) -> Optional[User]:
        """Get user by OAuth credentials."""
        result = await self.session.execute(
            select(User).where(
                User.oauth_provider == provider,
                User.oauth_id == oauth_id
            )
        )
        return result.scalars().first()
    
    def create_tokens(self, user: User) -> dict:
        """Create access and refresh tokens for user."""
        token_data = {"sub": user.email, "user_id": user.id}
        
        return {
            "access_token": self.token_manager.create_access_token(token_data),
            "refresh_token": self.token_manager.create_refresh_token(token_data),
            "token_type": "bearer"
        }
    
    async def get_current_user(self, token: str) -> Optional[User]:
        """Get current user from token."""
        payload = self.token_manager.decode_token(token)
        
        if not payload or payload.get("type") != "access":
            return None
        
        email = payload.get("sub")
        if not email:
            return None
        
        return await self.get_user_by_email(email)