
from pydantic import BaseModel, Field
from typing import List, Optional

class PortfolioManagerInput(BaseModel):
    tickers: List[str] = Field(..., description="List of asset tickers to analyze")
    