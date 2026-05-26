import xgboost as xgb
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, f1_score
import mlflow
import mlflow.xgboost
from src.utils.logger import setup_logger
from src.config.config import Config
import os

logger = setup_logger(__name__)

class ModelTrainer:
    def __init__(self, model_type: str = "xgboost"):
        self.model_type = model_type
        self.model = None

    def prepare_data(self, df: pd.DataFrame, target_col: str):
        # Drop rows with NaN from indicators
        df = df.dropna()
        X = df.drop(columns=[target_col])
        y = df[target_col]
        return train_test_split(X, y, test_size=0.2, shuffle=False)

    def train(self, X_train, y_train, X_test=None, y_test=None):
        logger.info(f"Training {self.model_type} model")

        mlflow_uri = os.getenv("MLFLOW_TRACKING_URI")
        if mlflow_uri:
            mlflow.set_tracking_uri(mlflow_uri)
            mlflow.set_experiment("SentixPredict")

        params = {
            'n_estimators': 100,
            'learning_rate': 0.05,
            'max_depth': 6,
            'objective': 'multi:softprob',
            'num_class': 4
        }

        self.model = xgb.XGBClassifier(**params)
        self.model.fit(X_train, y_train)

        if mlflow_uri:
            try:
                with mlflow.start_run():
                    mlflow.log_params(params)
                    if X_test is not None and y_test is not None:
                        preds = self.model.predict(X_test)
                        report = classification_report(y_test, preds, output_dict=True)
                        mlflow.log_metric("f1_macro", report['macro avg']['f1-score'])
                        mlflow.log_metric("accuracy", report['accuracy'])
            except Exception as e:
                logger.warning(f"MLflow tracking failed: {e}")

        return self.model

    def evaluate(self, X_test, y_test):
        if not self.model:
            logger.error("Model not trained")
            return
        preds = self.model.predict(X_test)
        report = classification_report(y_test, preds, output_dict=True)
        logger.info(f"Evaluation Report:\n{classification_report(y_test, preds)}")
        return report

    def save_model(self, path: str = Config.MODEL_PATH):
        if self.model:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            self.model.save_model(path)
            logger.info(f"Model saved to {path}")
