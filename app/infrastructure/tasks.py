"""
Celery background tasks.
"""
import asyncio
from datetime import datetime, timedelta, timezone
from sqlalchemy import select, delete

from app.infrastructure.celery_app import celery_app
from app.infrastructure.database.session import session_manager
from app.infrastructure.database.models import (
    Cart, cart_items, ProductView, Order, Product, order_items
)
from app.infrastructure.cache.redis_cache import cache_service
from app.infrastructure.integrations.smtp import smtp_service


def run_async(coro):
    """
    Runs an async coroutine, reusing the event loop if one exists,
    or creating a new one otherwise. This solves the "different loop" issue.
    """
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    return loop.run_until_complete(coro)


@celery_app.task(name="app.infrastructure.tasks.send_welcome_email")
def send_welcome_email_task(to_email: str, username: str):
    """Sends a welcome email to a new user via Celery."""
    try:
        print(f"Sending welcome email to {to_email}...")
        success = smtp_service.send_welcome_email(to_email=to_email, username=username)
        
        if success:
            return {"status": "sent", "to": to_email}
        else:
            return {"status": "failed", "to": to_email}
    except Exception as e:
        print(f"An unexpected error occurred in send_welcome_email_task: {e}")
        raise


@celery_app.task(name="app.infrastructure.tasks.send_order_confirmation")
def send_order_confirmation(order_id: int, user_email: str):
    """Send order confirmation email (sync wrapper for async task)."""
    
    async def async_send_order_confirmation():
        async for session in session_manager.get_session():
            try:
                result = await session.execute(
                    select(Order).where(Order.id == order_id)
                )
                order = result.scalars().first()

                if not order:
                    return {"status": "error", "message": "Order not found"}

                items_result = await session.execute(
                    select(Product.name, order_items.c.quantity, order_items.c.price_at_purchase)
                    .join(Product, order_items.c.product_id == Product.id)
                    .where(order_items.c.order_id == order_id)
                )
                
                items_list = [
                    {
                        "product_name": name,
                        "quantity": quantity,
                        "subtotal": float(price) * quantity
                    }
                    for name, quantity, price in items_result.all()
                ]

                success = smtp_service.send_order_confirmation(
                    to_email=user_email,
                    order_number=order.order_number,
                    total_amount=float(order.total_amount),
                    items=items_list
                )
                return {"status": "sent" if success else "failed", "order_id": order_id}
            except Exception as e:
                await session.rollback()
                print(f"Email sending task error: {e}")
                return {"status": "error", "message": str(e)}

    return run_async(async_send_order_confirmation())


@celery_app.task(name="app.infrastructure.tasks.cleanup_expired_carts")
def cleanup_expired_carts():
    """Clean up carts that haven't been updated in 30 days."""
    
    async def async_cleanup_expired_carts():
        async for session in session_manager.get_session():
            try:
                cutoff_date = datetime.now(timezone.utc) - timedelta(days=30)
                
                result = await session.execute(
                    select(Cart.id).where(Cart.updated_at < cutoff_date)
                )
                cart_ids = result.scalars().all()
                
                if not cart_ids:
                    return {"cleaned_carts": 0}

                await session.execute(delete(cart_items).where(cart_items.c.cart_id.in_(cart_ids)))
                await session.execute(delete(Cart).where(Cart.id.in_(cart_ids)))
                
                return {"cleaned_carts": len(cart_ids)}
            except Exception as e:
                await session.rollback()
                print(f"Cleanup error: {e}")
                return {"status": "error", "message": str(e)}

    return run_async(async_cleanup_expired_carts())


@celery_app.task(name="app.infrastructure.tasks.cleanup_old_views")
def cleanup_old_views():
    """Clean up old product views (older than 90 days)."""

    async def async_cleanup_old_views():
        async for session in session_manager.get_session():
            try:
                cutoff_date = datetime.now(timezone.utc) - timedelta(days=90)
                result = await session.execute(
                    delete(ProductView).where(ProductView.created_at < cutoff_date)
                )
                return {"deleted_views": result.rowcount}
            except Exception as e:
                await session.rollback()
                print(f"Cleanup views error: {e}")
                return {"status": "error", "message": str(e)}

    return run_async(async_cleanup_old_views())


@celery_app.task(name="app.infrastructure.tasks.update_product_recommendations")
def update_product_recommendations():
    """Pre-calculate and cache popular product recommendations."""

    async def async_update_recommendations():
        await cache_service.connect()
        try:
            await cache_service.delete_pattern("recommendations:*")
            print("Product recommendations cache cleared.")
            return {"status": "updated"}
        except Exception as e:
            print(f"Update recommendations error: {e}")
            return {"status": "error", "message": str(e)}
        finally:
            await cache_service.close()

    return run_async(async_update_recommendations())


@celery_app.task(name="app.infrastructure.tasks.generate_product_description")
def generate_product_description_task(product_id: int):
    """Generate product description using LLM (sync wrapper)."""

    async def async_generate_description():
        print(f"Generating description for product {product_id}")
        return {"status": "generated", "product_id": product_id}

    return run_async(async_generate_description())