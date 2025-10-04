"""
DaData integration for address suggestions and validation.
"""
from typing import List, Dict, Optional
from dadata import DadataAsync
from app.core.config import settings


class DaDataService:
    """Service for DaData API integration."""
    
    def __init__(self):
        self.client = DadataAsync(
            token=settings.dadata_api_key,
            secret=settings.dadata_secret_key
        )
    
    async def suggest_address(self, query: str, count: int = 10) -> List[Dict]:
        """Get address suggestions."""
        if not settings.dadata_api_key:
            return []
        
        try:
            result = await self.client.suggest("address", query, count=count)
            return [
                {
                    "value": item["value"],
                    "unrestricted_value": item["unrestricted_value"],
                    "data": {
                        "postal_code": item["data"].get("postal_code"),
                        "country": item["data"].get("country"),
                        "city": item["data"].get("city"),
                        "street": item["data"].get("street"),
                        "house": item["data"].get("house"),
                    }
                }
                for item in result
            ]
        except Exception as e:
            print(f"DaData error: {e}")
            return []
    
    async def clean_address(self, address: str) -> Optional[Dict]:
        """Clean and standardize address."""
        if not settings.dadata_api_key:
            return None
        
        try:
            result = await self.client.clean("address", address)
            if result:
                return {
                    "source": result.get("source"),
                    "result": result.get("result"),
                    "postal_code": result.get("postal_code"),
                    "country": result.get("country"),
                    "city": result.get("city"),
                    "street": result.get("street"),
                    "house": result.get("house"),
                    "flat": result.get("flat"),
                    "qc": result.get("qc")
                }
        except Exception as e:
            print(f"DaData error: {e}")
            return None
    
    async def suggest_email(self, query: str) -> List[str]:
        """Get email suggestions."""
        if not settings.dadata_api_key:
            return []
        
        try:
            result = await self.client.suggest("email", query)
            return [item["value"] for item in result]
        except Exception:
            return []
    
    async def close(self):
        """Close DaData client."""
        await self.client.close()