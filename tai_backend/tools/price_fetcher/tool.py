import os
import json
import requests

from dotenv import load_dotenv

from typing import Dict,Union

from langchain_core.tools import tool

from .schema import TickerPriceFetcherInput
from binance import Client
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

load_dotenv()

@tool("get-historical-prices", args_schema=TickerPriceFetcherInput, return_direct=True)
def fetch_historical_prices(ticker: str) -> Union[Dict, str]:
    """_summary_

    Args:
        ticker (str): _description_

    Raises:
        ValueError: _description_

    Returns:
        Union[Dict, str]: _description_
    """
    api_key = os.environ.get("BINANCE_API_KEY")
    api_secret = os.environ.get("BINANCE_API_SECRET")
    
    if not api_key or not api_secret:
        raise ValueError("Binance configurations missing.")
    
    client = Client(
        api_key=api_key,
        api_secret=api_secret,
        testnet=True
    )

@tool("get-ticker-price", args_schema=TickerPriceFetcherInput, return_direct=True)
def fetch_latest_ticker_price(ticker: str) -> Union[Dict, str]:
    """_summary_

    Args:
        ticker (str): _description_

    Returns:
        Union[Dict, str]: _description_
    """
    ticker = ticker.upper()
    
    symbol = ticker + "USDT"
    
    endpoint = f"https://api1.binance.com/api/v3/ticker/price?symbol={symbol}"
    
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(endpoint, headers=headers)
        response.raise_for_status()
        
        data = response.json() 
        
        print(data)
        
        return {
            'symbol': data['symbol'],
            'price': data['price']
        }
    except requests.exceptions.RequestException as err:
        print(err)
        return f"There was an error fetching the {ticker} price. Please check back later"
        
    
    
    
