
#from pydantic import BaseModel, Field
from pydantic import BaseModel, Field

class TickerPriceFetcherInput(BaseModel):
    ticker: str = Field(...,description="The ticker of asset symbol")