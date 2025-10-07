"""
Tests for orders endpoints.
"""
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import patch


class TestCreateOrder:
    """Test order creation."""
    
    async def test_create_order_from_cart(
        self,
        client: AsyncClient,
        auth_headers,
        test_product,
        test_user
    ):
        """Test creating order from cart."""
        response = await client.post(
            "/api/v1/cart",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 2}
        )
        
        with patch("app.api.v1.orders.send_order_confirmation.delay") as mock_celery_task:
            response = await client.post(
                "/api/v1/orders",
                headers=auth_headers,
                json={
                    "delivery_address": "ул. Тестовая, д. 10, кв. 5",
                    "delivery_city": "Москва",
                    "delivery_postal_code": "123456",
                    "contact_phone": "+79991234567",
                    "contact_email": test_user.email,
                    "customer_notes": "Позвонить за час до доставки"
                }
            )
            mock_celery_task.assert_called_once()
        
        assert response.status_code == 201
        data = response.json()
        assert "order_number" in data
        assert data["total_amount"] == float(test_product.price) * 2
        assert data["status"] == "pending"
        assert data["payment_status"] == "pending"
        assert "payment_url" in data
        assert len(data["items"]) == 1
    
    async def test_create_order_empty_cart(
        self,
        client: AsyncClient,
        auth_headers,
        test_user
    ):
        """Test creating order from empty cart fails."""
        response = await client.post(
            "/api/v1/orders",
            headers=auth_headers,
            json={
                "delivery_address": "ул. Тестовая, д. 10",
                "delivery_city": "Москва",
                "delivery_postal_code": "123456",
                "contact_phone": "+79991234567",
                "contact_email": test_user.email
            }
        )
        
        assert response.status_code == 400
        assert "empty" in response.json()["detail"].lower()
    
    async def test_cart_cleared_after_order(
        self,
        client: AsyncClient,
        auth_headers,
        test_product,
        test_user
    ):
        """Test cart is cleared after creating order."""
        await client.post(
            "/api/v1/cart",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 1}
        )
        
        with patch("app.api.v1.orders.send_order_confirmation.delay"):
            await client.post(
                "/api/v1/orders",
                headers=auth_headers,
                json={
                    "delivery_address": "ул. Тестовая, д. 10",
                    "delivery_city": "Москва",
                    "delivery_postal_code": "123456",
                    "contact_phone": "+79991234567",
                    "contact_email": test_user.email
                }
            )
        
        response = await client.get("/api/v1/cart", headers=auth_headers)
        data = response.json()
        assert len(data["items"]) == 0
    
    async def test_stock_decreased_after_order(
        self,
        client: AsyncClient,
        auth_headers,
        test_product,
        test_user,
        db_session: AsyncSession
    ):
        """Test product stock is decreased after order."""
        initial_stock = test_product.stock_quantity
        quantity_ordered = 3
        
        await client.post(
            "/api/v1/cart",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": quantity_ordered}
        )
        
        with patch("app.api.v1.orders.send_order_confirmation.delay"):
            await client.post(
                "/api/v1/orders",
                headers=auth_headers,
                json={
                    "delivery_address": "ул. Тестовая, д. 10",
                    "delivery_city": "Москва",
                    "delivery_postal_code": "123456",
                    "contact_phone": "+79991234567",
                    "contact_email": test_user.email
                }
            )
        
        await db_session.refresh(test_product)
        assert test_product.stock_quantity == initial_stock - quantity_ordered
    
    async def test_create_order_insufficient_stock(
        self,
        client: AsyncClient,
        auth_headers,
        test_product,
        test_user,
        db_session: AsyncSession
    ):
        """Test creating order with insufficient stock fails."""
        test_product.stock_quantity = 1
        await db_session.flush()
        
        await client.post(
            "/api/v1/cart",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 1}
        )
        
        test_product.stock_quantity = 0
        await db_session.flush()
        
        response = await client.post(
            "/api/v1/orders",
            headers=auth_headers,
            json={
                "delivery_address": "ул. Тестовая, д. 10",
                "delivery_city": "Москва",
                "delivery_postal_code": "123456",
                "contact_phone": "+79991234567",
                "contact_email": test_user.email
            }
        )
        
        assert response.status_code == 400
        assert "insufficient stock" in response.json()["detail"].lower()


class TestGetOrders:
    """Test getting orders."""
    
    async def test_get_user_orders(
        self,
        client: AsyncClient,
        auth_headers,
        test_product,
        test_user
    ):
        """Test getting user's orders."""
        await client.post(
            "/api/v1/cart",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 1}
        )
        
        await client.post(
            "/api/v1/orders",
            headers=auth_headers,
            json={
                "delivery_address": "ул. Тестовая, д. 10",
                "delivery_city": "Москва",
                "delivery_postal_code": "123456",
                "contact_phone": "+79991234567",
                "contact_email": test_user.email
            }
        )
        
        response = await client.get(
            "/api/v1/orders",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["total_amount"] == float(test_product.price)
    
    async def test_get_order_by_id(
        self,
        client: AsyncClient,
        auth_headers,
        test_product,
        test_user
    ):
        """Test getting specific order."""
        await client.post(
            "/api/v1/cart",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 1}
        )
        
        create_response = await client.post(
            "/api/v1/orders",
            headers=auth_headers,
            json={
                "delivery_address": "ул. Тестовая, д. 10",
                "delivery_city": "Москва",
                "delivery_postal_code": "123456",
                "contact_phone": "+79991234567",
                "contact_email": test_user.email
            }
        )
        
        order_id = create_response.json()["id"]
        
        response = await client.get(
            f"/api/v1/orders/{order_id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == order_id
    
    async def test_get_other_user_order_fails(
        self,
        client: AsyncClient,
        db_session: AsyncSession,
        test_user
    ):
        """Test user cannot access other user's orders."""
        from app.infrastructure.database.models import User, Order
        from app.domain.services.auth import PasswordHasher
        
        hasher = PasswordHasher()
        other_user = User(
            email="other@example.com",
            username="otheruser",
            hashed_password=hasher.hash_password("password123"),
            is_active=True
        )
        db_session.add(other_user)
        await db_session.flush()
        await db_session.refresh(other_user)
        
        order = Order(
            order_number="TEST-001",
            user_id=other_user.id,
            total_amount=100000,
            delivery_address="Test address",
            delivery_city="Moscow",
            delivery_postal_code="123456",
            contact_phone="+79991234567",
            contact_email=other_user.email
        )
        db_session.add(order)
        await db_session.flush()
        await db_session.refresh(order)
        
        login_response = await client.post(
            "/api/v1/auth/login",
            data={"username": test_user.email, "password": "testpass123"}
        )
        token = login_response.json()["access_token"]
        
        response = await client.get(
            f"/api/v1/orders/{order.id}",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 404


class TestOrderService:
    """Test order service logic."""
    
    async def test_generate_order_number(self):
        """Test order number generation."""
        from app.domain.services.order import OrderService
        from unittest.mock import MagicMock
        
        service = OrderService(MagicMock())
        
        number1 = service._generate_order_number()
        number2 = service._generate_order_number()
        
        assert number1.startswith("ORD-")
        assert number2.startswith("ORD-")
        assert number1 != number2
    
    async def test_create_order_transaction(
        self,
        db_session: AsyncSession,
        test_user,
        test_product
    ):
        """Test order creation is transactional."""
        from app.domain.services.order import OrderService
        from app.infrastructure.repositories.cart import CartRepository
        
        cart_repo = CartRepository(db_session)
        cart = await cart_repo.get_or_create_cart(test_user.id)
        await cart_repo.add_item(cart.id, test_product.id, 2)
        
        initial_stock = test_product.stock_quantity
        
        order_service = OrderService(db_session)
        order = await order_service.create_order(
            user_id=test_user.id,
            delivery_address="Test address",
            delivery_city="Moscow",
            delivery_postal_code="123456",
            contact_phone="+79991234567",
            contact_email=test_user.email
        )
        
        assert order is not None
        assert order.total_amount == test_product.price * 2
        
        await db_session.refresh(test_product)
        assert test_product.stock_quantity == initial_stock - 2
        
        items = await cart_repo.get_cart_items(cart.id)
        assert len(items) == 0
    
    async def test_get_order_items(
        self,
        db_session: AsyncSession,
        test_user,
        test_product
    ):
        """Test getting order items."""
        from app.domain.services.order import OrderService
        from app.infrastructure.repositories.cart import CartRepository
        
        cart_repo = CartRepository(db_session)
        cart = await cart_repo.get_or_create_cart(test_user.id)
        await cart_repo.add_item(cart.id, test_product.id, 3)
        
        order_service = OrderService(db_session)
        order = await order_service.create_order(
            user_id=test_user.id,
            delivery_address="Test",
            delivery_city="Moscow",
            delivery_postal_code="123456",
            contact_phone="+79991234567",
            contact_email=test_user.email
        )
        
        items = await order_service.get_order_items(order.id)
        assert len(items) == 1
        assert items[0].product_id == test_product.id
        assert items[0].quantity == 3
        assert items[0].price_at_purchase == test_product.price


class TestOrderValidation:
    """Test order validation."""
    
    async def test_order_invalid_phone(
        self,
        client: AsyncClient,
        auth_headers,
        test_product,
        test_user
    ):
        """Test order with invalid phone fails."""
        await client.post(
            "/api/v1/cart",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 1}
        )
        
        response = await client.post(
            "/api/v1/orders",
            headers=auth_headers,
            json={
                "delivery_address": "ул. Тестовая, д. 10",
                "delivery_city": "Москва",
                "delivery_postal_code": "123456",
                "contact_phone": "invalid-phone",
                "contact_email": test_user.email
            }
        )
        
        assert response.status_code == 422
    
    async def test_order_short_address(
        self,
        client: AsyncClient,
        auth_headers,
        test_user
    ):
        """Test order with too short address fails."""
        response = await client.post(
            "/api/v1/orders",
            headers=auth_headers,
            json={
                "delivery_address": "Short",
                "delivery_city": "М",
                "delivery_postal_code": "12",
                "contact_phone": "+79991234567",
                "contact_email": test_user.email
            }
        )
        
        assert response.status_code == 422
    
    async def test_order_unauthorized(self, client: AsyncClient, test_user):
        """Test creating order without auth fails."""
        response = await client.post(
            "/api/v1/orders",
            json={
                "delivery_address": "ул. Тестовая, д. 10",
                "delivery_city": "Москва",
                "delivery_postal_code": "123456",
                "contact_phone": "+79991234567",
                "contact_email": test_user.email
            }
        )
        
        assert response.status_code == 401


class TestOrderHistory:
    """Test order history."""
    
    async def test_get_orders_pagination(
        self,
        client: AsyncClient,
        auth_headers,
        test_products,
        test_user
    ):
        """Test orders pagination."""
        for i in range(3):
            await client.post(
                "/api/v1/cart",
                headers=auth_headers,
                json={"product_id": test_products[i].id, "quantity": 1}
            )
            
            await client.post(
                "/api/v1/orders",
                headers=auth_headers,
                json={
                    "delivery_address": f"ул. Тестовая, д. {i+10}",
                    "delivery_city": "Москва",
                    "delivery_postal_code": "123456",
                    "contact_phone": "+79991234567",
                    "contact_email": test_user.email
                }
            )
        
        response = await client.get(
            "/api/v1/orders",
            headers=auth_headers,
            params={"limit": 10}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
        
        response = await client.get(
            "/api/v1/orders",
            headers=auth_headers,
            params={"limit": 2}
        )
        
        data = response.json()
        assert len(data) == 2
    
    async def test_orders_sorted_by_date(
        self,
        client: AsyncClient,
        auth_headers,
        test_products,
        test_user
    ):
        """Test orders are sorted by creation date (newest first)."""
        order_ids = []
        for product in test_products[:3]:
            await client.post(
                "/api/v1/cart",
                headers=auth_headers,
                json={"product_id": product.id, "quantity": 1}
            )
            
            response = await client.post(
                "/api/v1/orders",
                headers=auth_headers,
                json={
                    "delivery_address": "ул. Тестовая, д. 10",
                    "delivery_city": "Москва",
                    "delivery_postal_code": "123456",
                    "contact_phone": "+79991234567",
                    "contact_email": test_user.email
                }
            )
            order_ids.append(response.json()["id"])
        
        response = await client.get(
            "/api/v1/orders",
            headers=auth_headers
        )
        
        data = response.json()
        returned_ids = [order["id"] for order in data]
        
        assert returned_ids == list(reversed(order_ids))


class TestOrderPayment:
    """Test order payment integration."""
    
    async def test_order_has_payment_url(
        self,
        client: AsyncClient,
        auth_headers,
        test_product,
        test_user
    ):
        """Test created order has payment URL."""
        await client.post(
            "/api/v1/cart",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 1}
        )
        
        response = await client.post(
            "/api/v1/orders",
            headers=auth_headers,
            json={
                "delivery_address": "ул. Тестовая, д. 10",
                "delivery_city": "Москва",
                "delivery_postal_code": "123456",
                "contact_phone": "+79991234567",
                "contact_email": test_user.email
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["payment_url"] is not None
        assert data["payment_status"] == "pending"
