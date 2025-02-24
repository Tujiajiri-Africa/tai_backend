from abc import ABC, abstractmethod

class BaseStrategy(ABC):
    @abstractmethod
    async def analyze_market(self, data: dict):
        pass
    
    @abstractmethod
    async def generate_signals(self, analysis: dict):
        pass
    
    @abstractmethod
    async def execute_trade(self, signal: dict):
        pass