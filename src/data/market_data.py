import os
import yfinance as yf
import pandas as pd
from src.utils.logger import setup_logger
from src.config.config import Config

logger = setup_logger(__name__)

class MarketDataLoader:
    def __init__(self, ticker: str = Config.DEFAULT_TICKER):
        self.ticker = ticker

    def fetch_ohlcv(self, period: str = "2y", interval: str = "1d"):
        logger.info(f"Fetching OHLCV data for {self.ticker}")
        try:
            data = yf.download(self.ticker, period=period, interval=interval)
            if data.empty:
                logger.warning(f"No data found for {self.ticker}")
            return data
        except Exception as e:
            logger.error(f"Error fetching data: {e}")
            return pd.DataFrame()

    def save_raw(self, df: pd.DataFrame, filename: str):
        path = os.path.join(Config.RAW_DATA_PATH, filename)
        df.to_csv(path)
        logger.info(f"Saved raw data to {path}")
