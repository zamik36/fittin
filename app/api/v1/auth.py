"""
Authentication endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.responses import RedirectResponse 

from app.api.schemas import UserRegister, Token, UserResponse
from app.domain.services.auth import AuthService
from app.infrastructure.database.session import get_db
from app.infrastructure.integrations.oauth import OAuthService
from app.infrastructure.tasks import send_welcome_email_task
from app.core.config import settings

router = APIRouter(prefix="/auth", tags=["Authentication"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    session: AsyncSession = Depends(get_db)
):
    """Dependency to get current authenticated user."""
    auth_service = AuthService(session)
    user = await auth_service.get_current_user(token)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )
    
    return user


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserRegister,
    session: AsyncSession = Depends(get_db)
):
    """Register new user."""
    auth_service = AuthService(session)
    existing_user = await auth_service.get_user_by_email(user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    user = await auth_service.create_user(
        email=user_data.email,
        password=user_data.password,
        username=user_data.username,
        first_name=user_data.first_name,
        last_name=user_data.last_name
    )

    send_welcome_email_task.delay(
        to_email=user.email,
        username=user.username or user.first_name
    )
    
    tokens = auth_service.create_tokens(user)
    return tokens


@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: AsyncSession = Depends(get_db)
):
    """Login with email and password."""
    auth_service = AuthService(session)
    
    user = await auth_service.authenticate_user(
        email=form_data.username,
        password=form_data.password
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    tokens = auth_service.create_tokens(user)
    return tokens


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user=Depends(get_current_user)
):
    """Get current user information."""
    return current_user


@router.get("/vk")
async def vk_login():
    """Returns the VK authorization URL."""
    oauth_service = OAuthService("vk")
    from app.core.config import settings
    return {
        "authorization_url": oauth_service.provider.get_authorization_url(
            settings.vk_redirect_uri
        )
    }


@router.get("/vk/callback")
async def vk_callback(
    code: str,
    state: str,
    device_id: str = "default_device",
    session: AsyncSession = Depends(get_db)
):
    """VK OAuth callback."""
    oauth_service = OAuthService("vk")
    user_info = await oauth_service.authenticate(code, settings.vk_redirect_uri, device_id, state)
    
    if not user_info:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to get user information from VK."
        )
    
    email = user_info.get("email")
    if not email:
        phone = user_info.get("phone")
        if phone:
            email = f"{phone}@vk.temp"
        else:
            email = f"vk_{user_info['id']}@vk.temp"
        
        print(f"Email not provided by VK, using generated: {email}")
    
    auth_service = AuthService(session)
    
    user = await auth_service.get_user_by_oauth("vk", str(user_info["id"]))
    if not user:
        user = await auth_service.get_user_by_email(email)
        if not user:
            user = await auth_service.create_oauth_user(
                email=email,
                oauth_provider="vk",
                oauth_id=str(user_info["id"]),
                first_name=user_info.get("first_name", "VK"),
                last_name=user_info.get("last_name", "User")
            )

    tokens = auth_service.create_tokens(user)
    access_token = tokens["access_token"]
    refresh_token = tokens["refresh_token"]

    redirect_url = f"http://localhost:3001/auth/callback?access_token={access_token}&refresh_token={refresh_token}"
    return RedirectResponse(url=redirect_url)


@router.get("/yandex")
async def yandex_login():
    """Redirect to Yandex OAuth."""
    oauth_service = OAuthService("yandex")
    from app.core.config import settings
    return {
        "authorization_url": oauth_service.provider.get_authorization_url(
            settings.yandex_redirect_uri
        )
    }


@router.get("/yandex/callback", response_model=Token)
async def yandex_callback(
    code: str,
    session: AsyncSession = Depends(get_db)
):
    """Yandex OAuth callback."""
    from app.core.config import settings
    
    oauth_service = OAuthService("yandex")
    user_info = await oauth_service.authenticate(code, settings.yandex_redirect_uri)
    
    if not user_info or not user_info.get("email"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to get user information from Yandex"
        )
    
    auth_service = AuthService(session)
    
    user = await auth_service.get_user_by_oauth("yandex", str(user_info["id"]))
    
    if not user:
        user = await auth_service.get_user_by_email(user_info["email"])
        
        if not user:
            user = await auth_service.create_oauth_user(
                email=user_info["email"],
                oauth_provider="yandex",
                oauth_id=str(user_info["id"]),
                first_name=user_info.get("first_name"),
                last_name=user_info.get("last_name")
            )
    
    tokens = auth_service.create_tokens(user)

    access_token = tokens["access_token"]
    refresh_token = tokens["refresh_token"]

    redirect_url = f"http://localhost:3001/auth/callback?access_token={access_token}&refresh_token={refresh_token}"
    
    return RedirectResponse(url=redirect_url)