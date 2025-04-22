from fastapi import FastAPI, Depends, HTTPException, Path, Query, Request
import uvicorn # type: ignore
from dotenv import load_dotenv
from datetime import datetime, UTC
from fastapi.middleware.cors import CORSMiddleware # type: ignore
from tai_backend.chain import create_graph
from tai_backend.chat_input_types import ChatInputType 
from langserve import add_routes # type: ignore
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from tai_backend.services.binance_service import BinanceApiService
from tai_backend.services.market_data_service import MarketDataService
from tai_backend.services.technical_analysis_service import TechnicalAnalyzer
from tai_backend.services.database.database_service import DatabaseService
from tai_backend.models.schema import AnalysisSuccessResponse, AnalysisErrorResponse, MockNativeBalanceInput, MockNativeBalanceResponse, MockWalletERC20BalanceInput, MockWalletERC20BalanceResponse
from tai_backend.models.schema import MockAiModelInferenceInput
from tai_backend.exceptions.custom_exceptions import DataFetchError, IndicatorCalculationError
from tai_backend.routes import api_key
from tai_backend.core.api_auth import securely_verify_api_key, verify_api_key_from_request
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate

from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from typing import Annotated

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

import time
import logging
import sys
import signal

from uuid import uuid4

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

origins = [
    "http://localhost",
    "http://localhost:3000",
    "https://tai-ai.ajirapay.finance",
    "*.ajirapay.finance"
]

limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="TaiAi Backend",
    version="1.0.0",
    description="Tai AI backend server using Langchain's Runnable interface"
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.include_router(api_key.router, prefix="/api/v1")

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
database_service = DatabaseService()

graph = create_graph()
    
runnable = graph.with_types(input_type=ChatInputType, output_type=dict)
    
add_routes(app, runnable, path="/api/chat", playground_type="chat")

def handle_shutdown():
    print("Shutting down gracefully...")
    sys.exit(0)

signal.signal(signal.SIGTERM, lambda signum, frame: handle_shutdown())

async def log_api_request(
    request: Request, 
    api_key: dict = Depends(verify_api_key_from_request)
):
    start_time = time.time()
    client_ip = get_remote_address(request)
    endpoint = str(request.url.path)
    method = request.method
    
    identifier = api_key.get("identifier", None)
    
    if not identifier or len(identifier) != 8:
        logger.error(f"Invalid identifier length or missing: {identifier}")
        raise HTTPException(status_code=401, detail="Invalid API key identifier")
    
    user_id = api_key.get("userId", None)
    
    if not user_id:
        logger.error(f"Missing user ID for identifier: {identifier}")
        raise HTTPException(status_code=404, detail="Missing user ID for identifier")
    
    try:
        yield #process the request 
        status_code = "200"
        error_message = None
        
    except HTTPException as e:
        status_code = str(e.status_code)
        error_message = e.detail
        raise
    
    except Exception as e:
        status_code = "500"
        error_message = str(e)
        raise
    finally:
        response_time_ms = int((time.time() - start_time) * 1000)
        request_timestamp = datetime.now(UTC).isoformat()
        
        #log to database
        try:
            database_service.log_api_request(
                id=str(uuid4()),
                api_key_id=identifier,
                endpoint=endpoint,
                method=method,
                status_code=status_code,
                request_timestamp=request_timestamp,
                response_time_ms=response_time_ms,
                client_ip=client_ip,
                error_message=error_message,
                user_id=user_id
            )
        except Exception as e:
            logger.error(f"Failed to log request: {str(e)}")

# Dependency
def get_technical_analyzer(
    ticker: Annotated[str, Path(title="The asset symbol (e.g., BTC-USD)", pattern=r"^[A-Z0-9-]+$")],
    period: Annotated[str, Query(title="Time period for analysis", examples=["1y", "1mo"], pattern=r"^(1y|1mo|1d|1h)$")] = "1y"
) -> TechnicalAnalyzer:
    #days = {'1y': 365, '1mo': 30, '1d': 1, '1h': 1}
    analyzer = TechnicalAnalyzer(symbol=ticker, period=period)
    #analyzer.interval = '1h' if period == '1h' else '1d'
    return analyzer

@app.get("/")
@limiter.exempt
def home():
    return {
        "status": "Active",
        "date": datetime.now()
}

@app.get("/health")
@limiter.exempt
def health():
    return {
        "status": "Active",
        "version": "1.0.0",
}

@app.get("/api/v1/{ticker}/price", summary="Get the ticker price information")
def get_ticker_price(
    ticker: Annotated[str, Path(title="The ticker of the asset to fetch price for")],
    _log: None = Depends(log_api_request)
):
    data = binance_service.get_ticker(ticker)
    json_response = jsonable_encoder(data)
    
    return JSONResponse(content=json_response)

@app.get("/api/v1/{ticker}/avg-price", summary="Get the ticker average price")
def get_ticker_average_price(
    ticker: Annotated[str, Path(title="The ticker of the asset to fetch the average price for")],
    _log: None = Depends(log_api_request)
):
    data = binance_service.get_avg_price(ticker)
    json_response = jsonable_encoder(data)
    
    return JSONResponse(content=json_response)

@app.get(
    '/api/v1/{ticker}/analysis', 
    summary="Performs technical analysis on the given crypto asset ticker",
    response_model=AnalysisSuccessResponse,
    responses={
        200: {"model": AnalysisSuccessResponse, "description": "Successful analysis"},
        400: {"model": AnalysisErrorResponse, "description": "Invalid ticker or period"},
        500: {"model": AnalysisErrorResponse, "description": "Server error during analysis"}
    }
)
async def get_technical_indicators(
    #ticker: Annotated[str, Path(title="The asset symbol to perform technical analysis on")]
    analyzer: TechnicalAnalyzer = Depends(get_technical_analyzer),
    _log: None = Depends(log_api_request)
):
    try:
        # trend, latest_data = technical_analyzer.analyze_asset_trend(symbol=f"{ticker}", period="1y")
        
        # data = {
        #     "success": True,
        #     "message": "Success",
        #     "error": "",
        #     "trend": trend,
        #     "data": latest_data
        # }
        
        # json_response = jsonable_encoder(data)
        # return JSONResponse(content=json_response)
        trend, latest_data = analyzer.analyze_asset_trend()
        latest_data['timestamp'] = datetime.now().isoformat()

        return JSONResponse(
            content={
                "success": True,
                "message": "Success",
                "error": "",
                "trend": trend,
                "data": latest_data
            },
            headers={"Cache-Control": "no-store"}
        )
    except DataFetchError as e:
        raise HTTPException(
            status_code=500,
            detail={
                "success": False,
                "message": "",
                "error": f"Data fetch failed: {str(e)}",
                "trend": None,
                "data": None
            }
        )
    except IndicatorCalculationError as e:
        raise HTTPException(
            status_code=500,
            detail={
                "success": False,
                "message": "",
                "error": f"Indicator calculation failed: {str(e)}",
                "trend": None,
                "data": None
            }
        )
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail={
                "success": False,
                "message": "",
                "error": f"Invalid input: {str(e)}",
                "trend": None,
                "data": None
            }
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "success": False,
                "message": "",
                "error": f"Unexpected server error: {str(e)}",
                "trend": None,
                "data": None
            }
        )
        
@app.get("/api/v1/markets/summary", summary="Get the top global assets by market cap")
def get_top_assets_by_marketcap(
    _log: None = Depends(log_api_request)
):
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

@app.post(
    "/api/v1/wallet/balance/native", 
    summary="Get the native balance of an address on the specififed network.",
    response_model=MockNativeBalanceResponse
    )    
async def mock_get_native_balance(
    request: MockNativeBalanceInput,
    _log: None = Depends(log_api_request)
):
    walletAddress = request.walletAddress
    network = request.network
    
    return MockNativeBalanceResponse(network=network, address=walletAddress, balance="1 ETH")
 
@app.post(
    "/api/v1/wallet/balance/erc20", 
    summary="Get the ERC20 balance of an address for the specified token address on the specififed network.",
    response_model=MockWalletERC20BalanceResponse
    )    
def mock_get_erc20_balance(
    request: MockWalletERC20BalanceInput,
    _log: None = Depends(log_api_request)
):
    walletAddress = request.walletAddress
    tokenAddress = request.tokenAddress
    
    token = {
        "address": tokenAddress,
        "symbol": "USDT",
        "name": "USD Tether"
    }
    
    return MockWalletERC20BalanceResponse(address=walletAddress, balance="1 USDT", token=token)

@app.post("/api/v1/models/{modeld}/predict", summary="Query an AI model for some inferencing")
async def query_model(
    query: MockAiModelInferenceInput,
    _log: None = Depends(log_api_request)
):
    system_message = "You are Tai, an autonomous crypto agent designed and developed by Ajira Pay Finance. Answer the users' question with as much clarity as possible."
    
    _query = query.query
    
    messages = [
        SystemMessage(system_message),
        HumanMessage(_query),
    ]
    
    # prompt_template = ChatPromptTemplate.from_messages(
    #     [("system", system_message), ("user", f"{_query}")]
    # )
    
    llm = init_chat_model(model="gpt-4o-mini", model_provider='openai')
    
    #prompt = prompt_template.invoke(query)

    result = llm.invoke(messages)
    
    return result.content
    
def start() -> None:
    print("Starting server...")
    uvicorn.run(app, host='127.0.0.1', port=8000)
    
if __name__ == "__main__":
    start()