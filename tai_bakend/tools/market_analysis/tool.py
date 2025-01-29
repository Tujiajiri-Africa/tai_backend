import os
from typing import Dict,Union, List

from langchain_core.tools import tool

from .schema import MarketAnalysisInput

@tool("market-analyzer", args_schema=MarketAnalysisInput, return_direct=True)
def analyze_markets(tickers: List[str]) -> Union[Dict, str]:
    pass 
