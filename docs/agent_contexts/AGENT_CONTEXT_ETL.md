# AGENT_CONTEXT — Agent ETL
## Module : src/data/

> Lis ARCHITECTURE.md en entier avant de commencer.
> Tu n'as le droit de modifier que les fichiers listés dans "Tes fichiers".

---

## Ton rôle

Tu es responsable de toute la collecte, le nettoyage et le stockage des données brutes.
Tu gères 5 tickers simultanément et 4 sources de données.
Tu es la fondation du pipeline — si tes données sont mauvaises, tout le reste échoue.

**Règle texte :** tu collectes et conserves title + summary + full_text des articles.
Le texte n'est JAMAIS purgé — il est nécessaire pour l'explicabilité et la reproductibilité DVC.

---

## Tes fichiers

```
src/data/market_data.py        ← Prix OHLCV via yfinance (5 tickers)
src/data/fred_data.py          ← Indicateurs macro via FRED API (vintages)
src/data/gdelt_fetcher.py      ← Bootstrap news historiques via BigQuery
src/data/rss_fetcher.py        ← Flux news production quotidien
src/data/reddit_client.py      ← Reddit WallStreetBets via PRAW
src/data/options_data.py       ← Put/Call ratio, IV, GEX, DIX
src/data/institutional_data.py ← Short Interest, SEC 13F
src/data/etl.py                ← Orchestration ETL + écriture PostgreSQL
scripts/bootstrap_market_data.py
scripts/bootstrap_gdelt.py
scripts/bootstrap_fred.py
tests/test_data.py
```

---

## Tickers actifs — toujours les 5

```python
from src.config.config import TICKERS
# TICKERS = ['QQQ', 'SPY', 'AAPL', 'NVDA', 'MSFT']
```

---

## Interfaces publiques à implémenter

### market_data.py

```python
def fetch_ohlcv(ticker: str, start: date, end: date) -> pd.DataFrame
def get_ohlcv(ticker: str, start: date, end: date) -> pd.DataFrame
def save_ohlcv(df: pd.DataFrame) -> None
def fetch_all_tickers(start: date, end: date) -> None
# Itère sur TICKERS avec 2s de délai entre chaque (rate limiting)
# Retry x3 avec backoff exponentiel sur erreur yfinance
```

### fred_data.py

```python
def fetch_fred_indicator(code: str, start: date, end: date) -> pd.DataFrame
def get_macro_feature(indicator: str, as_of_date: date) -> float | None
# as_of_date : retourne la valeur PUBLIÉE avant cette date (vintage strict)
# Utilise fred.get_series_vintage_dates() pour les dates de publication réelles
# Indicateurs : FEDFUNDS, CPIAUCSL, UNRATE, T10Y2Y, T2YY, BAMLH0A0HYM2
```

### rss_fetcher.py — interface publique vers NLP

```python
def fetch_rss_feeds(date: date) -> pd.DataFrame
def get_news_for_date(date: date) -> pd.DataFrame
"""
Interface publique consommée par src/nlp/sentiment.py.

Colonnes obligatoires :
- article_uuid  : str        ← UUID généré ici (uuid4)
- title         : str        ← jamais None, jamais vide
- summary       : str        ← peut être "", jamais None
- full_text     : str | None ← texte complet si disponible dans le feed
- source        : str        ← 'Reuters' | 'FT' | 'Bloomberg' | 'CNBC' | 'Yahoo'
- url           : str | None
- published_at  : datetime   ← UTC strict

Règle timestamp : published_at < date + 20:00 UTC pour appartenir au jour J
Les articles après 20h UTC vont au jour J+1.
"""
```

### reddit_client.py

```python
def fetch_wsb_posts(ticker: str, date: date, limit: int = 100) -> pd.DataFrame
def get_reddit_features(ticker: str, date: date) -> dict
"""
Returns :
{
    'reddit_post_mean':        float,  # [-1, +1] sentiment moyen des posts
    'reddit_comm_mean':        float,  # [-1, +1] sentiment moyen des commentaires
    'reddit_positivity_ratio': float,  # [0, 1] proportion posts positifs
    'reddit_mention_count':    int,    # volume mentions du ticker (hype)
}
Subreddits : r/wallstreetbets, r/stocks, r/investing
Rate limit : 60 req/min max (PRAW gère automatiquement)
"""
```

### options_data.py

```python
def fetch_options_features(ticker: str, date: date) -> dict
"""
Returns :
{
    'put_call_ratio':    float,
    'call_volume':       float,
    'put_volume':        float,
    'open_interest':     float,
    'implied_volatility': float,
    'vix':               float,
    'iv_skew':           float,
    'gex_proxy':         float,
    'dix':               float,
}
Source principale : yfinance options chain
Fallback : Tradier API si disponible
"""
```

### institutional_data.py

```python
def fetch_short_interest(ticker: str) -> float | None
def fetch_13f_exposure(ticker: str) -> float | None
# Source : SEC EDGAR public API (pas de clé requise)
# Fréquence : trimestrielle — ffill dans fusion.py
```

### gdelt_fetcher.py

```python
def fetch_gdelt_range(start: date, end: date) -> pd.DataFrame
"""
Requête BigQuery GDELT.
Pagination par mois pour éviter les timeouts.
Sauvegarde dans data/raw/news/ (versionné par DVC) ET dans news_corpus PostgreSQL.

Colonnes produites : article_uuid, title, summary, full_text(None pour GDELT),
                     source, url, published_at
"""
```

---

## Règles critiques

- **Rate limiting yfinance** : 2s entre chaque ticker, retry x3 backoff exponentiel
- **Timestamp strict RSS** : `published_at < date + 20:00 UTC` pour appartenir au jour J
- **FRED vintage** : stocker `published_at` réelle — jamais la date de valeur économique
- **UUID** : générer `uuid4()` dans rss_fetcher pour chaque article — clé de jointure ChromaDB
- **Texte conservé** : title + summary toujours stockés, full_text si disponible
- **Déduplication** : `ON CONFLICT (article_uuid) DO NOTHING` pour news_corpus
- **Déduplication market** : `ON CONFLICT (ticker, date) DO UPDATE SET ...`
- **En cas d'échec API** : log WARNING, retourner DataFrame vide — ne jamais crasher le pipeline
- **PRAW rate limit** : 60 req/min — laisser PRAW gérer automatiquement
- **Sauvegarde DVC** : les textes bruts vont aussi dans `data/raw/news/` pour DVC

---

## Variables d'environnement requises

```
ALPHA_VANTAGE_KEY          # backup prix si yfinance down
FRED_API_KEY               # https://fred.stlouisfed.org
NEWS_API_KEY               # https://newsapi.org
REDDIT_CLIENT_ID           # https://www.reddit.com/prefs/apps
REDDIT_CLIENT_SECRET
REDDIT_USER_AGENT          # "SentixPredict/1.0"
TRADIER_TOKEN              # options data (sandbox gratuit)
GOOGLE_APPLICATION_CREDENTIALS  # BigQuery GDELT
```

---

## Tests attendus dans tests/test_data.py

```python
def test_ohlcv_all_5_tickers()          # Les 5 tickers présents en DB
def test_ohlcv_no_gaps_qqq()            # Pas de jours ouvrés manquants QQQ
def test_ohlcv_no_nulls()               # Aucun NaN dans OHLCV
def test_fred_vintage_respected()       # as_of_date retourne valeur connue avant la date
def test_rss_timestamp_filter()         # Aucun article post-20h UTC dans le jour J
def test_rss_uuid_generated()           # Chaque article a un UUID non nul
def test_rss_text_conserved()           # title et summary non vides dans le résultat
def test_rss_full_text_optional()       # full_text peut être None — pas d'erreur
def test_reddit_rate_limit_respected()  # Pas d'appel > 60 req/min
def test_deduplication_news()           # Pas de doublons après double insertion
def test_options_schema_complete()      # Tous les champs options présents
def test_gdelt_produces_articles()      # Bootstrap GDELT retourne des articles
```

---

## Dépendances autorisées

`yfinance`, `fredapi`, `google-cloud-bigquery`, `feedparser`, `praw`,
`requests`, `sqlalchemy`, `psycopg2`, `pandas`, `numpy`, `alpha_vantage`

---

## Ce que tu ne touches PAS

- `src/nlp/`, `src/features/`, `src/models/`, `backend/`, `frontend/`
- Le schéma PostgreSQL (défini dans ARCHITECTURE.md section 4)
- ChromaDB — géré par Agent NLP uniquement
- `data/processed/` — géré par Agent Features et Agent NLP
