import pytest
import pandas as pd
from src.data.market_data import MarketDataLoader

def test_market_data_fetch():
    loader = MarketDataLoader(ticker="QQQ")
    # Fetch a small amount of data for testing
    df = loader.fetch_ohlcv(period="5d", interval="1d")
    assert not df.empty
    assert "Close" in df.columns
    assert len(df) > 0

def test_market_data_invalid_ticker():
    loader = MarketDataLoader(ticker="INVALID_TICKER_123")
    df = loader.fetch_ohlcv(period="5d", interval="1d")
    # yfinance usually returns empty df for invalid tickers
    assert df.empty
