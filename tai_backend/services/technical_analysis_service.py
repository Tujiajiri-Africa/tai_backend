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
            logger.info("Data fetched and cleaned successfully")
            print(data)
                       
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
                'open': data['Open'].iloc[-1],
                'close': data['Close'].iloc[-1],
                'high': data['High'].iloc[-1],
                'low': data['Low'].iloc[-1],
                #'volume': data['Volume'].iloc[-1],
                'sma_20': indicators['SMA_20'].iloc[-1],
                'ema_20': indicators['EMA_20'].iloc[-1],
                'rsi': indicators['RSI'].iloc[-1],
                'macd': indicators['MACD'].iloc[-1],
                'macd_signal': indicators['MACD_SIGNAL'].iloc[-1],  
                'bb_upper': indicators['BB_UPPER'].iloc[-1],
                'bb_lower': indicators['BB_LOWER'].iloc[-1],
                'bb_middle': indicators['BB_MIDDLE'].iloc[-1]
            }
            
            if(latest_data['close'] > latest_data['sma_20'] and 
               latest_data['close'] > latest_data['ema_20'] and 
               latest_data['macd'] > latest_data['macd_signal'] and 
               30 < latest_data['rsi'] < 70):
                trend = "Bullish"
                
            elif (latest_data['close'] < latest_data['sma_20'] and 
                  latest_data['close'] < latest_data['ema_20'] and 
                  latest_data['macd'] < latest_data['macd_signal']):
                trend = "Bearish"
            else:
                trend = "Neutral"
                
            logger.info(f"Current trend determined: {trend}")
            return trend, latest_data
        
        except Exception as e:
            logger.error(f"Error analyzing trend: {str(e)}", exc_info=True)
            return "Error in analysis", {}
    
    