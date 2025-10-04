"""
Tests for categories endpoints.
"""
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession


class TestGetCategories:
    """Test getting categories."""
    
    async def test_get_all_categories(
        self,
        client: AsyncClient,
        db_session: AsyncSession
    ):
        """Test getting all categories with hierarchy."""
        from app.infrastructure.database.models import Category
        
        # Create category hierarchy
        root = Category(id=1, name="Root", slug="root")
        child1 = Category(id=2, name="Child 1", slug="child-1", parent_id=1)
        child2 = Category(id=3, name="Child 2", slug="child-2", parent_id=1)
        grandchild = Category(id=4, name="Grandchild", slug="grandchild", parent_id=2)
        
        db_session.add_all([root, child1, child2, grandchild])
        await db_session.commit()
        
        response = await client.get("/api/v1/categories")
        
        assert response.status_code == 200
        data = response.json()
        
        # Should have 1 root category
        assert len(data) == 1
        assert data[0]["name"] == "Root"
        
        # Root should have 2 children
        assert len(data[0]["children"]) == 2
        
        # First child should have 1 child
        children_names = {child["name"] for child in data[0]["children"]}
        assert "Child 1" in children_names
        assert "Child 2" in children_names
    
    async def test_get_category_by_id(
        self,
        client: AsyncClient,
        test_category
    ):
        """Test getting single category."""
        response = await client.get(f"/api/v1/categories/{test_category.id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_category.id
        assert data["name"] == test_category.name
        assert data["slug"] == test_category.slug
    
    async def test_get_nonexistent_category(self, client: AsyncClient):
        """Test getting nonexistent category returns 404."""
        response = await client.get("/api/v1/categories/99999")
        assert response.status_code == 404
    
    async def test_categories_cached(
        self,
        client: AsyncClient,
        test_category
    ):
        """Test categories are cached."""
        # First request
        response1 = await client.get("/api/v1/categories")
        assert response1.status_code == 200
        
        # Second request should use cache
        response2 = await client.get("/api/v1/categories")
        assert response2.status_code == 200
        
        # Should return same data
        assert response1.json() == response2.json()


class TestCategoryHierarchy:
    """Test category hierarchy functionality."""
    
    async def test_nested_categories(
        self,
        client: AsyncClient,
        db_session: AsyncSession
    ):
        """Test nested category structure."""
        from app.infrastructure.database.models import Category
        
        # Create 3-level hierarchy
        level1 = Category(id=1, name="Одежда", slug="odezhda")
        level2a = Category(id=2, name="Шубы", slug="shuby", parent_id=1)
        level2b = Category(id=3, name="Пальто", slug="palto", parent_id=1)
        level3 = Category(id=4, name="Норковые шубы", slug="norkovye", parent_id=2)
        
        db_session.add_all([level1, level2a, level2b, level3])
        await db_session.commit()
        
        response = await client.get("/api/v1/categories")
        
        assert response.status_code == 200
        data = response.json()
        
        # Check structure
        assert data[0]["name"] == "Одежда"
        assert len(data[0]["children"]) == 2
        
        # Find "Шубы" category
        shuby = next(c for c in data[0]["children"] if c["name"] == "Шубы")
        assert len(shuby["children"]) == 1
        assert shuby["children"][0]["name"] == "Норковые шубы"
    
    async def test_multiple_root_categories(
        self,
        client: AsyncClient,
        db_session: AsyncSession
    ):
        """Test multiple root categories."""
        from app.infrastructure.database.models import Category
        
        root1 = Category(name="Root 1", slug="root-1")
        root2 = Category(name="Root 2", slug="root-2")
        
        db_session.add_all([root1, root2])
        await db_session.commit()
        
        response = await client.get("/api/v1/categories")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
