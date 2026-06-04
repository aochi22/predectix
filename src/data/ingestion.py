import pandas as pd
from src.data.market_data import MarketDataLoader
from src.features.technical import TechnicalIndicators
from src.config.config import Config
from src.utils.logger import setup_logger
import os

logger = setup_logger(__name__)

def run_ingestion(ticker: str = Config.DEFAULT_TICKER):
    logger.info(f"Starting ingestion for {ticker}")
    
    loader = MarketDataLoader(ticker)
    df = loader.fetch_ohlcv(period="5y")
    
    if df.empty:
        logger.error("No data fetched. Aborting ingestion.")
        return
    
    # Flatten MultiIndex if present
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    
    # Ensure numeric types
    for col in ['Open', 'High', 'Low', 'Close', 'Volume']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    # Add technical indicators
    df = TechnicalIndicators.add_all(df)
    
    # Sentiment réel via FinBERT + RSS
    try:
        from src.data.rss_fetcher import fetch_news
        from src.nlp.sentiment import SentimentAnalyzer
        articles = fetch_news(max_per_source=20)
        if articles:
            analyzer = SentimentAnalyzer()
            texts = [a["text"] for a in articles]
            scores = analyzer.analyze_texts(texts)
            sentiment_mean = sum(scores) / len(scores) if scores else 0.0
            logger.info(f"Sentiment moyen du jour : {sentiment_mean:.4f}")
        else:
            sentiment_mean = 0.0
    except Exception as e:
        logger.warning(f"Sentiment fallback to 0.0 : {e}")
        sentiment_mean = 0.0
    df['sentiment_mean'] = sentiment_mean
    
    # Define target: 0: Crush, 1: Correction, 2: Neutral, 3: Bullish
    # Simple logic for target based on next day return
    df['next_return'] = df['Close'].pct_change().shift(-1)
    
    def classify_return(r):
        if r < -0.03: return 0 # Crush
        if r < -0.01: return 1 # Correction
        if r < 0.01: return 2  # Neutral
        return 3               # Bullish

    df['target'] = df['next_return'].apply(classify_return)
    
    # Drop rows with NaNs
    df = df.dropna()
    
    # Save to processed
    os.makedirs(Config.PROCESSED_DATA_PATH, exist_ok=True)
    save_path = os.path.join(Config.PROCESSED_DATA_PATH, f"{ticker}_processed.csv")
    df.to_csv(save_path)
    logger.info(f"Ingestion complete. Data saved to {save_path}")
    return save_path

if __name__ == "__main__":
    run_ingestion()
