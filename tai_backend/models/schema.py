from enum import Enum
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, UUID4, validator, Json
from decimal import Decimal

# Enums
class StrategyType(str, Enum):
    GRID = "GRID"
    DCA = "DCA"
    MOMENTUM = "MOMENTUM"
    CUSTOM = "CUSTOM"
    MEAN_REVERSION = "MEAN_REVERSION"
    TREND_FOLLOWING = "TREND_FOLLOWING"
    STATISTICAL_ARBITRAGE = "STATISTICAL_ARBITRAGE"
    MARKET_MAKING = "MARKET_MAKING"

class TimeFrame(str, Enum):
    M1 = "M1"
    M5 = "M5"
    M15 = "M15"
    M30 = "M30"
    H1 = "H1"
    H4 = "H4"
    D1 = "D1"

# Base Models
class RiskSettingsBase(BaseModel):
    max_loss: float = Field(..., gt=0, le=100)
    stop_loss: Optional[float] = Field(None, gt=0)
    take_profit: Optional[float] = Field(None, gt=0)
    max_exposure: float = Field(..., gt=0)
    max_drawdown: Optional[float] = None
    position_size: Optional[float] = Field(None, gt=0, le=100)
    leverage_limit: Optional[float] = Field(None, ge=1)

class StrategyBase(BaseModel):
    name: str
    description: Optional[str] = None
    type: StrategyType
    parameters: Optional[Dict[str, Any]] = None
    indicators: Optional[Dict[str, Any]] = None
    timeframe: TimeFrame

# Request Models
class StrategyCreate(StrategyBase):
    user_id: UUID4
    risk_settings: Optional[RiskSettingsBase] = None

class StrategyUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = None
    indicators: Optional[Dict[str, Any]] = None
    timeframe: Optional[TimeFrame] = None
    risk_settings: Optional[RiskSettingsBase] = None

class BacktestCreate(BaseModel):
    strategy_id: UUID4
    start_date: datetime
    end_date: datetime
    initial_capital: float = Field(..., gt=0)
    trading_pair: str
    parameters: Optional[Dict[str, Any]] = None

# Response Models
class RiskSettingsResponse(RiskSettingsBase):
    id: UUID4
    strategy_id: UUID4
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class StrategyPerformanceResponse(BaseModel):
    id: UUID4
    strategy_id: UUID4
    win_rate: float = Field(..., ge=0, le=100)
    profit_factor: float
    sharpe_ratio: float
    sorting_ratio: float
    max_drawdown: float
    total_trades: int
    period: str
    created_at: datetime

    class Config:
        from_attributes = True

class StrategyResponse(StrategyBase):
    id: UUID4
    user_id: UUID4
    created_at: datetime
    updated_at: datetime
    risk_settings: Optional[List[RiskSettingsResponse]] = None
    performance: Optional[List[StrategyPerformanceResponse]] = None

    class Config:
        from_attributes = True

class BacktestResponse(BaseModel):
    id: UUID4
    strategy_id: UUID4
    start_date: datetime
    end_date: datetime
    initial_capital: float
    final_capital: float
    total_return: float
    max_drawdown: float
    sharpe_ratio: float
    trades: List[Dict[str, Any]]
    created_at: datetime

    class Config:
        from_attributes = True

# Trading Models
class OrderCreate(BaseModel):
    strategy_id: UUID4
    trading_pair: str
    side: str = Field(..., pattern="^(BUY|SELL)$")
    order_type: str = Field(..., pattern="^(MARKET|LIMIT)$")
    quantity: float = Field(..., gt=0)
    price: Optional[float] = Field(None, gt=0)
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None

class OrderResponse(OrderCreate):
    id: UUID4
    status: str
    filled_quantity: float
    average_price: float
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Pagination
class PaginationParams(BaseModel):
    page: int = Field(1, ge=1)
    limit: int = Field(10, ge=1, le=100)

class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    page: int
    pages: int
    has_next: bool
    has_prev: bool

class WorkflowState(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    STOPPED = "STOPPED"

class WorkflowType(str, Enum):
    BACKTEST = "BACKTEST"
    LIVE_TRADING = "LIVE_TRADING"
    OPTIMIZATION = "OPTIMIZATION"
    ANALYSIS = "ANALYSIS"

class WorkflowCreate(BaseModel):
    workflow_type: WorkflowType
    strategy_id: UUID4
    parameters: Dict[str, Any]
    schedule: Optional[str] = None  # Cron expression for scheduled workflows

class WorkflowResponse(WorkflowCreate):
    id: UUID4
    state: WorkflowState
    created_at: datetime
    updated_at: datetime
    results: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

class AnalaysisData(BaseModel):
    open: float
    close: float
    high: float
    low: float
    volume: float
    SMA_20: float
    EMA_20: float
    MACD: float
    MACD_SIGNAL: float
    MACD_DIFF: float
    ICHIMOKU_A: float
    ICHIMOKU_B: float
    RSI: float
    STOCH_K: float
    STOCH_D: float
    CCI: float
    BB_UPPER: float
    BB_LOWER: float
    BB_MIDDLE: float
    ATR: float
    OBV: float
    timestamp: str
        
class AnalysisSuccessResponse(BaseModel):
    success: bool = True
    message: str = "Success"
    error: str = ""
    trend: str
    data: AnalaysisData

class AnalysisErrorResponse(BaseModel):
    success: bool = False
    message: str = ""
    error: str
    trend: Optional[str] = None
    data: Optional[dict] = None
    
class NewApiKeyRequest(BaseModel):
    name: str
    project_id: str
    description: Optional[str] = None
    user_id: str
    environment: Optional[str] = "prod"
    
class NewApiKeyResponse(BaseModel):
    plaintext_key: str    
    id: str

class MockNativeBalanceInput(BaseModel):
    walletAddress: str
    network: Optional[str]

class MockNativeBalanceResponse(BaseModel):
    address: str
    network: str
    balance: str

class ERC20Detail(BaseModel):
    address: str
    name: str
    symbol: str
    
class MockWalletERC20BalanceInput(BaseModel):
    tokenAddress: str
    walletAddress: str
    network: Optional[str]

class MockWalletERC20BalanceResponse(BaseModel):
    address: str
    balance: str
    token: ERC20Detail

class MockAiModelInferenceInput(BaseModel):
    query: str
    maxTokens: Optional[int]
    model: Optional[str]