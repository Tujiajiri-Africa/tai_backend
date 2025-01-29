
from langchain.pydantic_v1 import BaseModel, Field
from typing import List, Optional

class RiskAssessmentInput(BaseModel):
    tickers: List[str] = Field(..., description="List of asset tickers to analyze")
    