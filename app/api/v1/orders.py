"""
Order endpoints.
"""
from typing import List
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.schemas import OrderCreate, OrderResponse, OrderItemResponse
from app.api.v1.auth import get_current_user
from app.infrastructure.database.models import User
from app.infrastructure.database.session import get_db
from app.domain.services.order import OrderService
from app.infrastructure.integrations.payment import PaymentService
from app.infrastructure.tasks import send_order_confirmation


router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post("", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    order_data: OrderCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Create order from cart."""
    order_service = OrderService(session)
    
    try:
        order = await order_service.create_order(
            user_id=current_user.id,
            delivery_address=order_data.delivery_address,
            delivery_city=order_data.delivery_city,
            delivery_postal_code=order_data.delivery_postal_code,
            contact_phone=order_data.contact_phone,
            contact_email=order_data.contact_email,
            customer_notes=order_data.customer_notes
        )
        
        payment_service = PaymentService()
        payment = await payment_service.create_payment(
            amount=Decimal(str(order.total_amount)),
            order_id=order.order_number,
            description=f"Order {order.order_number}"
        )
        
        order.payment_id = payment["id"]
        order.payment_url = payment["confirmation_url"]
        # await session.commit()
        # await session.refresh(order)

        await session.flush()
        
        send_order_confirmation.delay(order.id, current_user.email)
        
        items = await order_service.get_order_items(order.id)
        order_items = [
            OrderItemResponse(
                product_id=item.product_id,
                product_name=item.product_name,
                quantity=item.quantity,
                price_at_purchase=float(item.price_at_purchase),
                subtotal=float(item.price_at_purchase) * item.quantity
            )
            for item in items
        ]
        
        return OrderResponse(
            id=order.id,
            order_number=order.order_number,
            total_amount=float(order.total_amount),
            status=order.status.value,
            payment_status=order.payment_status.value,
            payment_url=order.payment_url,
            delivery_address=order.delivery_address,
            delivery_city=order.delivery_city,
            items=order_items,
            created_at=order.created_at
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create order: {str(e)}"
        )


@router.get("", response_model=List[OrderResponse])
async def get_user_orders(
    skip: int = 0,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Get all orders for current user."""
    order_service = OrderService(session)
    orders = await order_service.get_user_orders(current_user.id, skip, limit)
    
    result = []
    for order in orders:
        items = await order_service.get_order_items(order.id)
        order_items = [
            OrderItemResponse(
                product_id=item.product_id,
                product_name=item.product_name,
                quantity=item.quantity,
                price_at_purchase=float(item.price_at_purchase),
                subtotal=float(item.price_at_purchase) * item.quantity
            )
            for item in items
        ]
        
        result.append(OrderResponse(
            id=order.id,
            order_number=order.order_number,
            total_amount=float(order.total_amount),
            status=order.status.value,
            payment_status=order.payment_status.value,
            payment_url=order.payment_url,
            delivery_address=order.delivery_address,
            delivery_city=order.delivery_city,
            items=order_items,
            created_at=order.created_at
        ))
    
    return result


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """Get single order by ID."""
    order_service = OrderService(session)
    order = await order_service.get_order_by_id(order_id, current_user.id)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    items = await order_service.get_order_items(order.id)
    order_items = [
        OrderItemResponse(
            product_id=item.product_id,
            product_name=item.product_name,
            quantity=item.quantity,
            price_at_purchase=float(item.price_at_purchase),
            subtotal=float(item.price_at_purchase) * item.quantity
        )
        for item in items
    ]
    
    return OrderResponse(
        id=order.id,
        order_number=order.order_number,
        total_amount=float(order.total_amount),
        status=order.status.value,
        payment_status=order.payment_status.value,
        payment_url=order.payment_url,
        delivery_address=order.delivery_address,
        delivery_city=order.delivery_city,
        items=order_items,
        created_at=order.created_at
    )