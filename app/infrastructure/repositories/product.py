"""
Product repository with specialized queries.
"""
from typing import List, Optional, Tuple
from sqlalchemy import select, and_, or_, func
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database.models import Product, Category
from app.infrastructure.repositories.base import BaseRepository


class ProductRepository(BaseRepository[Product]):
    """Repository for Product model with business-specific queries."""
    
    def __init__(self, session: AsyncSession):
        super().__init__(Product, session)
    
    async def get_by_slug(self, slug: str) -> Optional[Product]:
        """Get product by slug with all relationships."""
        result = await self.session.execute(
            select(Product)
            .options(
                selectinload(Product.category),
                selectinload(Product.characteristics)
            )
            .where(Product.slug == slug)
        )
        return result.scalars().first()
    
    async def get_by_id_with_relations(self, product_id: int) -> Optional[Product]:
        """Get product with all relationships loaded."""
        result = await self.session.execute(
            select(Product)
            .options(
                selectinload(Product.category),
                selectinload(Product.characteristics)
            )
            .where(Product.id == product_id)
        )
        return result.scalars().first()
    
    async def get_all_filtered(
        self,
        skip: int = 0,
        limit: int = 20,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        order_by: str = "created_at",
        order_desc: bool = True
    ) -> List[Product]:
        """Get all products with filtering and sorting."""
        query = select(Product).where(Product.is_active == True)
        
        if min_price is not None:
            query = query.where(Product.price >= min_price)
        if max_price is not None:
            query = query.where(Product.price <= max_price)
            
        order_column = getattr(Product, order_by, Product.created_at)
        query = query.order_by(order_column.desc() if order_desc else order_column.asc())
        
        query = query.offset(skip).limit(limit)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_by_category(
        self,
        category_ids: List[int],
        skip: int = 0,
        limit: int = 20,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        order_by: str = "created_at",
        order_desc: bool = True
    ) -> List[Product]:
        """Get products by category with filtering and sorting."""
        query = select(Product).where(
            and_(
                Product.category_id.in_(category_ids),
                Product.is_active == True
            )
        )
        
        if min_price is not None:
            query = query.where(Product.price >= min_price)
        if max_price is not None:
            query = query.where(Product.price <= max_price)
        
        order_column = getattr(Product, order_by, Product.created_at)
        query = query.order_by(order_column.desc() if order_desc else order_column.asc())
        
        query = query.offset(skip).limit(limit)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def _get_all_subcategory_ids(self, category_id: int) -> List[int]:
        """Recursively get all child category IDs."""
        all_ids = {category_id}
        
        children_query = await self.session.execute(
            select(Category.id).where(Category.parent_id == category_id)
        )
        children_ids = children_query.scalars().all()

        for child_id in children_ids:
            all_ids.update(await self._get_all_subcategory_ids(child_id))
            
        return list(all_ids)
    
    async def search_products_with_count(
        self,
        search_query: str,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[Product], int]:
        """Search products and return them with total count."""
        base_query = select(Product).where(Product.is_active == True)
        
        search_filter = or_(
            Product.name.ilike(f"%{search_query}%"),
            Product.description.ilike(f"%{search_query}%")
        )
        
        data_query = base_query.where(search_filter).offset(skip).limit(limit)
        result = await self.session.execute(data_query)
        products = list(result.scalars().all())
        
        count_query = select(func.count()).select_from(Product).where(Product.is_active == True).where(search_filter)
        total_result = await self.session.execute(count_query)
        total = total_result.scalar() or 0
        
        return products, total
    
    async def count_by_categories(self, category_ids: List[int], min_price: Optional[float] = None, max_price: Optional[float] = None) -> int:
        """Count products within a list of categories, considering price filters."""
        query = select(func.count()).select_from(Product).where(
            and_(
                Product.category_id.in_(category_ids),
                Product.is_active == True
            )
        )
        
        if min_price is not None:
            query = query.where(Product.price >= min_price)
        if max_price is not None:
            query = query.where(Product.price <= max_price)
            
        result = await self.session.execute(query)
        return result.scalar() or 0
    
    async def get_similar_products(
        self,
        product_id: int,
        limit: int = 5
    ) -> List[Product]:
        """Get similar products from the same category."""
        product = await self.get_by_id(product_id)
        if not product:
            return []
        
        query = select(Product).where(
            and_(
                Product.category_id == product.category_id,
                Product.id != product_id,
                Product.is_active == True
            )
        ).order_by(Product.created_at.desc()).limit(limit)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def update_stock(self, product_id: int, quantity_change: int) -> Optional[Product]:
        """Update product stock quantity."""
        product = await self.get_by_id(product_id)
        if product:
            product.stock_quantity += quantity_change
            await self.session.flush()
            await self.session.refresh(product)
        return product