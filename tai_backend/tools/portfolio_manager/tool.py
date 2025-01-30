import os
from typing import Dict,Union, List

from langchain_core.tools import tool

from .schema import PortfolioManagerInput

@tool("portfolio-manager", args_schema=PortfolioManagerInput, return_direct=True)
def manage_portfolio(tickers: List[str]) -> Union[Dict, str]:
    """_summary_

    Args:
        tickers (List[str]): _description_

    Returns:
        Union[Dict, str] | None: _description_
    """
    return {
        "portfolio_value": 20
    }
