"""
Product service with business logic.
"""
from typing import List, Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.repositories.product import ProductRepository
from app.infrastructure.database.models import Product


class ProductService:
    """Service for product-related business logic."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = ProductRepository(session)
    
    async def get_product_by_id(self, product_id: int) -> Optional[Product]:
        """Get product with all details."""
        return await self.repository.get_by_id_with_relations(product_id)
    
    async def get_product_by_slug(self, slug: str) -> Optional[Product]:
        """Get product by slug."""
        return await self.repository.get_by_slug(slug)
    
    async def get_all_products(
        self,
        page: int = 1,
        page_size: int = 20,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        sort_by: str = "created_at",
        sort_desc: bool = True
    ) -> Tuple[List[Product], int]:
        """
        Get all products with pagination and filtering.
        Returns products and total count.
        """
        skip = (page - 1) * page_size
        
        products = await self.repository.get_all_filtered(
            skip=skip,
            limit=page_size,
            min_price=min_price,
            max_price=max_price,
            order_by=sort_by,
            order_desc=sort_desc
        )
        
        total = await self.repository.count({"is_active": True})
        
        return products, total
        
    async def get_products_by_category(
        self,
        category_id: int,
        page: int = 1,
        page_size: int = 20,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        sort_by: str = "created_at",
        sort_desc: bool = True
    ) -> tuple[List[Product], int]:
        """
        Get products by category with pagination and filtering.
        Returns products and total count.
        """
        category_ids = await self.repository._get_all_subcategory_ids(category_id)

        skip = (page - 1) * page_size
        
        products = await self.repository.get_by_category(
            category_ids=category_ids,
            skip=skip,
            limit=page_size,
            min_price=min_price,
            max_price=max_price,
            order_by=sort_by,
            order_desc=sort_desc
        )
        
        total = await self.repository.count_by_categories(category_ids)
        
        return products, total
    
    async def search_products(
        self,
        query: str,
        page: int = 1,
        page_size: int = 20
    ) -> Tuple[List[Product], int]:
        """Search products and get total count."""
        skip = (page - 1) * page_size
        products, total = await self.repository.search_products_with_count(
            search_query=query,
            skip=skip,
            limit=page_size
        )
        return products, total
    
    async def check_stock_availability(self, product_id: int, quantity: int) -> bool:
        """Check if product has enough stock."""
        product = await self.repository.get_by_id(product_id)
        if not product or not product.is_active:
            return False
        return product.stock_quantity >= quantity