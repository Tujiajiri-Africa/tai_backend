from fastapi import FastAPI, Path, Query # type: ignore
import uvicorn # type: ignore
from dotenv import load_dotenv
from datetime import datetime
from fastapi.middleware.cors import CORSMiddleware # type: ignore
from tai_backend.chain import create_graph
from tai_backend.chat_input_types import ChatInputType 
from langserve import add_routes # type: ignore
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from tai_backend.services.binance_service import BinanceApiService
from tai_backend.services.market_data_service import MarketDataService
from tai_backend.services.technical_analysis_service import TechnicalAnalyzer

from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from typing import Annotated

load_dotenv()

origins = [
    "http://localhost",
    "http://localhost:3000",
    "https://tai-ai.ajirapay.finance",
    "*.ajirapay.finance"
]

app = FastAPI(
    title="TaiAi Backend",
    version="1.0.0",
    description="Tai AI backend server using Langchain's Runnable interface"
)

#app.add_middleware(TrustedHostMiddleware, allowed_hosts=["*.yourdomain.com"])
#from fastapi_limiter import FastAPILimiter
#from fastapi_limiter.depends import RateLimiter
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

binance_service = BinanceApiService()
market_servive = MarketDataService()
technical_analyzer = TechnicalAnalyzer()

graph = create_graph()
    
runnable = graph.with_types(input_type=ChatInputType, output_type=dict)
    
add_routes(app, runnable, path="/api/chat", playground_type="chat")
    
@app.get("/")
def home():
    return {
        "status": "Active",
        "date": datetime.now()
}

@app.get("/health")
def health():
    return {
        "status": "Active",
        "version": "1.0.0",
}

@app.get("/api/v1/{ticker}/price", summary="Get the ticker price information")
def get_ticker_price(
    ticker: Annotated[str, Path(title="The ticker of the asset to fetch price for")],
):
    data = binance_service.get_ticker(ticker)
    json_response = jsonable_encoder(data)
    
    return JSONResponse(content=json_response)

@app.get("/api/v1/{ticker}/avg-price", summary="Get the ticker average price")
def get_ticker_average_price(
    ticker: Annotated[str, Path(title="The ticker of the asset to fetch the average price for")],
):
    data = binance_service.get_avg_price(ticker)
    json_response = jsonable_encoder(data)
    
    return JSONResponse(content=json_response)

@app.get('/api/v1/{ticker}/analysis', summary="Performs technical analysis on the given crypto asset ticker")
def get_technical_indicators(
    ticker: Annotated[str, Path(title="The asset symbol to perform technical analysis on")]
):
    try:
        trend, latest_data = technical_analyzer.analyze_asset_trend(symbol=f"{ticker}", period="1y")
        
        data = {
            "success": True,
            "message": "Success",
            "error": "",
            "trend": trend,
            "data": latest_data
        }
        
        json_response = jsonable_encoder(data)
        return JSONResponse(content=json_response)
    except Exception as e:
        error = {
            "success": False,
            "message": "",
            "error": "Server  Error",
            "data": None,
            "trend": None
        }
        
        json_response = jsonable_encoder(error)
        return JSONResponse(content=json_response)

@app.get("/api/v1/markets/summary", summary="Get the top global assets by market cap")
def get_top_assets_by_marketcap():
    data = market_servive.get_top_performing_assets()
    json_response = jsonable_encoder(data)
    
    return JSONResponse(content=json_response)

@app.get("/api/v1/tokenmeta/test", summary="Get the test token metadata")
def get_test_token_metadata():
    return {
        "name": "Test AJP",
        "symbol": "tAJP",
        "description":"An autonomous multiagent crypto assistant",
        "image":"https://raw.githubusercontent.com/Tujiajiri-Africa/AjiraPayFinance-Presale-UI/main/src/assets/ajira_pay_logo.jpg"
    }
    
def start() -> None:
    print("Starting server...")
    uvicorn.run(app, host='127.0.0.1', port=8000)
    
if __name__ == "__main__":
    start()