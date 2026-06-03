import pandas as pd
import numpy as np
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

class TechnicalIndicators:
    @staticmethod
    def add_rsi(df: pd.DataFrame, period: int = 14):
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))
        return df

    @staticmethod
    def add_macd(df: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9):
        exp1 = df['Close'].ewm(span=fast, adjust=False).mean()
        exp2 = df['Close'].ewm(span=slow, adjust=False).mean()
        df['MACD'] = exp1 - exp2
        df['MACD_Signal'] = df['MACD'].ewm(span=signal, adjust=False).mean()
        return df

    @staticmethod
    def add_atr(df: pd.DataFrame, period: int = 14):
        high_low = df['High'] - df['Low']
        high_close = np.abs(df['High'] - df['Close'].shift())
        low_close = np.abs(df['Low'] - df['Close'].shift())
        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        true_range = np.max(ranges, axis=1)
        df['ATR'] = true_range.rolling(window=period).mean()
        return df

    @staticmethod
    def add_bollinger(df: pd.DataFrame, period: int = 20):
        sma = df['Close'].rolling(window=period).mean()
        std = df['Close'].rolling(window=period).std()
        df['BB_upper'] = sma + 2 * std
        df['BB_lower'] = sma - 2 * std
        df['BB_width'] = (df['BB_upper'] - df['BB_lower']) / sma
        return df

    @staticmethod
    def add_all(df: pd.DataFrame):
        logger.info("Adding technical indicators")
        df = TechnicalIndicators.add_rsi(df)
        df = TechnicalIndicators.add_macd(df)
        df = TechnicalIndicators.add_atr(df)
        df = TechnicalIndicators.add_bollinger(df)
        df['SMA_20']       = df['Close'].rolling(window=20).mean()
        df['SMA_50']       = df['Close'].rolling(window=50).mean()
        df['Volatility']   = df['Close'].pct_change().rolling(window=20).std()
        df['MACD_Hist']    = df['MACD'] - df['MACD_Signal']
        df['Momentum']     = df['Close'] - df['Close'].shift(10)
        df['Volume_Change']= df['Volume'].pct_change().rolling(window=5).mean()
        return df
