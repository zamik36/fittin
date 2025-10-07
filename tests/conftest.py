"""
Pytest configuration and fixtures.
"""
import pytest
import asyncio
from typing import AsyncGenerator

from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool

from app.main import app
from app.infrastructure.database.models import Base
from app.infrastructure.database.session import get_db
from app.infrastructure.cache.redis_cache import cache_service

TEST_DATABASE_URL = "postgresql+asyncpg://postgres:1234@localhost:5432/fur_shop_test_db"


@pytest.fixture(scope="session")
def event_loop():
    """Создает один экземпляр event loop для всей тестовой сессии."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def async_engine():
    """Создает один движок БД на всю тестовую сессию."""
    engine = create_async_engine(TEST_DATABASE_URL, poolclass=NullPool)
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        
    yield engine
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        
    await engine.dispose()


@pytest.fixture(scope="function")
async def db_session(async_engine) -> AsyncGenerator[AsyncSession, None]:
    """
    Создает новую сессию и транзакцию для каждого теста,
    откатывая транзакцию после завершения теста
    """
    connection = await async_engine.connect()
    transaction = await connection.begin()

    async_session_factory = async_sessionmaker(
        bind=connection,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    session = async_session_factory()

    try:
        yield session
    finally:
        await session.close()
        await transaction.rollback()
        await connection.close()


@pytest.fixture(scope="function")
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Create test HTTP client."""
    
    async def override_get_db():
        yield db_session
    
    app.dependency_overrides[get_db] = override_get_db
    
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


@pytest.fixture
async def test_user(db_session: AsyncSession):
    """Create test user."""
    from app.infrastructure.database.models import User
    from app.domain.services.auth import PasswordHasher
    
    hasher = PasswordHasher()
    user = User(
        email="testuser@example.com",
        username="testuser",
        hashed_password=hasher.hash_password("testpass123"),
        first_name="Test",
        last_name="User",
        is_active=True
    )
    db_session.add(user)
    await db_session.flush()
    await db_session.refresh(user)
    return user


@pytest.fixture
async def auth_token(client: AsyncClient, test_user):
    """Get authentication token for test user."""
    response = await client.post(
        "/api/v1/auth/login",
        data={
            "username": test_user.email,
            "password": "testpass123"
        }
    )
    assert response.status_code == 200
    data = response.json()
    return data["access_token"]


@pytest.fixture
async def auth_headers(auth_token: str):
    """Get authentication headers."""
    return {"Authorization": f"Bearer {auth_token}"}


@pytest.fixture
async def test_category(db_session: AsyncSession):
    """Create test category."""
    from app.infrastructure.database.models import Category
    
    category = Category(
        name="Тестовая категория",
        slug="test-category",
        description="Описание тестовой категории"
    )
    db_session.add(category)
    await db_session.flush()
    await db_session.refresh(category)
    return category


@pytest.fixture
async def test_product(db_session: AsyncSession, test_category):
    """Create test product."""
    from app.infrastructure.database.models import Product, ProductCharacteristic
    
    product = Product(
        name="Тестовая шуба",
        slug="test-shuba",
        description="Описание тестовой шубы",
        price=100000,
        category_id=test_category.id,
        stock_quantity=10,
        is_active=True
    )
    db_session.add(product)
    await db_session.flush()
    await db_session.refresh(product)
    
    char1 = ProductCharacteristic(product_id=product.id, key="Размер", value="42-46")
    char2 = ProductCharacteristic(product_id=product.id, key="Цвет", value="Черный")
    db_session.add(char1)
    db_session.add(char2)
    
    await db_session.flush()
    await db_session.refresh(product)
    return product


@pytest.fixture
async def test_products(db_session: AsyncSession, test_category):
    """Create multiple test products."""
    from app.infrastructure.database.models import Product
    
    products = []
    for i in range(5):
        product = Product(
            name=f"Тестовый товар {i+1}",
            slug=f"test-product-{i+1}",
            description=f"Описание товара {i+1}",
            price=50000 + (i * 10000),
            category_id=test_category.id,
            stock_quantity=5,
            is_active=True
        )
        db_session.add(product)
        products.append(product)
    
    await db_session.flush()
    
    for product in products:
        await db_session.refresh(product)
    
    return products


@pytest.fixture(autouse=True)
async def clear_redis_cache():
    """
    Автоматическая фикстура для очистки кэша Redis перед каждым тестом
    """
    await cache_service.connect()

    if cache_service.redis:
        await cache_service.redis.flushdb()

    await cache_service.close()