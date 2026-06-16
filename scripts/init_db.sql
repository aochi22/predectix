-- ============================================================================
-- SentixPredict — init_db.sql
-- Script d'initialisation PostgreSQL — exécuté au premier démarrage
-- Monté via docker-entrypoint-initdb.d/init.sql
-- ============================================================================

-- Extensions
CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;
CREATE EXTENSION IF NOT EXISTS "pgcrypto";   -- gen_random_uuid()

-- ============================================================================
-- TABLE : market_data
-- Source : yfinance — 5 tickers — OHLCV journalier
-- ============================================================================
CREATE TABLE IF NOT EXISTS market_data (
    id         SERIAL      PRIMARY KEY,
    ticker     VARCHAR(10) NOT NULL,
    date       DATE        NOT NULL,
    open       FLOAT       NOT NULL,
    high       FLOAT       NOT NULL,
    low        FLOAT       NOT NULL,
    close      FLOAT       NOT NULL,
    volume     BIGINT      NOT NULL,
    created_at TIMESTAMP   DEFAULT NOW(),
    UNIQUE (ticker, date)
);
CREATE INDEX IF NOT EXISTS idx_market_data_ticker_date
    ON market_data(ticker, date DESC);

-- ============================================================================
-- TABLE : news_corpus
-- Texte brut CONSERVÉ pour explicabilité et reproductibilité DVC.
-- Ne jamais purger — nécessaire pour /api/explain et DVC pipeline.
-- article_uuid = clé de jointure avec ChromaDB (sentix_news_vectors)
-- ============================================================================
CREATE TABLE IF NOT EXISTS news_corpus (
    article_uuid    UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
    source          VARCHAR(100) NOT NULL,
    title           TEXT         NOT NULL,
    summary         TEXT,                      -- conservé toujours
    full_text       TEXT,                      -- conservé si disponible
    url             TEXT,
    published_at    TIMESTAMP    NOT NULL,     -- UTC strict
    ticker_mentions VARCHAR(10)[],             -- tickers mentionnés dans l'article
    sentiment_score FLOAT        NOT NULL DEFAULT 0.0,   -- FinBERT [-1, +1]
    embedding_model VARCHAR(100) NOT NULL DEFAULT '',    -- ex: ProsusAI/finbert@4.38.0
    created_at      TIMESTAMP    DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_news_corpus_published_at
    ON news_corpus(published_at DESC);
CREATE INDEX IF NOT EXISTS idx_news_corpus_sentiment
    ON news_corpus(sentiment_score);
CREATE INDEX IF NOT EXISTS idx_news_corpus_source
    ON news_corpus(source);

-- ============================================================================
-- TABLE : sentiment_daily
-- Agrégats journaliers NLP par ticker — Pilier 4
-- ============================================================================
CREATE TABLE IF NOT EXISTS sentiment_daily (
    id                      SERIAL      PRIMARY KEY,
    ticker                  VARCHAR(10) NOT NULL,
    date                    DATE        NOT NULL,
    -- Presse financière (FinBERT)
    news_sentiment_mean     FLOAT       NOT NULL,
    news_sentiment_max_pos  FLOAT       NOT NULL,
    news_sentiment_max_neg  FLOAT       NOT NULL,
    news_sentiment_std      FLOAT       NOT NULL,
    news_sentiment_lag1     FLOAT,
    news_article_count      INTEGER     NOT NULL,
    -- Reddit WSB (PRAW)
    reddit_post_mean        FLOAT,
    reddit_comm_mean        FLOAT,
    reddit_positivity_ratio FLOAT,
    reddit_mention_count    INTEGER,
    -- Indices d'attention
    fear_greed_index        FLOAT,
    aaii_bullish            FLOAT,
    aaii_bearish            FLOAT,
    google_trends           FLOAT,
    created_at              TIMESTAMP   DEFAULT NOW(),
    UNIQUE (ticker, date)
);
CREATE INDEX IF NOT EXISTS idx_sentiment_daily_ticker_date
    ON sentiment_daily(ticker, date DESC);

-- ============================================================================
-- TABLE : macro_fundamental_data
-- Données FRED (vintages stricts) + fondamentaux entreprise — Pilier 2
-- ============================================================================
CREATE TABLE IF NOT EXISTS macro_fundamental_data (
    id                SERIAL      PRIMARY KEY,
    ticker            VARCHAR(10) NOT NULL,   -- 'GLOBAL' pour indices macro
    date              DATE        NOT NULL,
    -- Macro FRED
    fedfunds          FLOAT,
    cpi_yoy           FLOAT,
    unrate            FLOAT,
    t2y               FLOAT,
    t10y              FLOAT,
    spread_10y_2y     FLOAT,
    hy_credit_spread  FLOAT,
    -- Fondamentaux entreprise
    pe_ratio          FLOAT,
    pe_ratio_vs_hist  FLOAT,
    eps_growth        FLOAT,
    earnings_surprise FLOAT,
    analyst_revision  FLOAT,
    debt_equity       FLOAT,
    published_at      TIMESTAMP   NOT NULL,   -- date publication réelle FRED
    UNIQUE (ticker, date)
);
CREATE INDEX IF NOT EXISTS idx_macro_ticker_date
    ON macro_fundamental_data(ticker, date DESC);

-- ============================================================================
-- TABLE : institutional_structure_data
-- Options flow, VIX, GEX, Dark Pool, Short Interest — Pilier 3
-- ============================================================================
CREATE TABLE IF NOT EXISTS institutional_structure_data (
    id                 SERIAL      PRIMARY KEY,
    ticker             VARCHAR(10) NOT NULL,
    date               DATE        NOT NULL,
    put_call_ratio     FLOAT,
    call_volume        FLOAT,
    put_volume         FLOAT,
    open_interest      FLOAT,
    implied_volatility FLOAT,
    vix                FLOAT,
    iv_skew            FLOAT,
    gex_proxy          FLOAT,
    dix                FLOAT,
    short_interest     FLOAT,
    sec_13f_score      FLOAT,
    created_at         TIMESTAMP   DEFAULT NOW(),
    UNIQUE (ticker, date)
);
CREATE INDEX IF NOT EXISTS idx_institutional_ticker_date
    ON institutional_structure_data(ticker, date DESC);

-- ============================================================================
-- TABLE : features_daily (~120 colonnes) — Hypertable TimescaleDB
-- Matrice fusionnée des 4 piliers + labels J+1→J+5
-- ============================================================================
CREATE TABLE IF NOT EXISTS features_daily (
    date    DATE        NOT NULL,
    ticker  VARCHAR(10) NOT NULL,

    -- ── PILIER 1 : Marché & Techniques (35 variables) ──────────────────────
    open              FLOAT, high             FLOAT, low              FLOAT,
    close             FLOAT, volume           BIGINT,
    ema_9             FLOAT, ema_21           FLOAT, ema_50           FLOAT,
    ema_200           FLOAT, price_vs_ema50   FLOAT,
    supertrend        FLOAT,
    rsi_14            FLOAT,
    macd              FLOAT, macd_signal      FLOAT, macd_hist        FLOAT,
    stoch_k           FLOAT, stoch_d          FLOAT,
    roc_10            FLOAT,
    atr_14            FLOAT,
    bb_pct_b          FLOAT, bb_width         FLOAT,
    volatility_5d     FLOAT, volatility_20d   FLOAT,
    obv               FLOAT, cmf              FLOAT, vwap_20          FLOAT,
    volume_ratio      FLOAT,
    momentum_5        FLOAT, momentum_10      FLOAT, momentum_20      FLOAT,

    -- ── PILIER 2 : Fondamentaux & Macro FRED (30 variables) ────────────────
    fedfunds          FLOAT, cpi_yoy          FLOAT, unrate           FLOAT,
    t2y               FLOAT, t10y             FLOAT,
    spread_10y_2y     FLOAT, hy_credit_spread FLOAT,
    pe_ratio          FLOAT, pe_ratio_vs_hist FLOAT,
    eps_growth        FLOAT, earnings_surprise FLOAT,
    analyst_revision  FLOAT, debt_equity      FLOAT,
    -- Calendrier macro
    days_to_fomc      INTEGER, pre_fomc_48h   BOOLEAN,
    days_to_cpi       INTEGER, pre_cpi_48h    BOOLEAN,
    days_to_nfp       INTEGER,
    earnings_window   BOOLEAN,
    opex_week         BOOLEAN,
    -- Régime de marché
    market_regime     VARCHAR(20),   -- 'bull'|'bear'|'high_vol'|'recovery'
    vix_percentile    FLOAT,

    -- ── PILIER 3 : Institutionnel & Structure (30 variables) ────────────────
    put_call_ratio    FLOAT, call_volume       FLOAT, put_volume      FLOAT,
    open_interest     FLOAT, implied_volatility FLOAT, vix            FLOAT,
    iv_skew           FLOAT, gex_proxy         FLOAT, dix             FLOAT,
    short_interest    FLOAT, sec_13f_score     FLOAT,
    -- Inter-marchés
    soxx_ret5d        FLOAT,   -- Semi-conducteurs
    hyg_ret5d         FLOAT,   -- High Yield ETF
    dxy_ret5d         FLOAT,   -- Dollar Index
    nikkei_ret1d      FLOAT,   -- Nikkei overnight
    gold_ret5d        FLOAT,   -- Or
    sp500_corr20d     FLOAT,   -- Corrélation 20j vs S&P500

    -- ── PILIER 4 : Sentiment NLP & Attention (25 variables) ────────────────
    news_sentiment_mean     FLOAT, news_sentiment_max_pos FLOAT,
    news_sentiment_max_neg  FLOAT, news_sentiment_std     FLOAT,
    news_sentiment_lag1     FLOAT, news_article_count     INTEGER,
    fear_index              FLOAT,
    reddit_post_mean        FLOAT, reddit_comm_mean       FLOAT,
    reddit_positivity_ratio FLOAT, reddit_mention_count   INTEGER,
    fear_greed_index        FLOAT,
    aaii_bullish            FLOAT, aaii_bearish           FLOAT,
    google_trends           FLOAT,

    -- ── LABELS CIBLES — 5 horizons indépendants ────────────────────────────
    returns_j1  FLOAT, label_j1 VARCHAR(20),
    returns_j2  FLOAT, label_j2 VARCHAR(20),
    returns_j3  FLOAT, label_j3 VARCHAR(20),
    returns_j4  FLOAT, label_j4 VARCHAR(20),
    returns_j5  FLOAT, label_j5 VARCHAR(20),

    PRIMARY KEY (date, ticker)
);

-- Hypertable TimescaleDB (partitionnement temporel optimisé)
SELECT create_hypertable('features_daily', 'date', if_not_exists => TRUE);

-- Index essentiels
CREATE INDEX IF NOT EXISTS idx_features_ticker_date
    ON features_daily(ticker, date DESC);
CREATE INDEX IF NOT EXISTS idx_features_label_j3
    ON features_daily(label_j3) WHERE label_j3 IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_features_label_crush
    ON features_daily(label_j5) WHERE label_j5 = 'Crush';

-- ============================================================================
-- TABLE : predictions
-- Signaux générés par les 5 modèles indépendants
-- ============================================================================
CREATE TABLE IF NOT EXISTS predictions (
    id              SERIAL      PRIMARY KEY,
    ticker          VARCHAR(10) NOT NULL,
    date            DATE        NOT NULL,
    horizon         INTEGER     NOT NULL,    -- 1, 2, 3, 4, 5
    signal          VARCHAR(20) NOT NULL,    -- Bullish|Neutral|Correction|Crush
    prob_bullish    FLOAT       NOT NULL,
    prob_neutral    FLOAT       NOT NULL,
    prob_correction FLOAT       NOT NULL,
    prob_crush      FLOAT       NOT NULL,
    confidence      FLOAT       NOT NULL,   -- max(prob)
    model_version   VARCHAR(50) NOT NULL,   -- ex: xgb_QQQ_J3_fold5_v1
    shap_json       JSONB,                  -- top_features + pillar_contribution
    created_at      TIMESTAMP   DEFAULT NOW(),
    UNIQUE (ticker, date, horizon, model_version)
);
CREATE INDEX IF NOT EXISTS idx_predictions_ticker_date
    ON predictions(ticker, date DESC);
CREATE INDEX IF NOT EXISTS idx_predictions_signal
    ON predictions(signal) WHERE signal = 'Crush';

-- ============================================================================
-- DONNÉES INITIALES : ticker_config
-- ============================================================================
CREATE TABLE IF NOT EXISTS ticker_config (
    ticker            VARCHAR(10)  PRIMARY KEY,
    nom_complet       VARCHAR(100) NOT NULL,
    actif             BOOLEAN      NOT NULL DEFAULT TRUE,
    options_available BOOLEAN      NOT NULL DEFAULT TRUE,
    date_ajout        DATE         NOT NULL DEFAULT CURRENT_DATE
);

INSERT INTO ticker_config (ticker, nom_complet) VALUES
    ('QQQ',  'Invesco QQQ Trust — Nasdaq-100 ETF'),
    ('SPY',  'SPDR S&P 500 ETF Trust'),
    ('AAPL', 'Apple Inc.'),
    ('MSFT', 'Microsoft Corporation'),
    ('NVDA', 'NVIDIA Corporation')
ON CONFLICT (ticker) DO NOTHING;

-- ============================================================================
-- LOG INITIALISATION
-- ============================================================================
DO $$
BEGIN
    RAISE NOTICE '✅ SentixPredict — Base de données initialisée avec succès';
    RAISE NOTICE '   Tables créées : market_data, news_corpus, sentiment_daily,';
    RAISE NOTICE '   macro_fundamental_data, institutional_structure_data,';
    RAISE NOTICE '   features_daily (hypertable), predictions, ticker_config';
    RAISE NOTICE '   Tickers actifs : QQQ, SPY, AAPL, MSFT, NVDA';
END $$;
