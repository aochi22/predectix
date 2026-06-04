import xgboost as xgb
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, f1_score
from sklearn.utils.class_weight import compute_sample_weight
import mlflow
import mlflow.xgboost
from src.utils.logger import setup_logger
from src.config.config import Config
import os

logger = setup_logger(__name__)

MLFLOW_DB = os.path.join(os.path.dirname(__file__), "../../../mlflow.db")

class ModelTrainer:
    def __init__(self, model_type: str = "xgboost"):
        self.model_type = model_type
        self.model = None

    def prepare_data(self, df: pd.DataFrame, target_col: str):
        df = df.dropna()
        X = df.drop(columns=[target_col])
        y = df[target_col]
        return train_test_split(X, y, test_size=0.2, shuffle=False)

    def train(self, X_train, y_train, X_test=None, y_test=None):
        logger.info(f"Training {self.model_type} model")

        mlflow_uri = os.getenv("MLFLOW_TRACKING_URI", f"sqlite:///{os.path.abspath(MLFLOW_DB)}")
        mlflow.set_tracking_uri(mlflow_uri)
        mlflow.set_experiment("SentixPredict")

        params = {
            'n_estimators': 200,
            'learning_rate': 0.05,
            'max_depth': 8,
            'objective': 'multi:softprob',
            'num_class': 4,
            'eval_metric': 'mlogloss',
        }

        # Poids inversement proportionnels à la fréquence de chaque classe
        sample_weights = compute_sample_weight(class_weight='balanced', y=y_train)

        self.model = xgb.XGBClassifier(**params)
        self.model.fit(X_train, y_train, sample_weight=sample_weights)

        try:
            with mlflow.start_run():
                mlflow.log_params(params)
                mlflow.log_param("class_weight", "balanced")
                if X_test is not None and y_test is not None:
                    preds = self.model.predict(X_test)
                    report = classification_report(y_test, preds, output_dict=True)
                    mlflow.log_metric("f1_macro",   report['macro avg']['f1-score'])
                    mlflow.log_metric("f1_weighted", report['weighted avg']['f1-score'])
                    mlflow.log_metric("accuracy",   report['accuracy'])
                    for label, name in {0: "Crush", 1: "Correction", 2: "Neutral", 3: "Bullish"}.items():
                        if str(label) in report:
                            mlflow.log_metric(f"f1_{name}", report[str(label)]['f1-score'])
                    mlflow.xgboost.log_model(self.model, artifact_path="model")
                    logger.info(f"MLflow run saved → {mlflow_uri}")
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
