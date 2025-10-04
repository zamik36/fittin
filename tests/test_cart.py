"""
Tests for cart endpoints.
"""
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession


class TestGetCart:
    """Test getting cart."""
    
    async def test_get_empty_cart(
        self,
        client: AsyncClient,
        auth_headers
    ):
        """Test getting empty cart."""
        response = await client.get(
            "/api/v1/cart",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["items"] == []
        assert data["total"] == 0
        assert data["items_count"] == 0
    
    async def test_get_cart_unauthorized(self, client: AsyncClient):
        """Test getting cart without authentication fails."""
        response = await client.get("/api/v1/cart")
        assert response.status_code == 401


class TestAddToCart:
    """Test adding items to cart."""
    
    async def test_add_product_to_cart(
        self,
        client: AsyncClient,
        auth_headers,
        test_product
    ):
        """Test adding product to cart."""
        response = await client.post(
            "/api/v1/cart",
            headers=auth_headers,
            json={
                "product_id": test_product.id,
                "quantity": 2
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 1
        assert data["items"][0]["product_id"] == test_product.id
        assert data["items"][0]["quantity"] == 2
        assert data["items_count"] == 1
        assert data["total"] == float(test_product.price) * 2
    
    async def test_add_same_product_twice(
        self,
        client: AsyncClient,
        auth_headers,
        test_product
    ):
        """Test adding same product increases quantity."""
        # Add first time
        await client.post(
            "/api/v1/cart",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 1}
        )
        
        # Add second time
        response = await client.post(
            "/api/v1/cart",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 2}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 1
        assert data["items"][0]["quantity"] == 3  # 1 + 2
    
    async def test_add_nonexistent_product(
        self,
        client: AsyncClient,
        auth_headers
    ):
        """Test adding nonexistent product fails."""
        response = await client.post(
            "/api/v1/cart",
            headers=auth_headers,
            json={"product_id": 99999, "quantity": 1}
        )
        
        assert response.status_code == 404
    
    async def test_add_inactive_product(
        self,
        client: AsyncClient,
        auth_headers,
        db_session: AsyncSession,
        test_product
    ):
        """Test adding inactive product fails."""
        # Deactivate product
        test_product.is_active = False
        await db_session.commit()
        
        response = await client.post(
            "/api/v1/cart",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 1}
        )
        
        assert response.status_code == 400
        assert "not available" in response.json()["detail"].lower()
    
    async def test_add_insufficient_stock(
        self,
        client: AsyncClient,
        auth_headers,
        test_product
    ):
        """Test adding more than available stock fails."""
        response = await client.post(
            "/api/v1/cart",
            headers=auth_headers,
            json={
                "product_id": test_product.id,
                "quantity": test_product.stock_quantity + 1
            }
        )
        
        assert response.status_code == 400
        assert "insufficient stock" in response.json()["detail"].lower()


class TestUpdateCart:
    """Test updating cart items."""
    
    async def test_update_cart_item_quantity(
        self,
        client: AsyncClient,
        auth_headers,
        test_product
    ):
        """Test updating cart item quantity."""
        # Add to cart
        await client.post(
            "/api/v1/cart",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 2}
        )
        
        # Update quantity
        response = await client.put(
            f"/api/v1/cart/{test_product.id}",
            headers=auth_headers,
            json={"quantity": 5}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["items"][0]["quantity"] == 5
        assert data["total"] == float(test_product.price) * 5
    
    async def test_update_to_zero_removes_item(
        self,
        client: AsyncClient,
        auth_headers,
        test_product
    ):
        """Test updating quantity to 0 removes item."""
        # Add to cart
        await client.post(
            "/api/v1/cart",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 2}
        )
        
        # Update to 0
        response = await client.put(
            f"/api/v1/cart/{test_product.id}",
            headers=auth_headers,
            json={"quantity": 0}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 0
    
    async def test_update_nonexistent_item(
        self,
        client: AsyncClient,
        auth_headers
    ):
        """Test updating nonexistent cart item fails."""
        response = await client.put(
            "/api/v1/cart/99999",
            headers=auth_headers,
            json={"quantity": 5}
        )
        
        assert response.status_code == 404


class TestRemoveFromCart:
    """Test removing items from cart."""
    
    async def test_remove_item_from_cart(
        self,
        client: AsyncClient,
        auth_headers,
        test_product
    ):
        """Test removing item from cart."""
        # Add to cart
        await client.post(
            "/api/v1/cart",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 2}
        )
        
        # Remove from cart
        response = await client.delete(
            f"/api/v1/cart/{test_product.id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 0
    
    async def test_clear_cart(
        self,
        client: AsyncClient,
        auth_headers,
        test_products
    ):
        """Test clearing entire cart."""
        # Add multiple products
        for product in test_products[:3]:
            await client.post(
                "/api/v1/cart",
                headers=auth_headers,
                json={"product_id": product.id, "quantity": 1}
            )
        
        # Clear cart
        response = await client.delete(
            "/api/v1/cart",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        
        # Verify cart is empty
        response = await client.get("/api/v1/cart", headers=auth_headers)
        data = response.json()
        assert len(data["items"]) == 0


class TestCartRepository:
    """Test cart repository logic."""
    
    async def test_get_or_create_cart(self, db_session: AsyncSession, test_user):
        """Test getting or creating cart."""
        from app.infrastructure.repositories.cart import CartRepository
        
        repo = CartRepository(db_session)
        
        # Create cart
        cart1 = await repo.get_or_create_cart(test_user.id)
        assert cart1 is not None
        assert cart1.user_id == test_user.id
        
        # Get existing cart
        cart2 = await repo.get_or_create_cart(test_user.id)
        assert cart2.id == cart1.id
    
    async def test_add_item_to_cart(
        self,
        db_session: AsyncSession,
        test_user,
        test_product
    ):
        """Test adding item to cart."""
        from app.infrastructure.repositories.cart import CartRepository
        
        repo = CartRepository(db_session)
        cart = await repo.get_or_create_cart(test_user.id)
        
        # Add item
        success = await repo.add_item(cart.id, test_product.id, 3)
        assert success is True
        
        # Get cart items
        items = await repo.get_cart_items(cart.id)
        assert len(items) == 1
        product, quantity = items[0]
        assert product.id == test_product.id
        assert quantity == 3
    
    async def test_update_item_quantity(
        self,
        db_session: AsyncSession,
        test_user,
        test_product
    ):
        """Test updating cart item quantity."""
        from app.infrastructure.repositories.cart import CartRepository
        
        repo = CartRepository(db_session)
        cart = await repo.get_or_create_cart(test_user.id)
        
        # Add item
        await repo.add_item(cart.id, test_product.id, 2)
        
        # Update quantity
        success = await repo.update_item_quantity(cart.id, test_product.id, 5)
        assert success is True
        
        # Verify
        items = await repo.get_cart_items(cart.id)
        _, quantity = items[0]
        assert quantity == 5
    
    async def test_calculate_cart_total(
        self,
        db_session: AsyncSession,
        test_user,
        test_products
    ):
        """Test calculating cart total."""
        from app.infrastructure.repositories.cart import CartRepository
        
        repo = CartRepository(db_session)
        cart = await repo.get_or_create_cart(test_user.id)
        
        # Add multiple items
        await repo.add_item(cart.id, test_products[0].id, 2)
        await repo.add_item(cart.id, test_products[1].id, 1)
        
        total = await repo.get_cart_total(cart.id)
        expected = float(test_products[0].price) * 2 + float(test_products[1].price)
        
        assert total == expected
