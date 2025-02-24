from dataclasses import dataclass
from typing import Optional
from tai_backend.services.ai_engine.agent import TradingAgent

@dataclass
class PositionRisk:
    max_loss: float
    current_exposure: float
    risk_ratio: float
    recommendation: str

class RiskManager:
    def __init__(self, risk_settings: dict):
        self.settings = risk_settings
        self.trading_agent = TradingAgent()
    
    async def evaluate_position_risk(self, position_data: dict) -> PositionRisk:
        risk_analysis = await self.trading_agent.create_risk_manager().run(
            position_data=position_data,
            market_conditions=self.get_market_conditions()
        )
        
        return self.calculate_risk_metrics(risk_analysis)