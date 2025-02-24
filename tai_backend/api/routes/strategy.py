from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List
from tai_backend.models.schema import (
    StrategyCreate,
    StrategyUpdate,
    StrategyResponse,
    PaginationParams,
    PaginatedResponse,
    StrategyType,
    TimeFrame
)
from tai_backend.core.database import supabase
from tai_backend.services.ai_engine.agent import TradingAgent
from pydantic import UUID4
from typing import Optional

router = APIRouter()

@router.post("/strategies/", response_model=StrategyResponse)
async def create_strategy(strategy: StrategyCreate):
    try:
        trading_agent = TradingAgent()
        
        # AI analysis of strategy
        analysis = await trading_agent.analyze_strategy(
            strategy_type=strategy.type,
            parameters=strategy.parameters
        )
        
        # Create strategy in database
        result = supabase.table('Strategy').insert({
            "name": strategy.name,
            "description": strategy.description,
            "user_id": str(strategy.user_id),
            "type": strategy.type.value,
            "parameters": strategy.parameters,
            "indicators": strategy.indicators,
            "timeframe": strategy.timeframe.value,
            "ai_analysis": analysis
        }).execute()
        
        return StrategyResponse(**result.data[0])
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/strategies/", response_model=PaginatedResponse)
async def list_strategies(
    pagination: PaginationParams = Depends(),
    strategy_type: Optional[StrategyType] = None,
    timeframe: Optional[TimeFrame] = None
):
    try:
        query = supabase.table('Strategy')
        
        if strategy_type:
            query = query.eq('type', strategy_type.value)
        if timeframe:
            query = query.eq('timeframe', timeframe.value)
        
        # Get total count
        total = len(query.execute().data)
        
        # Apply pagination
        query = query.range(
            (pagination.page - 1) * pagination.limit,
            pagination.page * pagination.limit - 1
        )
        
        result = query.execute()
        
        return PaginatedResponse(
            items=[StrategyResponse(**item) for item in result.data],
            total=total,
            page=pagination.page,
            pages=(total + pagination.limit - 1) // pagination.limit,
            has_next=pagination.page * pagination.limit < total,
            has_prev=pagination.page > 1
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/strategies/{strategy_id}", response_model=StrategyResponse)
async def get_strategy(strategy_id: UUID4):
    try:
        result = supabase.table('Strategy').select(
            "*",
            "risk_settings(*)",
            "performance(*)"
        ).eq('id', str(strategy_id)).single().execute()
        
        if not result.data:
            raise HTTPException(status_code=404, detail="Strategy not found")
            
        return StrategyResponse(**result.data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.patch("/strategies/{strategy_id}", response_model=StrategyResponse)
async def update_strategy(strategy_id: UUID4, strategy: StrategyUpdate):
    try:
        # Get existing strategy
        existing = supabase.table('Strategy').select("*").eq('id', str(strategy_id)).single().execute()
        
        if not existing.data:
            raise HTTPException(status_code=404, detail="Strategy not found")
        
        # Update only provided fields
        update_data = strategy.dict(exclude_unset=True)
        
        if update_data:
            result = supabase.table('Strategy').update(
                update_data
            ).eq('id', str(strategy_id)).execute()
            
            return StrategyResponse(**result.data[0])
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))