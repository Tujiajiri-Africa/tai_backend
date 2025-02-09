
#from pydantic import BaseModel, Field
from langchain.pydantic_v1 import BaseModel, Field

class TickerPriceFetcherInput(BaseModel):
    ticker: str = Field(...,description="The ticker of asset symbol")