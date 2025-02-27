from abc import ABC, abstractmethod
from typing import Dict, List
from binance.client import Client
from binance.enums import *

class ExchangeConnector(ABC):
    @abstractmethod
    async def get_market_data(self, symbol: str, timeframe: str) -> Dict:
        """Fetch market data for a given symbol and timeframe."""
        pass
    
    @abstractmethod
    async def place_order(self, order_data: Dict) -> Dict:
        """Place an order on the exchange."""
        pass
    
    @abstractmethod
    async def get_account_balance(self) -> Dict:
        """Fetch the account balance."""
        pass

class BinanceConnector(ExchangeConnector):
    def __init__(self, api_key: str, api_secret: str, is_testnst: bool = True):
        self.client = Client(api_key=api_key, api_secret=api_secret, testnet=is_testnst)
    
    async def get_market_data(self, symbol: str, timeframe: str) -> Dict:
        """
        Fetch market data for a given symbol and timeframe.

        :param symbol: The trading pair symbol (e.g., 'BTCUSDT')
        :param timeframe: The timeframe for the market data (e.g., '1h')
        :return: A dictionary containing the market data
        """
        try:
            klines = self.client.get_klines(symbol=symbol, interval=timeframe)
            return {"symbol": symbol, "timeframe": timeframe, "data": klines}
        except Exception as e:
            return {"error": str(e)}
    
    async def place_order(self, order_data: Dict) -> Dict:
        """
        Place an order on the exchange.

        :param order_data: A dictionary containing order details
        :return: A dictionary containing the order response
        """
        try:
            order = self.client.create_order(
                symbol=order_data["symbol"],
                side=order_data["side"],
                type=order_data["type"],
                quantity=order_data["quantity"],
                price=order_data.get("price")
            )
            return order
        except Exception as e:
            return {"error": str(e)}
    
    async def get_account_balance(self) -> Dict:
        """
        Fetch the account balance.

        :return: A dictionary containing the account balance
        """
        try:
            balance = self.client.get_account()
            return balance['balances']
        except Exception as e:
            return {"error": str(e)}