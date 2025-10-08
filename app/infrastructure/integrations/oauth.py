"""
OAuth integration for VK and Yandex.
Implements Factory pattern for OAuth providers.
"""
from typing import Optional, Dict, Tuple
from abc import ABC, abstractmethod
import httpx
import hashlib
import base64
import secrets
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
    """VK OAuth implementation with VK ID (новая версия)."""

    _code_verifiers: Dict[str, str] = {}

    def __init__(self):
        self.client_id = settings.vk_client_id
        self.client_secret = settings.vk_client_secret

    def _generate_pkce_codes(self) -> Tuple[str, str]:
        """Генерирует code_verifier и code_challenge для PKCE."""
        verifier = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode('utf-8').rstrip('=')
        digest = hashlib.sha256(verifier.encode('utf-8')).digest()
        challenge = base64.urlsafe_b64encode(digest).decode('utf-8').rstrip('=')
        return verifier, challenge

    def _generate_state(self) -> str:
        """Генерирует уникальную строку state."""
        return secrets.token_urlsafe(32)

    def get_authorization_url(self, redirect_uri: str) -> str:
        """Get VK ID authorization URL (новый эндпоинт)."""
        state = self._generate_state()
        code_verifier, code_challenge = self._generate_pkce_codes()

        VKOAuthProvider._code_verifiers[state] = code_verifier

        return (
            f"https://id.vk.ru/authorize?"
            f"response_type=code&"
            f"client_id={self.client_id}&"
            f"redirect_uri={redirect_uri}&"
            f"scope=email%20phone&"
            f"state={state}&"
            f"code_challenge={code_challenge}&"
            f"code_challenge_method=S256"
        )

    async def exchange_code_for_token(self, code: str, redirect_uri: str, device_id: str, state: str) -> Optional[Dict]:
        """Exchange authorization code for access token (новый API)."""
        code_verifier = VKOAuthProvider._code_verifiers.pop(state, None)
        if not code_verifier:
            print(f"VK token exchange error: No code_verifier found for state {state}")
            return None

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    "https://id.vk.ru/oauth2/auth",
                    data={
                        "grant_type": "authorization_code",
                        "code": code,
                        "code_verifier": code_verifier,
                        "client_id": self.client_id,
                        "device_id": device_id,
                        "redirect_uri": redirect_uri,
                    },
                    headers={
                        "Content-Type": "application/x-www-form-urlencoded"
                    }
                )
                response.raise_for_status()
                token_data = response.json()
                return token_data
            except Exception as e:
                print(f"VK token exchange error: {e}")
                if hasattr(e, 'response'):
                    print(f"Response: {e.response.text}")
                return None

    async def get_user_info(self, access_token: str) -> Optional[Dict]:
        """Get user info from VK ID (новый API)."""
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    "https://id.vk.ru/oauth2/user_info",
                    data={
                        "access_token": access_token,
                        "client_id": self.client_id
                    },
                    headers={
                        "Content-Type": "application/x-www-form-urlencoded"
                    }
                )
                response.raise_for_status()
                data = response.json()

                if data.get("user"):
                    user_data = data["user"]
                    return {
                        "id": str(user_data["user_id"]),
                        "first_name": user_data.get("first_name"),
                        "last_name": user_data.get("last_name"),
                        "email": user_data.get("email"),
                        "phone": user_data.get("phone"),
                        "avatar": user_data.get("avatar"),
                    }
                return None
            except Exception as e:
                print(f"VK user info error: {e}")
                if hasattr(e, 'response'):
                    print(f"Response: {e.response.text}")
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

    async def authenticate(self, code: str, redirect_uri: str, device_id: str = "default_device", state: Optional[str] = None) -> Optional[Dict]:
        """Authenticate user with OAuth code."""
        token_data = None
        if isinstance(self.provider, VKOAuthProvider):
            if not state:
                print("Error: 'state' parameter is required for VK authentication.")
                return None
            token_data = await self.provider.exchange_code_for_token(code, redirect_uri, device_id, state)
        else:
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