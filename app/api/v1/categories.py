"""
Categories endpoints.
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.schemas import CategoryResponse
from app.infrastructure.database.models import Category
from app.infrastructure.database.session import get_db
from app.infrastructure.cache.redis_cache import cache_service
from app.core.config import settings


router = APIRouter(prefix="/categories", tags=["Categories"])


async def build_category_tree(categories: List[Category]) -> List[CategoryResponse]:
    """Build hierarchical category tree."""
    category_map = {cat.id: cat for cat in categories}
    root_categories = []
    
    for category in categories:
        if category.parent_id is None:
            root_categories.append(category)
    
    def build_children(cat: Category) -> CategoryResponse:
        children = [
            build_children(child)
            for child in categories
            if child.parent_id == cat.id
        ]
        
        return CategoryResponse(
            id=cat.id,
            name=cat.name,
            slug=cat.slug,
            description=cat.description,
            parent_id=cat.parent_id,
            created_at=cat.created_at,
            children=children
        )
    
    return [build_children(cat) for cat in root_categories]


@router.get("", response_model=List[CategoryResponse])
async def get_categories(
    session: AsyncSession = Depends(get_db)
):
    """Get all categories with hierarchical structure."""
    cache_key = "categories:all"
    await cache_service.connect()
    
    cached_categories = await cache_service.get(cache_key)
    if cached_categories:
        return cached_categories
    
    result = await session.execute(
        select(Category).order_by(Category.name)
    )
    categories = list(result.scalars().all())
    
    category_tree = await build_category_tree(categories)
    
    category_dicts = [cat.model_dump() for cat in category_tree]
    await cache_service.set(cache_key, category_dicts, ttl=settings.cache_ttl_long)
    
    return category_tree


@router.get("/{category_id}", response_model=CategoryResponse)
async def get_category(
    category_id: int,
    session: AsyncSession = Depends(get_db)
):
    """Get single category by ID."""
    result = await session.execute(
        select(Category)
        .options(selectinload(Category.children))
        .where(Category.id == category_id)
    )
    category = result.scalars().first()
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    
    return category