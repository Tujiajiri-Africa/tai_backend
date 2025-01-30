import os
from typing import Dict,Union, List

from langchain_core.tools import tool

from .schema import TechnicalAnalysisInput

@tool("technical-analyzer", args_schema=TechnicalAnalysisInput, return_direct=True)
def perform_technical_analysis(tickers: List[str]) -> Union[Dict, str]:
    """_summary_

    Args:
        tickers (List[str]): _description_

    Returns:
        Union[Dict, str]: _description_
    """
    return {
        "SMA_20": 55,
        "EMA_50": 70
    }
