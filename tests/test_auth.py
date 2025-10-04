"""
Tests for authentication endpoints.
"""
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession


class TestRegistration:
    """Test user registration."""
    
    async def test_register_new_user(self, client: AsyncClient):
        """Test successful user registration."""
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "newuser@example.com",
                "password": "strongpass123",
                "username": "newuser",
                "first_name": "New",
                "last_name": "User"
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
    
    async def test_register_duplicate_email(self, client: AsyncClient, test_user):
        """Test registration with duplicate email fails."""
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": test_user.email,
                "password": "password123",
                "username": "differentuser"
            }
        )
        
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"].lower()
    
    async def test_register_weak_password(self, client: AsyncClient):
        """Test registration with weak password fails."""
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "user@example.com",
                "password": "123",  # Too short
                "username": "user"
            }
        )
        
        assert response.status_code == 422  # Validation error
    
    async def test_register_invalid_email(self, client: AsyncClient):
        """Test registration with invalid email fails."""
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "not-an-email",
                "password": "password123",
                "username": "user"
            }
        )
        
        assert response.status_code == 422


class TestLogin:
    """Test user login."""
    
    async def test_login_success(self, client: AsyncClient, test_user):
        """Test successful login."""
        response = await client.post(
            "/api/v1/auth/login",
            data={
                "username": test_user.email,
                "password": "testpass123"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
    
    async def test_login_wrong_password(self, client: AsyncClient, test_user):
        """Test login with wrong password fails."""
        response = await client.post(
            "/api/v1/auth/login",
            data={
                "username": test_user.email,
                "password": "wrongpassword"
            }
        )
        
        assert response.status_code == 401
        assert "incorrect" in response.json()["detail"].lower()
    
    async def test_login_nonexistent_user(self, client: AsyncClient):
        """Test login with nonexistent user fails."""
        response = await client.post(
            "/api/v1/auth/login",
            data={
                "username": "nonexistent@example.com",
                "password": "password123"
            }
        )
        
        assert response.status_code == 401


class TestCurrentUser:
    """Test getting current user info."""
    
    async def test_get_current_user(self, client: AsyncClient, auth_headers, test_user):
        """Test getting current user info."""
        response = await client.get(
            "/api/v1/auth/me",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == test_user.email
        assert data["username"] == test_user.username
        assert data["id"] == test_user.id
    
    async def test_get_current_user_no_token(self, client: AsyncClient):
        """Test getting current user without token fails."""
        response = await client.get("/api/v1/auth/me")
        assert response.status_code == 401
    
    async def test_get_current_user_invalid_token(self, client: AsyncClient):
        """Test getting current user with invalid token fails."""
        response = await client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer invalid_token"}
        )
        assert response.status_code == 401


class TestAuthService:
    """Test authentication service logic."""
    
    async def test_password_hashing(self):
        """Test password hashing and verification."""
        from app.domain.services.auth import PasswordHasher
        
        hasher = PasswordHasher()
        password = "mysecretpassword"
        hashed = hasher.hash_password(password)
        
        assert hashed != password
        assert hasher.verify_password(password, hashed)
        assert not hasher.verify_password("wrongpassword", hashed)
    
    async def test_token_creation_and_validation(self):
        """Test JWT token creation and validation."""
        from app.domain.services.auth import TokenManager
        
        token_manager = TokenManager()
        data = {"sub": "test@example.com", "user_id": 1}
        
        access_token = token_manager.create_access_token(data)
        refresh_token = token_manager.create_refresh_token(data)
        
        assert access_token != refresh_token
        
        # Decode access token
        payload = token_manager.decode_token(access_token)
        assert payload is not None
        assert payload["sub"] == "test@example.com"
        assert payload["type"] == "access"
        
        # Decode refresh token
        payload = token_manager.decode_token(refresh_token)
        assert payload is not None
        assert payload["type"] == "refresh"
    
    async def test_create_user(self, db_session: AsyncSession):
        """Test user creation."""
        from app.domain.services.auth import AuthService
        
        auth_service = AuthService(db_session)
        user = await auth_service.create_user(
            email="new@example.com",
            password="password123",
            username="newuser"
        )
        
        assert user.id is not None
        assert user.email == "new@example.com"
        assert user.hashed_password is not None
        assert user.hashed_password != "password123"
    
    async def test_authenticate_user(self, db_session: AsyncSession, test_user):
        """Test user authentication."""
        from app.domain.services.auth import AuthService
        
        auth_service = AuthService(db_session)
        
        # Correct credentials
        user = await auth_service.authenticate_user(test_user.email, "testpass123")
        assert user is not None
        assert user.id == test_user.id
        
        # Wrong password
        user = await auth_service.authenticate_user(test_user.email, "wrongpass")
        assert user is None
        
        # Nonexistent user
        user = await auth_service.authenticate_user("nonexistent@test.com", "password")
        assert user is None
