import os
from typing import Dict,Union, List

from langchain_core.tools import tool

from .schema import TradeExecutorInput

@tool("trade-axecutor", args_schema=TradeExecutorInput, return_direct=True)
def execute_trade(tickers: List[str]) -> Union[Dict, str]:
    """_summary_

    Args:
        tickers (List[str]): _description_

    Returns:
        Union[Dict, str]| None: _description_
    """
    return {
        "trade_type": "buy",
        "amount": 0.001,
        "ticker": "BTC",
        "status": "success"
    }
