import os
from dotenv import load_dotenv

from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from fastapi import HTTPException
import requests
from moralis import evm_api

load_dotenv()

MORALIS_API_KEY = os.environ.get("MORALIS_API_KEY")

if not MORALIS_API_KEY:
    raise ValueError("Missing key")

class MarketDataService(object):  
    def get_evm_data(self):
        result = evm_api.market_data.get_top_crypto_currencies_by_market_cap(
             api_key=MORALIS_API_KEY,
        )
        
        return result
    
    def get_top_performing_assets(self):
        try:
            endpoint = "https://deep-index.moralis.io/api/v2.2/market-data/global/market-cap"
            headers = {
                "Content-Type": "application/json",
                "Accept": "application/json",
                "X-API-Key": f"{MORALIS_API_KEY}"
            }
            
            response = requests.get(endpoint, headers=headers)
            response.raise_for_status()
            
            data = response.json()
            
            return data
            
        except requests.exceptions.RequestException as e:
            print(e)
            return HTTPException(500, detail="Failed to fetch top assets")