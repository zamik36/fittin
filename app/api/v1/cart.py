"""
Cart endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.schemas import CartItemAdd, CartItemUpdate, CartResponse, CartItemResponse
from app.api.v1.auth import get_current_user
from app.infrastructure.database.models import User
from app.infrastructure.database.session import get_db
from app.infrastructure.repositories.cart import CartRepository
from app.domain.services.product import ProductService


router = APIRouter(prefix="/cart", tags=["Cart"])


async def get_cart_response(cart_repository: CartRepository, cart_id: int) -> CartResponse:
    """Helper to build cart response."""
    items = await cart_repository.get_cart_items(cart_id)
    
    cart_items = [
        CartItemResponse(
            product_id=product.id,
            product_name=product.name,
            price=float(product.price),
            quantity=quantity,
            subtotal=float(product.price) * quantity
        )
        for product, quantity in items
    ]
    
    total = sum(item.subtotal for item in cart_items)
    
    return CartResponse(
        items=cart_items,
        total=total,
        items_count=len(cart_items)
    )


@router.get("", response_model=CartResponse)
async def get_cart(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Get current user's cart."""
    cart_repository = CartRepository(session)
    cart = await cart_repository.get_or_create_cart(current_user.id)
    
    return await get_cart_response(cart_repository, cart.id)


@router.post("", response_model=CartResponse)
async def add_to_cart(
    item: CartItemAdd,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Add item to cart."""
    product_service = ProductService(session)
    cart_repository = CartRepository(session)
    
    product = await product_service.get_product_by_id(item.product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    if not product.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product is not available"
        )
    
    if product.stock_quantity < item.quantity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Insufficient stock. Available: {product.stock_quantity}"
        )
    
    cart = await cart_repository.get_or_create_cart(current_user.id)
    
    await cart_repository.add_item(cart.id, item.product_id, item.quantity)
    
    return await get_cart_response(cart_repository, cart.id)


@router.put("/{product_id}", response_model=CartResponse)
async def update_cart_item(
    product_id: int,
    update: CartItemUpdate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Update cart item quantity."""
    cart_repository = CartRepository(session)
    cart = await cart_repository.get_or_create_cart(current_user.id)
    
    if update.quantity > 0:
        product_service = ProductService(session)
        product = await product_service.get_product_by_id(product_id)
        
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found"
            )
        
        if product.stock_quantity < update.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient stock. Available: {product.stock_quantity}"
            )
    
    success = await cart_repository.update_item_quantity(
        cart.id, product_id, update.quantity
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found in cart"
        )
    
    return await get_cart_response(cart_repository, cart.id)


@router.delete("/{product_id}", response_model=CartResponse)
async def remove_from_cart(
    product_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Remove item from cart."""
    cart_repository = CartRepository(session)
    cart = await cart_repository.get_or_create_cart(current_user.id)
    
    success = await cart_repository.remove_item(cart.id, product_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found in cart"
        )
    
    return await get_cart_response(cart_repository, cart.id)


@router.delete("", response_model=dict)
async def clear_cart(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Clear all items from cart."""
    cart_repository = CartRepository(session)
    cart = await cart_repository.get_or_create_cart(current_user.id)
    
    await cart_repository.clear_cart(cart.id)
    
    return {"message": "Cart cleared successfully"}