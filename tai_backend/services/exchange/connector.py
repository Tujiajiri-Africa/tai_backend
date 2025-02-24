# app/services/exchange/connector.py
from abc import ABC, abstractmethod
from typing import Dict, List

class ExchangeConnector(ABC):
    @abstractmethod
    async def get_market_data(self, symbol: str, timeframe: str) -> Dict:
        pass
    
    @abstractmethod
    async def place_order(self, order_data: Dict) -> Dict:
        pass
    
    @abstractmethod
    async def get_account_balance(self) -> Dict:
        pass

class BinanceConnector(ExchangeConnector):
    # Implement Binance-specific methods
    pass