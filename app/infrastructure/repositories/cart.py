"""
Cart repository with specialized cart operations.
"""
from typing import List, Tuple
from sqlalchemy import select, and_, delete as sql_delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database.models import Cart, Product, cart_items
from app.infrastructure.repositories.base import BaseRepository


class CartRepository(BaseRepository[Cart]):
    """Repository for Cart model with cart-specific operations."""
    
    def __init__(self, session: AsyncSession):
        super().__init__(Cart, session)
    
    async def get_or_create_cart(self, user_id: int) -> Cart:
        """Get existing cart or create new one for user."""
        result = await self.session.execute(
            select(Cart).where(Cart.user_id == user_id)
        )
        cart = result.scalars().first()
        
        if not cart:
            cart = Cart(user_id=user_id)
            self.session.add(cart)
            await self.session.flush()
            await self.session.refresh(cart)
        
        return cart
    
    async def get_cart_items(self, cart_id: int) -> List[Tuple[Product, int]]:
        """Get all items in cart with quantities."""
        result = await self.session.execute(
            select(Product, cart_items.c.quantity)
            .join(cart_items, Product.id == cart_items.c.product_id)
            .where(cart_items.c.cart_id == cart_id)
        )
        return result.all()
    
    async def add_item(self, cart_id: int, product_id: int, quantity: int = 1) -> bool:
        """Add item to cart or update quantity if exists."""
        result = await self.session.execute(
            select(cart_items).where(
                and_(
                    cart_items.c.cart_id == cart_id,
                    cart_items.c.product_id == product_id
                )
            )
        )
        existing = result.first()
        
        if existing:
            await self.session.execute(
                cart_items.update()
                .where(
                    and_(
                        cart_items.c.cart_id == cart_id,
                        cart_items.c.product_id == product_id
                    )
                )
                .values(quantity=existing.quantity + quantity)
            )
        else:
            await self.session.execute(
                cart_items.insert().values(
                    cart_id=cart_id,
                    product_id=product_id,
                    quantity=quantity
                )
            )
        
        await self.session.flush()
        return True
    
    async def update_item_quantity(
        self,
        cart_id: int,
        product_id: int,
        quantity: int
    ) -> bool:
        """Update quantity of specific item in cart."""
        if quantity <= 0:
            return await self.remove_item(cart_id, product_id)
        
        result = await self.session.execute(
            cart_items.update()
            .where(
                and_(
                    cart_items.c.cart_id == cart_id,
                    cart_items.c.product_id == product_id
                )
            )
            .values(quantity=quantity)
        )
        await self.session.flush()
        return result.rowcount > 0
    
    async def remove_item(self, cart_id: int, product_id: int) -> bool:
        """Remove item from cart."""
        result = await self.session.execute(
            sql_delete(cart_items).where(
                and_(
                    cart_items.c.cart_id == cart_id,
                    cart_items.c.product_id == product_id
                )
            )
        )
        await self.session.flush()
        return result.rowcount > 0
    
    async def clear_cart(self, cart_id: int) -> bool:
        """Remove all items from cart."""
        await self.session.execute(
            sql_delete(cart_items).where(cart_items.c.cart_id == cart_id)
        )
        await self.session.flush()
        return True
    
    async def get_cart_total(self, cart_id: int) -> float:
        """Calculate total price of cart."""
        items = await self.get_cart_items(cart_id)
        total = sum(product.price * quantity for product, quantity in items)
        return float(total)