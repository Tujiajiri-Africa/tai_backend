import sys
import pandas as pd
import numpy as np
import ta.momentum
import ta.trend
import ta.volatility
import yfinance as yf
import ta
from typing import Optional, Dict, Tuple
from datetime import datetime, timedelta
import logging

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
    """Class to perform technical analysis on Bitcoin price data"""
    
    def __init__(self):
        pass
    
    def fetch_historical_data(self, symbol: str = 'BTC-USD', period: str = '1y'):
        """Fetch historical price data from Yahoo Finance"""
        
        try:
            end_date = datetime.now() 
            start_date = end_date - timedelta(days=365 if period == '1y' else 30)
            
            logger.info(f"Fetching data for {symbol} from {start_date} to {end_date}")

            ticker = yf.Ticker(symbol)
            data = ticker.history(
                start=start_date,
                end=end_date,
                interval='1d',
                timeout=10
            )
            
            
            if data.empty:
                logger.error("No data returned from Yahoo Finance")
                return False
            
            data = data.dropna()
            data.index = pd.to_datetime(data.index)
            data['Volume'] = data['Volume'].astype(float)
            logger.info("Data fetched and cleaned successfully")
                       
            return data
        except Exception as e:
            logger.error(f"Error fetching data: {str(e)}", exc_info=True)
            return False
            
    def calculate_indicators(self, symbol: str, period: str):
        """Calculate various technical indicators"""
        
        data = self.fetch_historical_data(symbol=symbol, period=period)    
        if data is None or data.empty:
            return None

        try:
            results = {}
            
            #Moving Averages
            results["SMA_20"] = ta.trend.SMAIndicator(data['Close'], window=20).sma_indicator()
            results["EMA_20"] = ta.trend.EMAIndicator(data['Close'], window=20).ema_indicator()
            
            #RSI
            results['RSI'] = ta.momentum.RSIIndicator(data['Close'], window=14).rsi()
            
            #MACD
            macd = ta.trend.MACD(data['Close'])
            results['MACD'] = macd.macd()
            results['MACD_SIGNAL'] = macd.macd_signal()
            results['MACD_DIFF'] = macd.macd_diff()
            
            #Bollinger Bands
            bb = ta.volatility.BollingerBands(data['Close'])
            results['BB_UPPER'] = bb.bollinger_hband()
            results['BB_LOWER'] = bb.bollinger_lband()
            results['BB_MIDDLE'] = bb.bollinger_mavg()
            
            results['ATR'] = ta.volatility.AverageTrueRange(
                data['High'], data['Low'], data['Close'], window=14
            ).average_true_range()
            
            stochastic = ta.momentum.StochasticOscillator(
                data['High'], data['Low'], data['Close']
            )
            
            results['STOCH_K'] = stochastic.stoch()
            
            results['STOCH_D'] = stochastic.stoch_signal()
            
            if "Volume" in data.columns and not data['Volume'].empty:
                results['OBV'] = ta.volume.OnBalanceVolumeIndicator(
                    data['Close'], data['Volume']
                ).on_balance_volume()
            else:
                logger.warning("Volume data not available, skipping OBV")
                
            results['CCI'] = ta.trend.CCIIndicator(
                data['High'], data['Low'], data['Close'], window=20
            ).cci()
            
            ichimoku = ta.trend.IchimokuIndicator(
                data['High'], data['Low']
            )
            
            results['ICHIMOKU_A'] = ichimoku.ichimoku_a()
            results['ICHIMOKU_B'] = ichimoku.ichimoku_b()
            
            return data, results
            
        except Exception as e:
            logger.error(f"Error calculating indicators: {str(e)}", exc_info=True)
            return None
        
    def analyze_asset_trend(self, symbol: str, period: str) -> Tuple[str, dict]:
        """Analyze current trend based on indicators"""
         
        data, indicators = self.calculate_indicators(symbol=symbol, period=period)
        
        if not indicators:
            return "Unable to analyze", {}
        
        try:
            latest_data = {
                'open': float(data['Open'].iloc[-1]),
                'close': float(data['Close'].iloc[-1]),
                'high': float(data['High'].iloc[-1]),
                'low': float(data['Low'].iloc[-1]),
                'volume': float(data['Volume'].iloc[-1]),
                'sma_20': float(indicators['SMA_20'].iloc[-1]),
                'ema_20': float(indicators['EMA_20'].iloc[-1]),
                'rsi': float(indicators['RSI'].iloc[-1]),
                'macd': float(indicators['MACD'].iloc[-1]),
                'macd_signal': float(indicators['MACD_SIGNAL'].iloc[-1]),  
                'bb_upper': float(indicators['BB_UPPER'].iloc[-1]),
                'bb_lower': float(indicators['BB_LOWER'].iloc[-1]),
                'bb_middle': float(indicators['BB_MIDDLE'].iloc[-1]),
                'stoch_k': float(indicators['STOCH_K'].iloc[-1]),
                'stoch_d': float(indicators['STOCH_D'].iloc[-1]),
                'obv': float(indicators['OBV'].iloc[-1]),
                'atr': float(indicators['ATR'].iloc[-1]),
                'cci': float(indicators['CCI'].iloc[-1]),
                'ichimoku_a': float(indicators['ICHIMOKU_A'].iloc[-1]),
                'ichimoku_b': float(indicators['ICHIMOKU_B'].iloc[-1])
            }
            
            # bullish_conditions = (
            #     latest_data['close'] > latest_data['sma_20'] and
            #     latest_data['macd'] > latest_data['macd_signal'] and
            #     30 < latest_data['rsi'] < 70 and
            #     latest_data['stoch_k'] > latest_data['stoch_d'] and
            #     latest_data['close'] > latest_data['ichimoku_a']
            # )
            
            # bearish_conditions = (
            #     latest_data['close'] < latest_data['sma_20'] and
            #     latest_data['macd'] < latest_data['macd_signal'] and
            #     latest_data['rsi'] > 70 and
            #     latest_data['stoch_k'] < latest_data['stoch_d']
            # )
            
            # trend = "Bullish" if bullish_conditions else "Bearish" if bearish_conditions else "Neutral"

            price_above_sma = latest_data['close'] > latest_data['sma_20']
            macd_bullish = latest_data['macd'] > latest_data['macd_signal']
            rsi_moderate = 30 < latest_data['rsi'] < 70
            stoch_bullish = latest_data['stoch_k'] > latest_data['stoch_d']
            ichimoku_bullish = latest_data['close'] > latest_data['ichimoku_a']
            
            # Scoring system: +1 for bullish, -1 for bearish
            score = 0
            if price_above_sma:
                score += 1
            else:
                score -= 1
            if macd_bullish:
                score += 1
            else:
                score -= 1
            if rsi_moderate:
                score += 0  # Neutral impact, but used as a filter
            elif latest_data['rsi'] > 70:
                score -= 1  # Overbought, bearish tilt
            elif latest_data['rsi'] < 30:
                score += 1  # Oversold, bullish tilt
            if stoch_bullish:
                score += 1
            else:
                score -= 1
            if ichimoku_bullish:
                score += 1
            else:
                score -= 1

            # Determine trend based on score
            if score >= 2:
                trend = "Bullish"
            elif score <= -2:
                trend = "Bearish"
            else:
                trend = "Neutral"     
            # if(latest_data['close'] > latest_data['sma_20'] and 
            #    latest_data['close'] > latest_data['ema_20'] and 
            #    latest_data['macd'] > latest_data['macd_signal'] and 
            #    30 < latest_data['rsi'] < 70):
            #     trend = "Bullish"
                
            # elif (latest_data['close'] < latest_data['sma_20'] and 
            #       latest_data['close'] < latest_data['ema_20'] and 
            #       latest_data['macd'] < latest_data['macd_signal']):
            #     trend = "Bearish"
            # else:
            #     trend = "Neutral"
                
            logger.info(f"Current trend determined: {trend}")
            return trend, latest_data
        
        except Exception as e:
            logger.error(f"Error analyzing trend: {str(e)}", exc_info=True)
            return "Error in analysis", {}
    
    