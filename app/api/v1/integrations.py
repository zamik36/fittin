"""
Integrations endpoints (DaData, LLM Assistant).
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.schemas import (
    AddressSuggestion, AssistantQuery, AssistantResponse,
    ProductDescriptionGenerate
)
from app.infrastructure.integrations.dadata import DaDataService
from app.infrastructure.integrations.llm import llm_service
from app.infrastructure.database.session import get_db


router = APIRouter(prefix="/integrations", tags=["Integrations"])


@router.get("/address/suggest", response_model=List[AddressSuggestion])
async def suggest_address(
    query: str = Query(..., min_length=3),
    count: int = Query(default=10, ge=1, le=20)
):
    """Get address suggestions from DaData."""
    dadata_service = DaDataService()
    
    try:
        suggestions = await dadata_service.suggest_address(query, count)
        
        return [
            AddressSuggestion(
                value=s["value"],
                postal_code=s["data"].get("postal_code"),
                city=s["data"].get("city"),
                street=s["data"].get("street")
            )
            for s in suggestions
        ]
    finally:
        await dadata_service.close()


@router.post("/assistant", response_model=AssistantResponse)
async def ask_assistant(
    query: AssistantQuery,
    session: AsyncSession = Depends(get_db)
):
    """AI sales assistant for customer questions."""
    
    if not llm_service.is_available:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI assistant is not available"
        )
    
    answer = await llm_service.generate_sales_assistant_response(
        user_question=query.question,
        context=query.context
    )
    
    return AssistantResponse(answer=answer)


@router.post("/generate-description")
async def generate_description(
    data: ProductDescriptionGenerate
):
    """Generate product description using LLM."""
    
    if not llm_service.is_available:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="LLM service is not available"
        )
    
    description = await llm_service.generate_product_description(
        product_name=data.product_name,
        characteristics=data.characteristics,
        category=data.category
    )
    
    if not description:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate description"
        )
    
    return {"description": description}