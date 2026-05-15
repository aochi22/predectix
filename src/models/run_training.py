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
    
    trainer.train(X_train, y_train)
    trainer.evaluate(X_test, y_test)
    trainer.save_model()
    
    logger.info("Training complete.")

if __name__ == "__main__":
    run_training()
