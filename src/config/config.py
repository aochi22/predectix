import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    ALPHA_VANTAGE_KEY = os.getenv("ALPHA_VANTAGE_KEY")
    NEWS_API_KEY = os.getenv("NEWS_API_KEY")
    FRED_API_KEY = os.getenv("FRED_API_KEY")
    POSTGRES_URL = os.getenv("POSTGRES_URL")
    
    DEFAULT_TICKER = "QQQ"
    DATA_PATH = "data"
    RAW_DATA_PATH = os.path.join(DATA_PATH, "raw")
    PROCESSED_DATA_PATH = os.path.join(DATA_PATH, "processed")
    FINAL_DATA_PATH = os.path.join(DATA_PATH, "final")
    
    # NLP Config
    FINBERT_MODEL = "yiyanghkust/finbert-tone"
    
    # Model Config
    MODEL_PATH = os.getenv("MODEL_PATH", "models/sentix_model.json")
    
    # Feature Config
    TECHNICAL_INDICATORS = ["RSI", "MACD", "ATR", "SMA_20", "SMA_50"]
