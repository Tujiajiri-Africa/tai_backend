import pytest
from tai_backend.services.ai_engine.base import BaseStrategy

class TestStrategy(BaseStrategy):
    async def analyze_market(self, data: dict):
        return {"test": "data"}

@pytest.mark.asyncio
async def test_strategy_analysis():
    strategy = TestStrategy()
    result = await strategy.analyze_market({"test": "data"})
    assert result is not None