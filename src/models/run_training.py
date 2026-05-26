import pandas as pd
from src.models.train import ModelTrainer
from src.config.config import Config
from src.utils.logger import setup_logger
import os

logger = setup_logger(__name__)

def run_training(ticker: str = Config.DEFAULT_TICKER):
    logger.info(f"Starting training for {ticker}")
    
    data_path = os.path.join(Config.PROCESSED_DATA_PATH, f"{ticker}_processed.csv")
    if not os.path.exists(data_path):
        logger.error(f"Processed data not found at {data_path}")
        return
    
    df = pd.read_csv(data_path, index_col=0)
    
    trainer = ModelTrainer()
    # Features to use (drop target and non-feature columns)
    X_train, X_test, y_train, y_test = trainer.prepare_data(df, target_col='target')
    
    # Remove helper columns if any
    X_train = X_train.drop(columns=['next_return'], errors='ignore')
    X_test = X_test.drop(columns=['next_return'], errors='ignore')
    
    trainer.train(X_train, y_train, X_test, y_test)
    trainer.evaluate(X_test, y_test)
    trainer.save_model()

    logger.info("Training complete.")

def run_training_multi(tickers: list):
    logger.info(f"Starting multi-ticker training for: {tickers}")

    dfs = []
    for ticker in tickers:
        data_path = os.path.join(Config.PROCESSED_DATA_PATH, f"{ticker}_processed.csv")
        if os.path.exists(data_path):
            df = pd.read_csv(data_path, index_col=0)
            dfs.append(df)
            logger.info(f"Loaded data for {ticker}: {len(df)} rows")
        else:
            logger.warning(f"No data found for {ticker}, skipping.")

    if not dfs:
        logger.error("No data available for training.")
        return

    combined = pd.concat(dfs, ignore_index=True)
    logger.info(f"Combined dataset: {len(combined)} rows from {len(dfs)} tickers")

    trainer = ModelTrainer()
    X_train, X_test, y_train, y_test = trainer.prepare_data(combined, target_col='target')
    X_train = X_train.drop(columns=['next_return'], errors='ignore')
    X_test = X_test.drop(columns=['next_return'], errors='ignore')

    trainer.train(X_train, y_train, X_test, y_test)
    trainer.evaluate(X_test, y_test)
    trainer.save_model()

    logger.info("Multi-ticker training complete.")

if __name__ == "__main__":
    run_training()
