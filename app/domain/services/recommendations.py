"""
Recommendation system using Strategy pattern.
Multiple recommendation strategies: collaborative filtering, content-based, LLM-powered.
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from sqlalchemy import select, and_, func
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from decimal import Decimal

from app.infrastructure.database.models import (
    Product, ProductView, Order, order_items, RecommendationLog, Category
)
from app.infrastructure.integrations.llm import llm_service


class RecommendationStrategy(ABC):
    """Abstract recommendation strategy."""
    
    @abstractmethod
    async def get_recommendations(
        self,
        session: AsyncSession,
        user_id: Optional[int],
        product_id: Optional[int],
        limit: int
    ) -> List[Product]:
        """Get product recommendations."""
        pass


class ContentBasedStrategy(RecommendationStrategy):
    """Content-based recommendations (same category/parent category, similar price)."""
    
    async def get_recommendations(
        self,
        session: AsyncSession,
        user_id: Optional[int],
        product_id: Optional[int],
        limit: int = 5
    ) -> List[Product]:
        """
        Recommend similar products.
        First, looks in the same category. If not enough, looks in the parent category.
        """
        if not product_id:
            return await self._get_popular_products(session, limit)
        
        result = await session.execute(
            select(Product).options(selectinload(Product.category)).where(Product.id == product_id)
        )
        source_product = result.scalars().first()
        
        if not source_product:
            return []

        recommendations = []
        
        price_range = source_product.price * Decimal('0.3')
        
        result = await session.execute(
            select(Product)
            .where(
                and_(
                    Product.category_id == source_product.category_id,
                    Product.id != product_id,
                    Product.is_active.is_(True),
                    Product.price.between(
                        source_product.price - price_range,
                        source_product.price + price_range
                    )
                )
            )
            .order_by(func.random())
            .limit(limit)
        )
        recommendations.extend(result.scalars().all())

        if len(recommendations) < limit and source_product.category and source_product.category.parent_id:
            existing_ids = {p.id for p in recommendations}
            existing_ids.add(product_id)
            
            remaining_limit = limit - len(recommendations)
            
            result = await session.execute(
                select(Product)
                .where(
                    and_(
                        Product.category_id == source_product.category.parent_id,
                        Product.id.notin_(existing_ids),
                        Product.is_active.is_(True)
                    )
                )
                .order_by(func.random())
                .limit(remaining_limit)
            )
            recommendations.extend(result.scalars().all())

        return recommendations[:limit]
    
    async def _get_popular_products(self, session: AsyncSession, limit: int) -> List[Product]:
        """Get popular products based on views."""
        result = await session.execute(
            select(Product)
            .where(Product.is_active == True)
            .order_by(Product.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())


class CollaborativeFilteringStrategy(RecommendationStrategy):
    """Collaborative filtering: users who bought X also bought Y."""
    
    async def get_recommendations(
        self,
        session: AsyncSession,
        user_id: Optional[int],
        product_id: Optional[int],
        limit: int = 5
    ) -> List[Product]:
        """Recommend based on what other users bought."""
        if not product_id:
            return []
        
        result = await session.execute(
            select(order_items.c.order_id)
            .where(order_items.c.product_id == product_id)
            .distinct()
        )
        order_ids = [row[0] for row in result.all()]
        
        if not order_ids:
            return []
        
        result = await session.execute(
            select(
                order_items.c.product_id,
                func.count(order_items.c.product_id).label('count')
            )
            .where(
                and_(
                    order_items.c.order_id.in_(order_ids),
                    order_items.c.product_id != product_id
                )
            )
            .group_by(order_items.c.product_id)
            .order_by(func.count(order_items.c.product_id).desc())
            .limit(limit)
        )
        
        product_ids = [row[0] for row in result.all()]
        
        if not product_ids:
            return []
        
        result = await session.execute(
            select(Product)
            .where(
                and_(
                    Product.id.in_(product_ids),
                    Product.is_active.is_(True)
                )
            )
        )
        
        return list(result.scalars().all())


class PersonalizedLLMStrategy(RecommendationStrategy):
    """LLM-powered personalized recommendations."""
    
    def __init__(self):
        self.llm_service = llm_service
    
    async def get_recommendations(
        self,
        session: AsyncSession,
        user_id: Optional[int],
        product_id: Optional[int],
        limit: int = 5
    ) -> List[Product]:
        """Get LLM-powered personalized recommendations."""
        if not user_id:
            return []
        
        user_history = await self._get_user_history(session, user_id)
        
        if not user_history:
            return []
        
        result = await session.execute(
            select(Product).where(Product.is_active == True).limit(50)
        )
        available_products = list(result.scalars().all())
        
        if not available_products:
            return []
            
        history_data = [
            {
                "name": p.name,
                "category": p.category.name if hasattr(p, 'category') else "Unknown",
                "price": float(p.price)
            }
            for p in user_history
        ]
        
        products_data = [
            {
                "id": p.id,
                "name": p.name,
                "category": p.category.name if hasattr(p, 'category') else "Unknown",
                "price": float(p.price)
            }
            for p in available_products
        ]
        
        recommended_ids = await self.llm_service.get_personalized_recommendations(
            user_history=history_data,
            available_products=products_data,
            limit=limit
        )
        
        if recommended_ids:
            result = await session.execute(
                select(Product).where(Product.id.in_(recommended_ids))
            )
            products = result.scalars().all()
            
            product_dict = {p.id: p for p in products}
            return [product_dict[pid] for pid in recommended_ids if pid in product_dict]
        
        return []
    
    async def _get_user_history(self, session: AsyncSession, user_id: int) -> List[Product]:
        result = await session.execute(
            select(Product)
            .join(ProductView, Product.id == ProductView.product_id)
            .where(ProductView.user_id == user_id)
            .order_by(ProductView.created_at.desc())
            .limit(10)
        )
        viewed = list(result.scalars().all())
        
        result = await session.execute(
            select(Product)
            .join(order_items, Product.id == order_items.c.product_id)
            .join(Order, order_items.c.order_id == Order.id)
            .where(Order.user_id == user_id)
            .order_by(Order.created_at.desc())
            .limit(10)
        )
        purchased = list(result.scalars().all())
        
        seen = set()
        history = []
        for p in purchased + viewed:
            if p.id not in seen:
                seen.add(p.id)
                history.append(p)
        
        return history


class HybridRecommendationStrategy(RecommendationStrategy):
    """Hybrid strategy combining multiple approaches."""
    
    def __init__(self):
        self.content_based = ContentBasedStrategy()
        self.collaborative = CollaborativeFilteringStrategy()
        self.llm_based = PersonalizedLLMStrategy()
    
    async def get_recommendations(
        self,
        session: AsyncSession,
        user_id: Optional[int],
        product_id: Optional[int],
        limit: int = 5
    ) -> List[Product]:
        """Combine multiple recommendation strategies."""
        all_recommendations = []
        
        if user_id:
            llm_recs = await self.llm_based.get_recommendations(
                session, user_id, product_id, limit=limit//2
            )
            all_recommendations.extend(llm_recs)
        
        if product_id:
            collab_recs = await self.collaborative.get_recommendations(
                session, user_id, product_id, limit=limit//2
            )
            all_recommendations.extend(collab_recs)
        
        if len(all_recommendations) < limit:
            content_recs = await self.content_based.get_recommendations(
                session, user_id, product_id, limit=limit
            )
            all_recommendations.extend(content_recs)
        
        seen = set()
        unique_recommendations = []
        for product in all_recommendations:
            if product.id not in seen:
                seen.add(product.id)
                unique_recommendations.append(product)
        
        return unique_recommendations[:limit]


class RecommendationService:
    """
    Main recommendation service using Strategy pattern.
    Allows switching between different recommendation algorithms.
    """
    
    def __init__(self, session: AsyncSession, strategy: Optional[RecommendationStrategy] = None):
        self.session = session
        self.strategy = strategy or HybridRecommendationStrategy()
    
    def set_strategy(self, strategy: RecommendationStrategy):
        """Change recommendation strategy at runtime."""
        self.strategy = strategy
    
    async def get_recommendations(
        self,
        user_id: Optional[int] = None,
        product_id: Optional[int] = None,
        limit: int = 5,
        log: bool = True
    ) -> List[Product]:
        """Get product recommendations using current strategy."""
        recommendations = await self.strategy.get_recommendations(
            self.session, user_id, product_id, limit
        )
        
        if log and recommendations and user_id and product_id:
            await self._log_recommendations(
                user_id, product_id, recommendations
            )
        
        return recommendations
    
    async def _log_recommendations(
        self,
        user_id: int,
        product_id: int,
        recommendations: List[Product]
    ):
        """Log recommendations for effectiveness tracking."""
        strategy_name = self.strategy.__class__.__name__
        
        for idx, product in enumerate(recommendations):
            log_entry = RecommendationLog(
                user_id=user_id,
                product_id=product_id,
                recommended_product_id=product.id,
                strategy=strategy_name,
                score=1.0 / (idx + 1)
            )
            self.session.add(log_entry)
        
        await self.session.commit()
    
    async def track_recommendation_click(
        self,
        user_id: int,
        product_id: int,
        recommended_product_id: int
    ):
        """Track when user clicks on a recommendation."""
        result = await self.session.execute(
            select(RecommendationLog)
            .where(
                and_(
                    RecommendationLog.user_id == user_id,
                    RecommendationLog.product_id == product_id,
                    RecommendationLog.recommended_product_id == recommended_product_id
                )
            )
            .order_by(RecommendationLog.created_at.desc())
            .limit(1)
        )
        log = result.scalars().first()
        
        if log:
            log.was_clicked = True
            await self.session.commit()
    
    async def track_recommendation_purchase(
        self,
        user_id: int,
        recommended_product_id: int
    ):
        """Track when user purchases a recommended product."""
        result = await self.session.execute(
            select(RecommendationLog)
            .where(
                and_(
                    RecommendationLog.user_id == user_id,
                    RecommendationLog.recommended_product_id == recommended_product_id,
                    RecommendationLog.was_clicked == True
                )
            )
            .order_by(RecommendationLog.created_at.desc())
            .limit(1)
        )
        log = result.scalars().first()
        
        if log:
            log.was_purchased = True
            await self.session.commit()
    
    async def get_recommendation_effectiveness(self) -> dict:
        """Get analytics on recommendation effectiveness."""
        result = await self.session.execute(
            select(
                RecommendationLog.strategy,
                func.count(RecommendationLog.id).label('total'),
                func.sum(func.cast(RecommendationLog.was_clicked, func.Integer)).label('clicks'),
                func.sum(func.cast(RecommendationLog.was_purchased, func.Integer)).label('purchases')
            )
            .group_by(RecommendationLog.strategy)
        )
        
        stats = {}
        for row in result.all():
            strategy, total, clicks, purchases = row
            stats[strategy] = {
                "total": total,
                "clicks": clicks or 0,
                "purchases": purchases or 0,
                "ctr": (clicks or 0) / total if total > 0 else 0,
                "conversion_rate": (purchases or 0) / total if total > 0 else 0
            }
        
        return stats