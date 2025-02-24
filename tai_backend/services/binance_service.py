import os
from dotenv import load_dotenv
from binance import Client, BinanceSocketManager
from binance.exceptions import BinanceAPIException
from pydantic import BaseModel
import traceback

load_dotenv()

API_KEY = os.environ.get("BINANCE_API_KEY")
API_SECRET = os.environ.get("BINANCE_API_SECRET")

if not API_KEY or not API_SECRET:
    raise ValueError("Binance configurations missing")

class TickerPriceData(BaseModel):
    symbol: str
    priceChangePercent: str
    volume: str
    openPrice: str
    highPrice: str
    lowPrice: str
    priceChange: str
    lastPrice: str
    

class BinanceApiService(object):
    def __init__(self):
        self.client = self.init_binance_client(api_key=API_KEY, api_secret=API_SECRET)
        
    def init_binance_client(self, api_key, api_secret, isTestnet=True):
        try:
            return Client(
            api_key=api_key, 
            api_secret=api_secret, 
            testnet=isTestnet
        )
        except BinanceAPIException as e:
            traceback.print_exc(f"Failed to instantiate binance client {e.message}")
            return f"Client error {e.message}"
        
    def get_avg_price(self, symbol: str):
        try:
            ticker = f"{symbol}USDT"
            ticker = ticker.upper()
            return self.client.get_avg_price(symbol=ticker)
        except BinanceAPIException as e:
            traceback.print_exc(f"Failed to load {ticker} price from binance {e.message}")
            return f"Failed to load {ticker} price from binance {e.message}"
                
    def get_ticker(self, symbol:str):
        try:
            ticker = f"{symbol}USDT"
            ticker = ticker.upper()
            return self.client.get_ticker(symbol=ticker)
        except BinanceAPIException as e:
            traceback.print_exc(f"Failed to load {symbol} price from binance {e.message}")    
            return f"Failed to load {symbol} price from binance {e.message}"
        
    def get_historical_k_lines(self, symbol: str):
        pass