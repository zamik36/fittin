"""
OAuth integration for VK and Yandex.
Implements Factory pattern for OAuth providers.
"""
from typing import Optional, Dict
from abc import ABC, abstractmethod
import httpx
from authlib.integrations.starlette_client import OAuth
from app.core.config import settings


class OAuthProvider(ABC):
    """Abstract OAuth provider."""
    
    @abstractmethod
    async def get_user_info(self, access_token: str) -> Optional[Dict]:
        """Get user information from OAuth provider."""
        pass
    
    @abstractmethod
    def get_authorization_url(self, redirect_uri: str) -> str:
        """Get OAuth authorization URL."""
        pass


class VKOAuthProvider(OAuthProvider):
    """VK OAuth implementation."""
    
    def __init__(self):
        self.client_id = settings.vk_client_id
        self.client_secret = settings.vk_client_secret
        self.api_version = "5.131"
    
    def get_authorization_url(self, redirect_uri: str) -> str:
        """Get VK authorization URL."""
        return (
            f"https://oauth.vk.com/authorize?"
            f"client_id={self.client_id}&"
            f"redirect_uri={redirect_uri}&"
            f"response_type=code&"
            f"scope=email&"
            f"v={self.api_version}"
        )
    
    async def exchange_code_for_token(self, code: str, redirect_uri: str) -> Optional[Dict]:
        """Exchange authorization code for access token."""
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    "https://oauth.vk.com/access_token",
                    params={
                        "client_id": self.client_id,
                        "client_secret": self.client_secret,
                        "redirect_uri": redirect_uri,
                        "code": code
                    }
                )
                return response.json()
            except Exception:
                return None
    
    async def get_user_info(self, access_token: str) -> Optional[Dict]:
        """Get user info from VK."""
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    "https://api.vk.com/method/users.get",
                    params={
                        "access_token": access_token,
                        "v": self.api_version,
                        "fields": "photo_200"
                    }
                )
                data = response.json()
                if data.get("response"):
                    user_data = data["response"][0]
                    return {
                        "id": str(user_data["id"]),
                        "first_name": user_data.get("first_name"),
                        "last_name": user_data.get("last_name"),
                        "email": None
                    }
            except Exception:
                return None


class YandexOAuthProvider(OAuthProvider):
    """Yandex OAuth implementation."""
    
    def __init__(self):
        self.client_id = settings.yandex_client_id
        self.client_secret = settings.yandex_client_secret
    
    def get_authorization_url(self, redirect_uri: str) -> str:
        """Get Yandex authorization URL."""
        return (
            f"https://oauth.yandex.ru/authorize?"
            f"response_type=code&"
            f"client_id={self.client_id}&"
            f"redirect_uri={redirect_uri}"
        )
    
    async def exchange_code_for_token(self, code: str, redirect_uri: str) -> Optional[Dict]:
        """Exchange authorization code for access token."""
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    "https://oauth.yandex.ru/token",
                    data={
                        "grant_type": "authorization_code",
                        "code": code,
                        "client_id": self.client_id,
                        "client_secret": self.client_secret
                    }
                )
                return response.json()
            except Exception:
                return None
    
    async def get_user_info(self, access_token: str) -> Optional[Dict]:
        """Get user info from Yandex."""
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    "https://login.yandex.ru/info",
                    headers={"Authorization": f"OAuth {access_token}"}
                )
                data = response.json()
                return {
                    "id": data.get("id"),
                    "email": data.get("default_email"),
                    "first_name": data.get("first_name"),
                    "last_name": data.get("last_name")
                }
            except Exception:
                return None


class OAuthProviderFactory:
    """
    Factory for creating OAuth providers.
    Implements Factory pattern.
    """
    
    @staticmethod
    def create_provider(provider_name: str) -> Optional[OAuthProvider]:
        """Create OAuth provider by name."""
        providers = {
            "vk": VKOAuthProvider,
            "yandex": YandexOAuthProvider
        }
        
        provider_class = providers.get(provider_name.lower())
        if provider_class:
            return provider_class()
        return None


class OAuthService:
    """Service for OAuth authentication."""
    
    def __init__(self, provider_name: str):
        self.provider = OAuthProviderFactory.create_provider(provider_name)
        if not self.provider:
            raise ValueError(f"Unknown OAuth provider: {provider_name}")
    
    async def authenticate(self, code: str, redirect_uri: str) -> Optional[Dict]:
        """Authenticate user with OAuth code."""
        token_data = await self.provider.exchange_code_for_token(code, redirect_uri)
        if not token_data or "access_token" not in token_data:
            return None
        
        access_token = token_data["access_token"]
        
        user_info = await self.provider.get_user_info(access_token)
        if not user_info:
            return None
        
        if "email" in token_data and not user_info.get("email"):
            user_info["email"] = token_data["email"]
        
        return user_info