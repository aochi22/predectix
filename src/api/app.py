from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd
import xgboost as xgb
from src.config.config import Config
from src.utils.logger import setup_logger
import os

logger = setup_logger(__name__)
app = FastAPI(title="SentixPredict API")

# Exact feature order the XGBoost model was trained on
FEATURE_ORDER = [
    'Close', 'High', 'Low', 'Open', 'Volume',
    'RSI', 'MACD', 'MACD_Signal', 'ATR',
    'SMA_20', 'SMA_50', 'Volatility', 'sentiment_mean'
]

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global model state
model = None

@app.on_event("startup")
def load_model():
    global model
    if os.path.exists(Config.MODEL_PATH):
        model = xgb.XGBClassifier()
        model.load_model(Config.MODEL_PATH)
        logger.info("Model loaded successfully")
    else:
        logger.warning("Model file not found. API will run in mock mode.")

class PredictionRequest(BaseModel):
    ticker: str = "QQQ"
    features: dict

class PredictionResponse(BaseModel):
    ticker: str
    prediction: int
    label: str
    probability: list

LABELS = {0: "Crush", 1: "Correction", 2: "Neutral", 3: "Bullish"}

@app.get("/")
def read_root():
    return {"message": "Welcome to SentixPredict API", "status": "online"}

@app.get("/health")
def health_check():
    return {"status": "ok", "model_loaded": model is not None}

@app.post("/predict", response_model=PredictionResponse)
def predict(request: PredictionRequest):
    if model is None:
        # Mock prediction for demonstration
        import random
        pred = random.randint(0, 3)
        return {
            "ticker": request.ticker,
            "prediction": pred,
            "label": LABELS[pred],
            "probability": [0.25, 0.25, 0.25, 0.25]
        }
    
    try:
        df = pd.DataFrame([request.features])
        df = df.reindex(columns=FEATURE_ORDER)
        missing = df.columns[df.iloc[0].isna()].tolist()
        if missing:
            raise HTTPException(status_code=422, detail=f"Missing features: {missing}")
        pred = model.predict(df)[0]
        prob = model.predict_proba(df)[0].tolist()
        return {
            "ticker": request.ticker,
            "prediction": int(pred),
            "label": LABELS[int(pred)],
            "probability": prob
        }
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
