"""
LLM integration for product recommendations and content generation.
Uses GigaChat REST API with OAuth 2.0 token management.
"""
import time
import uuid
import httpx
import json
from typing import List, Optional, Dict

from app.core.config import settings

GIGACHAT_AUTH_URL = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
GIGACHAT_COMPLETIONS_URL = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"


class _LLMService:
    """Service for LLM-powered features using GigaChat REST API."""

    def __init__(self):
        self.auth_key = settings.gigachat_authorization_key
        self.model = settings.gigachat_model
        
        self._access_token: Optional[str] = None
        self._token_expires_at: int = 0
        
        self._http_client = httpx.AsyncClient(verify=False)

    @property
    def is_available(self) -> bool:
        """Check if the service is configured and available."""
        return bool(self.auth_key)

    async def _get_access_token(self) -> Optional[str]:
        """
        Получает валидный токен доступа, при необходимости обновляя его.
        Этот метод кэширует токен до истечения его срока действия.
        """
        if self._access_token and time.time() < self._token_expires_at - 60:
            return self._access_token

        if not self.auth_key:
            print("GigaChat authorization key is not configured.")
            return None

        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json",
            "RqUID": str(uuid.uuid4()),
            "Authorization": f"Basic {self.auth_key}",
        }
        data = {"scope": "GIGACHAT_API_PERS"}

        try:
            print("Requesting new GigaChat access token...")
            response = await self._http_client.post(GIGACHAT_AUTH_URL, headers=headers, data=data)
            response.raise_for_status()
            
            token_data = response.json()
            self._access_token = token_data["access_token"]
            self._token_expires_at = token_data["expires_at"] / 1000.0
            
            print("Successfully refreshed GigaChat access token.")
            return self._access_token
        except httpx.HTTPStatusError as e:
            print(f"Failed to get GigaChat token: {e.response.status_code} - {e.response.text}")
            self._access_token = None
            self._token_expires_at = 0
            return None
        except Exception as e:
            print(f"An unexpected error occurred while getting GigaChat token: {e}")
            self._access_token = None
            self._token_expires_at = 0
            return None

    async def _make_completion_request(self, payload: dict) -> Optional[dict]:
        """Выполняет запрос к эндпоинту chat/completions."""
        access_token = await self._get_access_token()
        if not access_token:
            return None

        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Authorization": f"Bearer {access_token}",
        }

        try:
            response = await self._http_client.post(GIGACHAT_COMPLETIONS_URL, headers=headers, json=payload, timeout=30.0)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            print(f"GigaChat API error: {e.response.status_code} - {e.response.text}")
            return None
        except httpx.ReadTimeout:
            print("GigaChat API request timed out.")
            return None
        except Exception as e:
            print(f"An unexpected error occurred during GigaChat completion request: {e}")
            return None

    async def generate_product_description(
        self,
        product_name: str,
        characteristics: Dict[str, str],
        category: str
    ) -> Optional[str]:
        """Генерирует продающее описание товара с помощью GigaChat."""
        if not self.auth_key:
            return None
        
        characteristics_str = "\n".join([f"- {k}: {v}" for k, v in characteristics.items()])
        
        prompt = f"""Создай привлекательное и продающее описание товара для интернет-магазина меховых изделий.

Название товара: {product_name}
Категория: {category}

Характеристики:
{characteristics_str}

Требования к описанию:
- Длина: 150-200 слов
- Стиль: элегантный, премиальный
- Подчеркни качество, стиль и уникальность
- Используй эмоциональные триггеры
- Без излишних технических деталей

Описание:"""
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "Ты профессиональный копирайтер для премиального fashion-бренда."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 300,
        }
        
        response_data = await self._make_completion_request(payload)
        if response_data and response_data.get("choices"):
            return response_data["choices"][0]["message"]["content"].strip()
        return None

    async def get_personalized_recommendations(
        self,
        user_history: List[Dict],
        available_products: List[Dict],
        limit: int = 5
    ) -> List[int]:
        """Получает персональные рекомендации с помощью GigaChat."""
        fallback = [p["id"] for p in available_products[:limit]]
        if not self.auth_key or not user_history:
            return fallback
        
        history_str = "\n".join([
            f"- {item['name']} ({item['category']}, цена: {item['price']} руб.)"
            for item in user_history[:10]
        ])
        
        products_str = "\n".join([
            f"{i+1}. ID:{p['id']} - {p['name']} ({p['category']}, {p['price']} руб.)"
            for i, p in enumerate(available_products)
        ])
        
        prompt = f"""На основе истории покупок/просмотров пользователя порекомендуй {limit} наиболее подходящих товаров.

История покупок/просмотров:
{history_str}

Доступные товары:
{products_str}

Верни только ID товаров через запятую, без лишних слов, пробелов и объяснений. Например: 12,45,78,23,56"""
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "Ты AI-ассистент для персонализированных рекомендаций товаров."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.2,
            "max_tokens": 50,
        }

        response_data = await self._make_completion_request(payload)
        if response_data and response_data.get("choices"):
            content = response_data["choices"][0]["message"]["content"].strip()
            try:
                product_ids = [int(id_str.strip()) for id_str in content.split(",") if id_str.strip().isdigit()]
                return product_ids[:limit]
            except (ValueError, AttributeError):
                print(f"GigaChat returned non-parsable recommendations: {content}")

        return fallback
    
    async def generate_sales_assistant_response(
        self,
        user_question: str,
        context: Optional[Dict] = None
    ) -> str:
        """AI-ассистент по продажам для ответов на вопросы клиентов."""
        if not self.auth_key:
            return "Извините, AI-ассистент временно недоступен."
        
        context_str = f"\n\nКонтекст:\n{json.dumps(context, ensure_ascii=False, indent=2)}" if context else ""
        
        prompt = f"""Ты профессиональный консультант в премиальном магазине меховых изделий и шуб. 
Ответь на вопрос клиента вежливо, профессионально и информативно.{context_str}

Вопрос клиента: {user_question}

Ответ:"""
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "Ты эксперт по меховым изделиям с 20-летним опытом. Даешь точные, полезные советы."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 500,
        }
        
        response_data = await self._make_completion_request(payload)
        if response_data and response_data.get("choices"):
            return response_data["choices"][0]["message"]["content"].strip()
        
        return "Извините, произошла ошибка. Попробуйте переформулировать вопрос."
    
    async def predict_demand(
        self,
        product_data: Dict,
        historical_sales: List[Dict]
    ) -> Dict:
        """Прогнозирует спрос на товар с помощью GigaChat."""
        fallback = {"prediction": "medium", "confidence": 0.5, "reasoning": "Unable to analyze"}
        if not self.auth_key:
            return fallback
        
        sales_summary = f"Средние продажи за месяц: {sum([s['quantity'] for s in historical_sales]) / max(len(historical_sales), 1):.1f} шт."
        
        prompt = f"""Проанализируй спрос на товар:

Товар: {product_data['name']}
Категория: {product_data['category']}
Цена: {product_data['price']} руб.
{sales_summary}

Оцени ожидаемый спрос на следующий месяц (high/medium/low) и уверенность в прогнозе (0-1).
Верни ответ в формате JSON, и только его. Пример: {{"prediction": "...", "confidence": 0.0, "reasoning": "..."}}"""
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "Ты аналитик данных в e-commerce. Твой ответ - это всегда только JSON."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.3,
            "max_tokens": 200,
        }
        
        response_data = await self._make_completion_request(payload)
        if response_data and response_data.get("choices"):
            content = response_data["choices"][0]["message"]["content"].strip()
            try:
                if "```json" in content:
                    content = content.split("```json")[1].split("```").strip()
                return json.loads(content)
            except (json.JSONDecodeError, IndexError):
                print(f"GigaChat returned non-JSON demand prediction: {content}")

        return fallback


llm_service = _LLMService()