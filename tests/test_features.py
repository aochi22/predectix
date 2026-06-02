import pytest
import pandas as pd
import numpy as np
from src.features.technical import TechnicalIndicators

@pytest.fixture
def sample_data():
    dates = pd.date_range(start="2023-01-01", periods=100)
    data = {
        "Open": np.random.randn(100) + 100,
        "High": np.random.randn(100) + 102,
        "Low": np.random.randn(100) + 98,
        "Close": np.random.randn(100) + 100,
        "Volume": np.random.randint(1000, 5000, 100)
    }
    return pd.DataFrame(data, index=dates)

def test_rsi_calculation(sample_data):
    df = TechnicalIndicators.add_rsi(sample_data)
    assert "RSI" in df.columns
    assert not df["RSI"].isna().all()
    # RSI should be between 0 and 100
    valid_rsi = df["RSI"].dropna()
    assert (valid_rsi >= 0).all() and (valid_rsi <= 100).all()

def test_macd_calculation(sample_data):
    df = TechnicalIndicators.add_macd(sample_data)
    assert "MACD" in df.columns
    assert "MACD_Signal" in df.columns

def test_all_indicators(sample_data):
    df = TechnicalIndicators.add_all(sample_data)
    expected_cols = ["RSI", "MACD", "MACD_Signal", "ATR", "SMA_20", "SMA_50", "Volatility"]
    for col in expected_cols:
        assert col in df.columns
