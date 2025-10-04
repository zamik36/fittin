"""
Tests for products endpoints.
"""
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession


class TestGetProducts:
    """Test getting products list."""
    
    async def test_get_products_by_category(
        self, 
        client: AsyncClient, 
        test_products,
        test_category
    ):
        """Test getting products by category."""
        response = await client.post(
            "/api/v1/products",
            json={
                "category_id": test_category.id,
                "page": 1,
                "page_size": 10
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert "page" in data
        assert len(data["items"]) == 5
        assert data["total"] == 5
    
    async def test_get_products_with_price_filter(
        self,
        client: AsyncClient,
        test_products,
        test_category
    ):
        """Test filtering products by price."""
        response = await client.post(
            "/api/v1/products",
            json={
                "category_id": test_category.id,
                "min_price": 60000,
                "max_price": 80000,
                "page": 1,
                "page_size": 10
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Check all products are within price range
        for item in data["items"]:
            assert 60000 <= item["price"] <= 80000
    
    async def test_get_products_sorting(
        self,
        client: AsyncClient,
        test_products,
        test_category
    ):
        """Test sorting products by price."""
        # Sort ascending
        response = await client.post(
            "/api/v1/products",
            json={
                "category_id": test_category.id,
                "sort_by": "price",
                "sort_desc": False,
                "page": 1,
                "page_size": 10
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        prices = [item["price"] for item in data["items"]]
        assert prices == sorted(prices)
    
    async def test_get_products_pagination(
        self,
        client: AsyncClient,
        test_products,
        test_category
    ):
        """Test products pagination."""
        # First page
        response = await client.post(
            "/api/v1/products",
            json={
                "category_id": test_category.id,
                "page": 1,
                "page_size": 2
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 2
        assert data["page"] == 1
        assert data["total_pages"] == 3  # 5 products / 2 per page
        
        # Second page
        response = await client.post(
            "/api/v1/products",
            json={
                "category_id": test_category.id,
                "page": 2,
                "page_size": 2
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 2
        assert data["page"] == 2
    
    async def test_get_products_no_category_no_search(self, client: AsyncClient):
        """Test getting products without category or search fails."""
        response = await client.post(
            "/api/v1/products",
            json={
                "page": 1,
                "page_size": 10
            }
        )
        
        assert response.status_code == 400


class TestGetProduct:
    """Test getting single product."""
    
    async def test_get_product_by_id(self, client: AsyncClient, test_product):
        """Test getting product by ID."""
        response = await client.get(f"/api/v1/products/{test_product.id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_product.id
        assert data["name"] == test_product.name
        assert data["slug"] == test_product.slug
        assert float(data["price"]) == float(test_product.price)
        assert "characteristics" in data
    
    async def test_get_product_by_query_param(self, client: AsyncClient, test_product):
        """Test getting product via query parameter (as per spec)."""
        response = await client.get(
            "/api/v1/products/product",
            params={"product_id": test_product.id}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_product.id
    
    async def test_get_nonexistent_product(self, client: AsyncClient):
        """Test getting nonexistent product returns 404."""
        response = await client.get("/api/v1/products/99999")
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    async def test_product_has_category(self, client: AsyncClient, test_product):
        """Test product response includes category."""
        response = await client.get(f"/api/v1/products/{test_product.id}")
        
        assert response.status_code == 200
        data = response.json()
        assert "category" in data
        assert data["category"] is not None
        assert data["category"]["id"] == test_product.category_id


class TestProductRecommendations:
    """Test product recommendations."""
    
    async def test_get_recommendations_content_based(
        self,
        client: AsyncClient,
        test_product
    ):
        """Test content-based recommendations."""
        response = await client.get(
            f"/api/v1/products/{test_product.id}/recommendations",
            params={"strategy": "content", "limit": 5}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "products" in data
        assert "strategy" in data
        assert data["strategy"] == "content"
        assert isinstance(data["products"], list)
    
    async def test_get_recommendations_hybrid(
        self,
        client: AsyncClient,
        test_product
    ):
        """Test hybrid recommendations."""
        response = await client.get(
            f"/api/v1/products/{test_product.id}/recommendations",
            params={"strategy": "hybrid"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["strategy"] == "hybrid"


class TestProductService:
    """Test product service logic."""
    
    async def test_get_product_by_id(self, db_session: AsyncSession, test_product):
        """Test getting product with relations."""
        from app.domain.services.product import ProductService
        
        service = ProductService(db_session)
        product = await service.get_product_by_id(test_product.id)
        
        assert product is not None
        assert product.id == test_product.id
        assert hasattr(product, 'category')
        assert hasattr(product, 'characteristics')
    
    async def test_get_products_by_category(
        self,
        db_session: AsyncSession,
        test_products,
        test_category
    ):
        """Test getting products by category with pagination."""
        from app.domain.services.product import ProductService
        
        service = ProductService(db_session)
        products, total = await service.get_products_by_category(
            category_id=test_category.id,
            page=1,
            page_size=3
        )
        
        assert len(products) == 3
        assert total == 5
    
    async def test_filter_by_price(
        self,
        db_session: AsyncSession,
        test_products,
        test_category
    ):
        """Test price filtering."""
        from app.domain.services.product import ProductService
        
        service = ProductService(db_session)
        products, total = await service.get_products_by_category(
            category_id=test_category.id,
            min_price=60000,
            max_price=80000
        )
        
        for product in products:
            assert 60000 <= product.price <= 80000
    
    async def test_check_stock_availability(
        self,
        db_session: AsyncSession,
        test_product
    ):
        """Test stock availability check."""
        from app.domain.services.product import ProductService
        
        service = ProductService(db_session)
        
        # Available quantity
        available = await service.check_stock_availability(test_product.id, 5)
        assert available is True
        
        # More than available
        available = await service.check_stock_availability(test_product.id, 100)
        assert available is False
        
        # Nonexistent product
        available = await service.check_stock_availability(99999, 1)
        assert available is False
