"""
config.py — Configuration globale SentixPredict
Source de vérité pour toutes les constantes du projet.
Tous les modules importent depuis ici — jamais de hardcoding.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ── Reproductibilité ────────────────────────────────────────────────────────
RANDOM_SEED: int = 42

# ── Actifs ──────────────────────────────────────────────────────────────────
TICKERS: list[str] = ['QQQ', 'SPY', 'AAPL', 'NVDA', 'MSFT']

# ── Horizons prédictifs ─────────────────────────────────────────────────────
HORIZONS: list[int] = [1, 2, 3, 4, 5]   # 5 modèles indépendants

# ── Timestamp ───────────────────────────────────────────────────────────────
MARKET_CLOSE_UTC: int = 20   # 16h00 ET = 20h00 UTC
# Articles publiés après 20h UTC appartiennent au jour J+1

# ── Labels — seuils quantitatifs ─────────────────────────────────────────────
LABEL_BULLISH_THRESHOLD:    float = 0.015   # returns_jn > +1.5%
LABEL_NEUTRAL_LOW:          float = -0.015  # returns_jn >= -1.5%
LABEL_CORRECTION_THRESHOLD: float = -0.04   # returns_jn > -4%
# Crush : returns_jn <= -4%

# ── Modélisation ────────────────────────────────────────────────────────────
CRUSH_DECISION_THRESHOLD:     float = 0.35   # Seuil abaissé — coût asymétrique
CORRECTION_DECISION_THRESHOLD: float = 0.40
SOFT_VOTING_ALPHA_MIN: float = 0.55
SOFT_VOTING_ALPHA_MAX: float = 0.70

# ── Walk-forward — folds officiels ──────────────────────────────────────────
WALK_FORWARD_FOLDS: list[dict] = [
    {'fold': 1, 'train_end': '2021-12-31', 'test_start': '2022-01-01', 'test_end': '2022-12-31'},
    {'fold': 2, 'train_end': '2022-12-31', 'test_start': '2023-01-01', 'test_end': '2023-12-31'},
    {'fold': 3, 'train_end': '2023-12-31', 'test_start': '2024-01-01', 'test_end': '2024-12-31'},
    {'fold': 4, 'train_end': '2024-12-31', 'test_start': '2025-01-01', 'test_end': '2025-12-31'},
    {'fold': 5, 'train_end': '2025-12-31', 'test_start': '2026-01-01', 'test_end': '2026-06-30'},
]
PRODUCTION_FOLD: int = 5   # Fold final — out-of-sample

# ── XGBoost ─────────────────────────────────────────────────────────────────
XGB_PARAMS: dict = {
    'n_estimators':     500,
    'max_depth':        4,
    'learning_rate':    0.05,
    'subsample':        0.8,
    'colsample_bytree': 0.8,
    'objective':        'multi:softprob',
    'num_class':        4,
    'random_state':     RANDOM_SEED,
    'n_jobs':           -1,
}

# ── LSTM ─────────────────────────────────────────────────────────────────────
LSTM_SEQUENCE_LENGTH: int = 20    # Fenêtre 20 jours ouvrés
LSTM_UNITS_1:         int = 128
LSTM_UNITS_2:         int = 64
LSTM_DROPOUT:         float = 0.3
LSTM_DENSE_UNITS:     int = 32
LSTM_EPOCHS:          int = 50
LSTM_PATIENCE:        int = 10
LSTM_BATCH_SIZE:      int = 32
LSTM_LEARNING_RATE:   float = 0.001

# ── NLP ─────────────────────────────────────────────────────────────────────
FINBERT_MODEL:        str = "ProsusAI/finbert"
FINBERT_BATCH_SIZE:   int = 32
FEAR_INDEX_THRESHOLD: float = -0.3   # Articles avec score < -0.3 = "peur"
SOURCE_WEIGHTS: dict = {
    'Reuters':   1.5,
    'FT':        1.5,
    'Bloomberg': 1.5,
    'CNBC':      1.0,
    'Yahoo':     1.0,
}

# ── ChromaDB ────────────────────────────────────────────────────────────────
CHROMA_HOST:            str = os.getenv("CHROMA_HOST", "localhost")
CHROMA_PORT:            int = int(os.getenv("CHROMA_PORT", "8002"))
CHROMA_COLLECTION:      str = "sentix_news_vectors"
CHROMA_EMBEDDING_DIM:   int = 768    # FinBERT natif
CHROMA_BATCH_SIZE:      int = 100    # Max embeddings par upsert

# ── PostgreSQL ───────────────────────────────────────────────────────────────
DATABASE_URL: str = os.getenv(
    "DATABASE_URL",
    "postgresql://sentix:sentix_pwd@localhost:5432/sentixpredict"
)

# ── MLflow ───────────────────────────────────────────────────────────────────
MLFLOW_TRACKING_URI:    str = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
MLFLOW_EXPERIMENT_NAME: str = "sentixpredict"

# ── FRED — Indicateurs ───────────────────────────────────────────────────────
FRED_INDICATORS: list[str] = [
    'FEDFUNDS',      # Taux directeur Fed
    'CPIAUCSL',      # Inflation CPI
    'UNRATE',        # Taux de chômage
    'T10Y2Y',        # Spread 10Y-2Y
    'T2YY',          # Rendement 2 ans
    'BAMLH0A0HYM2',  # HY Credit Spread
]
FRED_API_KEY: str = os.getenv("FRED_API_KEY", "")

# ── Données historiques ──────────────────────────────────────────────────────
DATA_START_DATE: str = "2018-01-01"
DATA_END_DATE:   str = "2026-06-30"

# ── APIs externes ────────────────────────────────────────────────────────────
NEWS_API_KEY:           str = os.getenv("NEWS_API_KEY", "")
ALPHA_VANTAGE_KEY:      str = os.getenv("ALPHA_VANTAGE_KEY", "")
TRADIER_TOKEN:          str = os.getenv("TRADIER_TOKEN", "")
REDDIT_CLIENT_ID:       str = os.getenv("REDDIT_CLIENT_ID", "")
REDDIT_CLIENT_SECRET:   str = os.getenv("REDDIT_CLIENT_SECRET", "")
REDDIT_USER_AGENT:      str = os.getenv("REDDIT_USER_AGENT", "SentixPredict/1.0")
REDDIT_SUBREDDITS:      list[str] = ["wallstreetbets", "stocks", "investing"]

# ── Backtest ─────────────────────────────────────────────────────────────────
BACKTEST_INITIAL_CAPITAL:  float = 100_000.0
BACKTEST_TRANSACTION_COST: float = 0.001    # 0.10%
BACKTEST_SLIPPAGE:         float = 0.0005   # 0.05%
BACKTEST_RISK_FREE_RATE:   float = 0.04     # 4% annualisé
BACKTEST_TEST_START:       str = "2025-01-01"
