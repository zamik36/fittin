"""
Order service implementing order processing logic.
"""
import uuid
from datetime import datetime, timezone
from typing import Optional, List
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database.models import Order, OrderStatus, PaymentStatus, order_items, Product
from app.infrastructure.repositories.cart import CartRepository
from app.infrastructure.repositories.product import ProductRepository


class OrderService:
    """Service for order management."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.cart_repository = CartRepository(session)
        self.product_repository = ProductRepository(session)
    
    def _generate_order_number(self) -> str:
        """Generate unique order number."""
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
        unique_id = str(uuid.uuid4())[:8].upper()
        return f"ORD-{timestamp}-{unique_id}"
    
    async def create_order(
        self,
        user_id: int,
        delivery_address: str,
        delivery_city: str,
        delivery_postal_code: str,
        contact_phone: str,
        contact_email: str,
        customer_notes: Optional[str] = None
    ) -> Order:
        """
        Create order from user's cart.
        Implements transactional order creation with stock management.
        """
        cart = await self.cart_repository.get_or_create_cart(user_id)
        cart_items_list = await self.cart_repository.get_cart_items(cart.id)
        
        if not cart_items_list:
            raise ValueError("Cart is empty")
        
        for product, quantity in cart_items_list:
            if product.stock_quantity < quantity:
                raise ValueError(f"Insufficient stock for product: {product.name}")
        
        total_amount = sum(product.price * quantity for product, quantity in cart_items_list)
        
        order = Order(
            order_number=self._generate_order_number(),
            user_id=user_id,
            total_amount=total_amount,
            delivery_address=delivery_address,
            delivery_city=delivery_city,
            delivery_postal_code=delivery_postal_code,
            contact_phone=contact_phone,
            contact_email=contact_email,
            customer_notes=customer_notes,
            status=OrderStatus.PENDING.value,
            payment_status=PaymentStatus.PENDING
        )
        
        self.session.add(order)
        await self.session.flush()
        
        for product, quantity in cart_items_list:
            await self.session.execute(
                order_items.insert().values(
                    order_id=order.id,
                    product_id=product.id,
                    quantity=quantity,
                    price_at_purchase=product.price
                )
            )
            
            await self.product_repository.update_stock(product.id, -quantity)
        
        await self.cart_repository.clear_cart(cart.id)
        
        # await self.session.commit()
        await self.session.flush()
        await self.session.refresh(order)
        
        return order
    
    async def get_order_by_id(self, order_id: int, user_id: int) -> Optional[Order]:
        """Get order by ID ensuring user ownership."""
        result = await self.session.execute(
            select(Order).where(
                Order.id == order_id,
                Order.user_id == user_id
            )
        )
        return result.scalars().first()
    
    async def get_order_by_number(self, order_number: str) -> Optional[Order]:
        """Get order by order number."""
        result = await self.session.execute(
            select(Order).where(Order.order_number == order_number)
        )
        return result.scalars().first()
    
    async def get_user_orders(
        self,
        user_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> List[Order]:
        """Get all orders for a user."""
        result = await self.session.execute(
            select(Order)
            .where(Order.user_id == user_id)
            .order_by(Order.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())
    
    async def get_order_items(self, order_id: int):
        """Get items for an order, including product names."""
        query = (
            select(
                order_items.c.product_id,
                Product.name.label("product_name"),
                order_items.c.quantity,
                order_items.c.price_at_purchase
            )
            .join(Product, order_items.c.product_id == Product.id)
            .where(order_items.c.order_id == order_id)
        )
        result = await self.session.execute(query)
        return result.mappings().all()
    
    async def update_order_status(
        self,
        order_id: int,
        status: OrderStatus
    ) -> Optional[Order]:
        """Update order status."""
        order = await self.session.get(Order, order_id)
        if order:
            order.status = status
            # await self.session.commit()
            await self.session.flush()
            await self.session.refresh(order)
        return order
    
    async def update_payment_status(
        self,
        order_id: int,
        payment_status: PaymentStatus,
        payment_id: Optional[str] = None
    ) -> Optional[Order]:
        """Update payment status."""
        order = await self.session.get(Order, order_id)
        if order:
            order.payment_status = payment_status
            if payment_id:
                order.payment_id = payment_id
            if payment_status == PaymentStatus.SUCCEEDED:
                order.paid_at = datetime.now(timezone.utc)
                order.status = OrderStatus.PAID
            # await self.session.commit()
            await self.session.flush()
            await self.session.refresh(order)
        return order