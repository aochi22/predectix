from fastapi.testclient import TestClient
from src.api.app import app

client = TestClient(app)

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to SentixPredict API", "status": "online"}

def test_predict_endpoint():
    payload = {
        "ticker": "QQQ",
        "features": {
            "Close": 410.0,
            "High": 415.0,
            "Low": 405.0,
            "Open": 408.0,
            "Volume": 50000000.0,
            "RSI": 50.0,
            "MACD": 0.5,
            "MACD_Signal": 0.3,
            "ATR": 1.2,
            "SMA_20": 400.0,
            "SMA_50": 390.0,
            "Volatility": 0.02,
            "sentiment_mean": 0.1
        }
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "label" in data
    assert "prediction" in data
    assert "probability" in data
    assert len(data["probability"]) == 4
