"""
Pytest configuration and fixtures.
"""
import pytest
import asyncio
import sys
from typing import AsyncGenerator

from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool

from app.main import app
from app.infrastructure.database.models import Base
from app.infrastructure.database.session import get_db
from app.core.config import settings

TEST_DATABASE_URL = "postgresql+asyncpg://fur_shop:fur_shop_pass@localhost:5432/fur_shop_test_db"

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for each test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Fixture that creates a new database engine and session for each test function.
    It creates all tables before the test and drops them afterwards,
    ensuring a clean state for every test.
    """
    engine = create_async_engine(TEST_DATABASE_URL, poolclass=NullPool)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session_factory = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with async_session_factory() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()

# ▲▲▲ КОНЕЦ ИЗМЕНЕНИЙ ▲▲▲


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


# Остальные фикстуры (test_user, auth_token и т.д.) остаются без изменений.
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
    await db_session.commit()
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
    await db_session.commit()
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
    
    # Add characteristics
    char1 = ProductCharacteristic(product_id=product.id, key="Размер", value="42-46")
    char2 = ProductCharacteristic(product_id=product.id, key="Цвет", value="Черный")
    db_session.add(char1)
    db_session.add(char2)
    
    await db_session.commit()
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
    
    await db_session.commit()
    
    for product in products:
        await db_session.refresh(product)
    
    return products