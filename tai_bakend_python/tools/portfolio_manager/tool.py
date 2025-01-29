import os
from typing import Dict,Union, List

from langchain_core.tools import tool

from .schema import PortfolioManagerInput

@tool("portfolio-manager", args_schema=PortfolioManagerInput, return_direct=True)
def analyze_markets(tickers: List[str]) -> Union[Dict, str]:
    pass 
