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
        self.client = Client(
            api_key=API_KEY, 
            api_secret=API_SECRET, 
            testnet=True
        )
        
    def get_avg_price(self, ticker: str):
        try:
            ticker= ticker.upper()
            return self.client.get_avg_price(symbol=f"{ticker}USDT")
        except BinanceAPIException as e:
            print(f"Error")
            traceback.print_exc(f"Failed to load {ticker} price from binance {e.message}")
                
    def get_ticker(self, symbol:str):
        try:
            symbol = symbol.upper()
            return self.client.get_ticker(symbol=f"{symbol}USDT")
        except BinanceAPIException as e:
            print(f"Error")
            traceback.print_exc(f"Failed to load {symbol} price from binance {e.message}")    