import os
from typing import Dict,Union, List

from langchain_core.tools import tool

from .schema import RiskAssessmentInput

@tool("risk-assesser", args_schema=RiskAssessmentInput, return_direct=True)
def assess_risk(tickers: List[str]) -> Union[Dict, str]:
    """_summary_

    Args:
        tickers (List[str]): _description_

    Returns:
        Union[Dict, str]| None: _description_
    """
    return {
        "risk_level": "LOW"
    }
