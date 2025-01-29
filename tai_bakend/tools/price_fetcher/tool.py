import os
from typing import Dict,Union

from langchain_core.tools import tool

from .schema import TickerPriceFetcherInput

@tool("get-ticker-price", args_schema=TickerPriceFetcherInput, return_direct=True)
def fetch_latest_ticker_price(ticker: str) -> Union[Dict, str]:
    pass 
