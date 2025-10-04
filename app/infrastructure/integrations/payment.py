"""
YooKassa payment integration.
"""
from typing import Dict, Optional
from decimal import Decimal
import httpx
from app.core.config import settings


class PaymentService:
    """Service for YooKassa payment processing."""
    
    def __init__(self):
        self.shop_id = settings.yookassa_shop_id
        self.secret_key = settings.yookassa_secret_key
        self.api_url = "https://api.yookassa.ru/v3"
    
    async def create_payment(
        self,
        amount: Decimal,
        order_id: str,
        description: str,
        return_url: Optional[str] = None
    ) -> Dict:
        """
        Create payment in YooKassa.
        
        Returns payment info with confirmation URL.
        """
        return_url = f"http://localhost:3001/order-success?order_number={order_id}"
        if not self.shop_id or not self.secret_key:
            return {
                "id": f"mock_payment_{order_id}",
                "status": "pending",
                "confirmation_url": f"http://localhost:8000/payment/mock/{order_id}",
                "amount": float(amount)
            }
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{self.api_url}/payments",
                    auth=(self.shop_id, self.secret_key),
                    json={
                        "amount": {
                            "value": str(amount),
                            "currency": "RUB"
                        },
                        "confirmation": {
                            "type": "redirect",
                            "return_url": return_url or "http://localhost:8000/orders"
                        },
                        "capture": True,
                        "description": description,
                        "metadata": {
                            "order_id": order_id
                        }
                    },
                    headers={
                        "Idempotence-Key": order_id,
                        "Content-Type": "application/json"
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "id": data["id"],
                        "status": data["status"],
                        "confirmation_url": data["confirmation"]["confirmation_url"],
                        "amount": float(amount)
                    }
                else:
                    print(f"YooKassa error: {response.status_code} - {response.text}")
                    return self._mock_payment(order_id, amount)
                    
            except Exception as e:
                print(f"Payment creation error: {e}")
                return self._mock_payment(order_id, amount)
    
    def _mock_payment(self, order_id: str, amount: Decimal) -> Dict:
        """Mock payment for development."""
        return {
            "id": f"mock_payment_{order_id}",
            "status": "pending",
            "confirmation_url": f"http://localhost:8000/payment/mock/{order_id}",
            "amount": float(amount)
        }
    
    async def get_payment_status(self, payment_id: str) -> Optional[Dict]:
        """Get payment status from YooKassa."""
        if not self.shop_id or not self.secret_key:
            return {"status": "pending"}
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.api_url}/payments/{payment_id}",
                    auth=(self.shop_id, self.secret_key)
                )
                
                if response.status_code == 200:
                    return response.json()
                else:
                    return None
                    
            except Exception as e:
                print(f"Payment status error: {e}")
                return None
    
    async def cancel_payment(self, payment_id: str) -> bool:
        """Cancel payment in YooKassa."""
        if not self.shop_id or not self.secret_key:
            return True
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{self.api_url}/payments/{payment_id}/cancel",
                    auth=(self.shop_id, self.secret_key),
                    headers={"Content-Type": "application/json"}
                )
                
                return response.status_code == 200
                
            except Exception:
                return False