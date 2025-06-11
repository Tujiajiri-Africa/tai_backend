import sys
import pandas as pd
import numpy as np
import yfinance as yf
import ta
from typing import Optional, Dict, Tuple, Union
from datetime import datetime, timedelta
import logging
from tai_backend.exceptions.custom_exceptions import DataFetchError, IndicatorCalculationError
from curl_cffi import requests

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('technical_analysis.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class TechnicalAnalyzer:
    """Class to perform technical analysis on financial price data."""
    
    def __init__(self, symbol: str = 'BTC-USD', period: str = '1y'):
        """
        Initialize the TechnicalAnalyzer with a symbol and period.

        Args:
            symbol (str): The asset ticker symbol (e.g., 'BTC-USD').
            period (str): The time period for data (e.g., '1y', '1mo').
        """
        self.symbol = symbol
        self.period = period
        self._data_cache: Optional[pd.DataFrame] = None

    def fetch_historical_data(self) -> pd.DataFrame:
        """
        Fetch historical price data from Yahoo Finance.

        Returns:
            pd.DataFrame: Historical data with OHLCV columns.

        Raises:
            DataFetchError: If data fetch fails or returns empty.
        """
        if self._data_cache is not None:
            logger.info(f"Using cached data for {self.symbol}")
            return self._data_cache

        try:
            session = requests.Session(impersonate="chrome")
            end_date = datetime.now()
            days = max({'1y': 365, '1mo': 30, '1d': 1, '1h': 1}.get(self.period, 365), 30)
            start_date = end_date - timedelta(days=days)
            interval = '1h' if self.period == '1h' else '1d'
            
            logger.info(f"Fetching data for {self.symbol} from {start_date} to {end_date}")
            
            ticker = yf.Ticker(self.symbol, session=session)
            data = ticker.history(
                start=start_date,
                end=end_date,
                interval=interval,
                timeout=10
            )
            
            if data.empty:
                raise DataFetchError("No data returned from Yahoo Finance")
            
            data = data.dropna()
            data.index = pd.to_datetime(data.index)
            data['Volume'] = data['Volume'].astype(float)
            self._data_cache = data  # Cache the data
            logger.info("Data fetched and cleaned successfully")
            return data

        except Exception as e:
            logger.error(f"Error fetching data: {str(e)}", exc_info=True)
            raise DataFetchError(f"Failed to fetch data: {str(e)}")

    def _calc_trend_indicators(self, data: pd.DataFrame) -> Dict[str, pd.Series]:
        """Calculate trend-based technical indicators."""
        try:
            return {
                "SMA_20": ta.trend.SMAIndicator(data['Close'], window=20).sma_indicator(),
                "EMA_20": ta.trend.EMAIndicator(data['Close'], window=20).ema_indicator(),
                "MACD": ta.trend.MACD(data['Close']).macd(),
                "MACD_SIGNAL": ta.trend.MACD(data['Close']).macd_signal(),
                "MACD_DIFF": ta.trend.MACD(data['Close']).macd_diff(),
                "ICHIMOKU_A": ta.trend.IchimokuIndicator(data['High'], data['Low']).ichimoku_a(),
                "ICHIMOKU_B": ta.trend.IchimokuIndicator(data['High'], data['Low']).ichimoku_b()
            }
        except Exception as e:
            raise IndicatorCalculationError(f"Error in trend indicators: {str(e)}")

    def _calc_momentum_indicators(self, data: pd.DataFrame) -> Dict[str, pd.Series]:
        """Calculate momentum-based technical indicators."""
        try:
            stochastic = ta.momentum.StochasticOscillator(data['High'], data['Low'], data['Close'])
            return {
                "RSI": ta.momentum.RSIIndicator(data['Close'], window=14).rsi(),
                "STOCH_K": stochastic.stoch(),
                "STOCH_D": stochastic.stoch_signal(),
                "CCI": ta.trend.CCIIndicator(data['High'], data['Low'], data['Close'], window=20).cci()
            }
        except Exception as e:
            raise IndicatorCalculationError(f"Error in momentum indicators: {str(e)}")

    def _calc_volatility_indicators(self, data: pd.DataFrame) -> Dict[str, pd.Series]:
        """Calculate volatility-based technical indicators."""
        try:
            bb = ta.volatility.BollingerBands(data['Close'])
            return {
                "BB_UPPER": bb.bollinger_hband(),
                "BB_LOWER": bb.bollinger_lband(),
                "BB_MIDDLE": bb.bollinger_mavg(),
                "ATR": ta.volatility.AverageTrueRange(data['High'], data['Low'], data['Close'], window=14).average_true_range()
            }
        except Exception as e:
            raise IndicatorCalculationError(f"Error in volatility indicators: {str(e)}")

    def _calc_volume_indicators(self, data: pd.DataFrame) -> Dict[str, pd.Series]:
        """Calculate volume-based technical indicators."""
        try:
            if "Volume" not in data.columns or data['Volume'].empty:
                logger.warning("Volume data not available, skipping OBV")
                return {"OBV": pd.Series([0.0] * len(data), index=data.index)}
            return {
                "OBV": ta.volume.OnBalanceVolumeIndicator(data['Close'], data['Volume']).on_balance_volume()
            }
        except Exception as e:
            raise IndicatorCalculationError(f"Error in volume indicators: {str(e)}")

    def calculate_indicators(self) -> Tuple[pd.DataFrame, Dict[str, pd.Series]]:
        """
        Calculate all technical indicators.

        Returns:
            Tuple[pd.DataFrame, Dict[str, pd.Series]]: Raw data and calculated indicators.

        Raises:
            IndicatorCalculationError: If indicator calculation fails.
        """
        data = self.fetch_historical_data()
        indicators = {}
        try:
            indicators.update(self._calc_trend_indicators(data))
            indicators.update(self._calc_momentum_indicators(data))
            indicators.update(self._calc_volatility_indicators(data))
            indicators.update(self._calc_volume_indicators(data))
            return data, indicators
        except IndicatorCalculationError as e:
            logger.error(f"Indicator calculation failed: {str(e)}")
            raise

    def analyze_asset_trend(self, bullish_threshold: int = 2, bearish_threshold: int = -2) -> Tuple[str, Dict[str, float]]:
        """
        Analyze current trend based on indicators using a scoring system.

        Args:
            bullish_threshold (int): Minimum score for bullish trend (default: 2).
            bearish_threshold (int): Maximum score for bearish trend (default: -2).

        Returns:
            Tuple[str, Dict[str, float]]: Trend ('Bullish', 'Bearish', 'Neutral') and latest indicator values.

        Raises:
            DataFetchError, IndicatorCalculationError: If data fetch or indicator calculation fails.
        """
        data, indicators = self.calculate_indicators()
        
        try:
            latest_data = {
                'open': float(data['Open'].iloc[-1]),
                'close': float(data['Close'].iloc[-1]),
                'high': float(data['High'].iloc[-1]),
                'low': float(data['Low'].iloc[-1]),
                'volume': float(data['Volume'].iloc[-1]),
                
            }
            
            # Handle NaN by converting to None
            for key, val in indicators.items():
                latest_val = val.iloc[-1]
                latest_data[key] = float(latest_val) if not pd.isna(latest_val) else None
                
            #latest_data.update({key: float(val.iloc[-1]) for key, val in indicators.items()})
            
            # Scoring system
            score = 0
            if latest_data['close'] > (latest_data['SMA_20'] or 0):
                score += 1
            else:
                score -= 1
            if latest_data['MACD'] > (latest_data['MACD_SIGNAL'] or 0):
                score += 1
            else:
                score -= 1
            if 30 < latest_data['RSI'] < 70:
                score += 0
            elif latest_data['RSI'] > 70:
                score -= 1
            elif latest_data['RSI'] < 30:
                score += 1
            if latest_data['STOCH_K'] > (latest_data['STOCH_D'] or 0):
                score += 1
            else:
                score -= 1
            if latest_data['close'] > (latest_data['ICHIMOKU_A'] or 0):
                score += 1
            else:
                score -= 1

            # Determine trend
            if score >= bullish_threshold:
                trend = "Bullish"
            elif score <= bearish_threshold:
                trend = "Bearish"
            else:
                trend = "Neutral"
                
            logger.info(f"Trend score: {score}, Determined trend: {trend}")
            return trend, latest_data
        
        except Exception as e:
            logger.error(f"Error analyzing trend: {str(e)}", exc_info=True)
            raise IndicatorCalculationError(f"Trend analysis failed: {str(e)}")

# Example usage
# if __name__ == "__main__":
#     analyzer = TechnicalAnalyzer(symbol="BTC-USD", period="1y")
#     try:
#         trend, latest_data = analyzer.analyze_asset_trend()
#         print(f"Trend: {trend}")
#         print("Latest Data:", latest_data)
#     except (DataFetchError, IndicatorCalculationError) as e:
#         print(f"Error: {str(e)}")