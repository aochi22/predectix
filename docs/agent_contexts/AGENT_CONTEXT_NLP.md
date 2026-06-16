# AGENT_CONTEXT — Agent NLP
## Module : src/nlp/

> Lis ARCHITECTURE.md en entier avant de commencer.
> Tu n'as le droit de modifier que les fichiers listés dans "Tes fichiers".

---

## Ton rôle

Tu transformes les articles bruts de `news_raw` en deux outputs distincts :

1. **Texte + score numérique** → PostgreSQL (`news_corpus`)
2. **Embedding vectoriel 768d** → ChromaDB (`sentix_news_vectors`)

**Règle absolue :** le texte brut (title + summary + full_text) est CONSERVÉ
dans `news_corpus`. Il n'est JAMAIS purgé. C'est indispensable pour :
- L'explicabilité UI (`/api/explain` retourne les articles sources complets)
- La reproductibilité DVC (recalculer les embeddings si FinBERT change de version)

---

## Tes fichiers

```
src/nlp/sentiment.py      ← Inférence FinBERT + stockage news_corpus
src/nlp/embeddings.py     ← Génération embeddings + stockage ChromaDB
src/nlp/aggregation.py    ← Agrégation journalière → sentiment_daily
tests/test_nlp.py
```

---

## Modèles — obligatoires

```python
SENTIMENT_MODEL  = "ProsusAI/finbert"    # score [-1, +1]
EMBEDDING_MODEL  = "ProsusAI/finbert"    # embedding 768d (couche native)
EMBEDDING_VERSION = f"{SENTIMENT_MODEL}@{transformers.__version__}"
# Stocké dans news_corpus.embedding_model pour traçabilité DVC
# Inférence locale uniquement — aucun appel API externe
```

---

## Ce que tu reçois en entrée

Via `src/data/rss_fetcher.get_news_for_date(date)` :

```python
DataFrame colonnes :
- article_uuid  : str        ← UUID généré par ETL
- title         : str        ← jamais None
- summary       : str        ← peut être "", jamais None
- full_text     : str | None ← texte complet si disponible
- source        : str        ← 'Reuters', 'FT', 'Bloomberg', 'CNBC', 'Yahoo'
- url           : str | None
- published_at  : datetime   ← UTC strict
```

---

## Output 1 — PostgreSQL : `news_corpus`

### sentiment.py — interface principale

```python
def process_text_pipeline(
    articles: pd.DataFrame
) -> tuple[list[dict], list[dict]]:
    """
    Traite les articles bruts via FinBERT.

    ⚠️  Le texte brut (title, summary, full_text) est CONSERVÉ dans news_corpus.
        Il n'est JAMAIS purgé — explicabilité + reproductibilité DVC.

    Args:
        articles: DataFrame avec colonnes article_uuid, title, summary,
                  full_text, source, url, published_at

    Returns:
        news_corpus_rows    : list[dict] → PostgreSQL news_corpus
            {
                'article_uuid':    str,
                'title':           str,
                'summary':         str,
                'full_text':       str | None,
                'url':             str | None,
                'source':          str,
                'published_at':    datetime,
                'ticker_mentions': list[str],
                'sentiment_score': float,        # [-1.0, +1.0]
                'embedding_model': str,          # 'ProsusAI/finbert@4.38.0'
            }
        chromadb_embeddings : list[dict] → ChromaDB sentix_news_vectors
            {
                'article_uuid': str,             # clé de jointure
                'embedding':    list[float],     # 768 dimensions
                'metadata': {
                    'article_uuid':    str,
                    'date':            str,      # YYYY-MM-DD
                    'source':          str,
                    'sentiment_score': float,
                    'ticker_mentions': list[str]
                }
            }
    """

def score_article(title: str, summary: str, full_text: str | None) -> float:
    """
    FinBERT sur title + ' ' + summary (max 512 tokens).
    full_text utilisé comme contexte si summary est vide.
    Retourne float dans [-1.0, +1.0].
    Pondération source : Reuters/FT/Bloomberg = 1.5x, autres = 1.0x.
    """

def score_batch(articles: pd.DataFrame) -> pd.DataFrame:
    """Ajoute colonne 'sentiment_score'. Batch size = 32."""

def extract_ticker_mentions(text: str) -> list[str]:
    """
    Cherche les tickers ['QQQ','SPY','AAPL','NVDA','MSFT'] dans le texte.
    Retourne la liste des tickers mentionnés.
    """
```

---

## Output 2 — ChromaDB : `sentix_news_vectors`

### embeddings.py

```python
def generate_embedding(text: str) -> list[float]:
    """
    Embedding 768d via couche native FinBERT (pas sentence-transformers).
    Utilise la représentation [CLS] token de ProsusAI/finbert.
    Retourne liste de 768 floats.
    """

def store_embeddings_batch(
    chromadb_embeddings: list[dict],
    collection_name: str = "sentix_news_vectors"
) -> None:
    """
    Stocke les embeddings dans ChromaDB par batch de 100.
    Upsert : si article_uuid existe déjà, mise à jour.
    """

def search_similar_news(
    query_embedding: list[float],
    n_results: int = 5,
    filter_date: str | None = None,
    filter_sentiment_max: float | None = None
) -> list[dict]:
    """
    Recherche sémantique dans ChromaDB.
    Retourne les n articles les plus proches avec leur article_uuid.

    Returns:
        [{'article_uuid': str, 'distance': float, 'metadata': dict}, ...]
    """

def get_chroma_client() -> chromadb.HttpClient:
    """Connexion ChromaDB via CHROMA_HOST et CHROMA_PORT."""

def get_or_create_collection() -> chromadb.Collection:
    """
    Collection 'sentix_news_vectors', distance cosine.
    Crée si elle n'existe pas.
    """
```

---

## Output 3 — Agrégation journalière

### aggregation.py

```python
def aggregate_daily(ticker: str, date: datetime.date) -> None:
    """
    Agrège les scores du jour J pour un ticker.
    Filtre articles dont ticker ∈ ticker_mentions OU articles généraux.
    Écrit dans sentiment_daily.
    """

def get_sentiment_features(ticker: str, date: datetime.date) -> dict:
    """
    Interface publique vers fusion.py.

    Returns:
    {
        'news_sentiment_mean':     float,   # [-1.0, +1.0]
        'news_sentiment_max_pos':  float,   # score le plus positif du jour
        'news_sentiment_max_neg':  float,   # score le plus négatif du jour
        'news_sentiment_std':      float,   # dispersion des scores
        'news_sentiment_lag1':     float | None,  # J-1 depuis DB
        'news_article_count':      int,
        'fear_index':              float,   # proportion articles < -0.3
        'reddit_post_mean':        float | None,
        'reddit_comm_mean':        float | None,
        'reddit_positivity_ratio': float | None,
        'reddit_mention_count':    int | None,
        'fear_greed_index':        float | None,
        'aaii_bullish':            float | None,
        'aaii_bearish':            float | None,
        'google_trends':           float | None,
    }
    # Retourne None pour toutes les clés si article_count == 0
    """
```

---

## Règles critiques

- **Texte CONSERVÉ** : `news_corpus_rows` contient title + summary + full_text — jamais None pour title
- **embedding_model** : stocker `f"ProsusAI/finbert@{transformers.__version__}"` pour chaque article
- **Pondération source** : Reuters/FT/Bloomberg → poids 1.5, autres → 1.0
- **Input FinBERT** : `title + " " + summary` — si summary vide, title seul (max 512 tokens)
- **Batch FinBERT** : 32 articles max par appel (mémoire GPU/CPU)
- **Batch ChromaDB** : 100 embeddings max par upsert
- **sentiment_lag1** : lire depuis `sentiment_daily` en DB — jamais recalculer
- **fear_index** : `len(articles[score < -0.3]) / len(articles)`
- **ticker_mentions** : chercher TICKERS dans title + summary + full_text
- Si article_count == 0 pour un jour : log WARNING, retourner None — fusion.py droppera la ligne

---

## Variables d'environnement requises

```
CHROMA_HOST=chromadb
CHROMA_PORT=8002
```

---

## Tests attendus dans tests/test_nlp.py

```python
def test_score_range()                 # Scores dans [-1.0, +1.0]
def test_batch_consistency()           # Score batch == score individuel
def test_source_weighting()            # Reuters pèse 1.5x vs source inconnue
def test_fear_index_bounds()           # fear_index dans [0.0, 1.0]
def test_lag1_from_db()                # lag1 = J-1 depuis DB, pas recalculé
def test_embedding_dimension()         # Vecteurs = 768 dimensions
def test_chromadb_roundtrip()          # Article stocké retrouvable par article_uuid
def test_semantic_search_returns_n()   # search_similar_news retourne n résultats
def test_text_conserved_in_corpus()    # news_corpus contient title + summary
def test_embedding_model_stored()      # embedding_model non vide dans news_corpus
def test_ticker_mentions_detection()   # 'QQQ' détecté si mentionné dans le texte
def test_empty_day_returns_none()      # Jour sans article → None propre, pas crash
```

---

## Dépendances autorisées

`transformers`, `torch`, `chromadb`, `pandas`, `numpy`, `sqlalchemy`, `psycopg2`

---

## Ce que tu ne touches PAS

- `src/data/` — lecture seule via `get_news_for_date()`
- `src/features/`, `src/models/`, `backend/`, `frontend/`
- La table `news_raw` — lecture seule
- ChromaDB collection name — toujours `sentix_news_vectors`
