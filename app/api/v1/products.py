"""
Products endpoints.
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.schemas import (
    ProductResponse, ProductListResponse, ProductFilter,
    PaginatedResponse, RecommendationResponse
)
from app.domain.services.product import ProductService
from app.domain.services.recommendations import RecommendationService
from app.infrastructure.database.session import get_db
from app.infrastructure.cache.redis_cache import cache_service
from app.core.config import settings
import math


router = APIRouter(prefix="/products", tags=["Products"])


@router.post("", response_model=PaginatedResponse)
async def get_products(
    filters: ProductFilter,
    session: AsyncSession = Depends(get_db)
):
    """
    Get products with filtering, sorting and pagination.
    POST method allows complex filtering in request body.
    """
    product_service = ProductService(session)
    
    if filters.category_id:
        products, total = await product_service.get_products_by_category(
            category_id=filters.category_id,
            page=filters.page,
            page_size=filters.page_size,
            min_price=filters.min_price,
            max_price=filters.max_price,
            sort_by=filters.sort_by,
            sort_desc=filters.sort_desc
        )
    elif filters.search:
        products, total = await product_service.search_products(
            query=filters.search,
            page=filters.page,
            page_size=filters.page_size
        )
    else:
        products, total = await product_service.get_all_products(
            page=filters.page,
            page_size=filters.page_size,
            min_price=filters.min_price,
            max_price=filters.max_price,
            sort_by=filters.sort_by,
            sort_desc=filters.sort_desc
        )
    
    items = [
        ProductListResponse(
            id=p.id,
            name=p.name,
            slug=p.slug,
            price=float(p.price),
            image_url=None,
            is_active=p.is_active,
            stock_quantity=p.stock_quantity 
        )
        for p in products
    ]
    
    total_pages = math.ceil(total / filters.page_size)
    
    return PaginatedResponse(
        items=items,
        total=total,
        page=filters.page,
        page_size=filters.page_size,
        total_pages=total_pages
    )


@router.get("/product", response_model=ProductResponse)
async def get_product_by_query(
    product_id: int = Query(..., description="Product ID"),
    session: AsyncSession = Depends(get_db)
):
    """Get single product by ID (as per specification: GET /product)."""
    cache_key = f"product:{product_id}"
    await cache_service.connect()
    
    cached_product = await cache_service.get(cache_key)
    if cached_product:
        return cached_product
    
    product_service = ProductService(session)
    product = await product_service.get_product_by_id(product_id)
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    product_dict = ProductResponse.model_validate(product).model_dump()
    await cache_service.set(cache_key, product_dict, ttl=settings.cache_ttl_long)
    
    return product


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product_by_id(
    product_id: int,
    session: AsyncSession = Depends(get_db)
):
    """Get single product by ID (alternative endpoint)."""
    cache_key = f"product:{product_id}"
    await cache_service.connect()
    
    cached_product = await cache_service.get(cache_key)
    if cached_product:
        return cached_product
    
    product_service = ProductService(session)
    product = await product_service.get_product_by_id(product_id)
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    product_dict = ProductResponse.model_validate(product).model_dump()
    await cache_service.set(cache_key, product_dict, ttl=settings.cache_ttl_long)
    
    return product


@router.get("/{product_id}/recommendations", response_model=RecommendationResponse)
async def get_product_recommendations(
    product_id: int,
    limit: int = Query(default=5, ge=1, le=20),
    strategy: Optional[str] = Query(default="hybrid", pattern="^(hybrid|content|collaborative|llm)$"),
    session: AsyncSession = Depends(get_db)
):
    """Get product recommendations."""
    recommendation_service = RecommendationService(session)
    
    if strategy == "content":
        from app.domain.services.recommendations import ContentBasedStrategy
        recommendation_service.set_strategy(ContentBasedStrategy())
    elif strategy == "collaborative":
        from app.domain.services.recommendations import CollaborativeFilteringStrategy
        recommendation_service.set_strategy(CollaborativeFilteringStrategy())
    elif strategy == "llm":
        from app.domain.services.recommendations import PersonalizedLLMStrategy
        recommendation_service.set_strategy(PersonalizedLLMStrategy())
    
    recommendations = await recommendation_service.get_recommendations(
        product_id=product_id,
        limit=limit,
        log=False
    )
    
    items = [
        ProductListResponse(
            id=p.id,
            name=p.name,
            slug=p.slug,
            price=float(p.price),
            image_url=None,
            is_active=p.is_active,
            stock_quantity=p.stock_quantity 
        )
        for p in recommendations
    ]
    
    return RecommendationResponse(
        products=items,
        strategy=strategy
    )