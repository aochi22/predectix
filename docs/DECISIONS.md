# DECISIONS.md — SentixPredict
## Journal des décisions techniques et architecturales

> Ce fichier est la mémoire du projet.
> Toute décision non triviale doit être documentée ici avec sa date et sa justification.
> En cas de doute sur "pourquoi on a fait ça", la réponse est ici.

---

## Format

```
## AAAA-MM-DD — Titre court de la décision
**Décision :** ce qui a été décidé
**Raison :** pourquoi cette décision
**Alternative écartée :** ce qui a été considéré et rejeté
**Impact :** quels fichiers / modules sont affectés
```

---

## 2026-06-07 — Période de données : janvier 2018 → juin 2026

**Décision :** utiliser les données depuis janvier 2018, pas 2021.

**Raison :** couvrir tous les régimes de marché pertinents :
- 2018 : correction -20% Q4, guerre commerciale
- 2019 : bull market stable (baseline de normalité)
- 2020 : crash COVID -34% + rebond violent (stress test extrême)
- 2021 : bull market retail / meme stocks (sentiment NLP actif)
- 2022 : bear market Fed hawkish -33% QQQ
- 2023 : rebond IA / Nvidia +55%
- 2024-2026 : données récentes pour le test out-of-sample final

**Alternative écartée :** 2021-2026 — rate le crash COVID et le bear market 2022, les deux cas d'usage les plus utiles pour le signal Crush.

**Impact :** `scripts/bootstrap_*.py`, section Dataset du README.

---

## 2026-06-07 — Source news historiques : GDELT Project

**Décision :** utiliser GDELT BigQuery pour le bootstrap des news 2018-2025.

**Raison :** seule source gratuite avec 8+ ans d'historique financier. Interrogeable via BigQuery jusqu'à 1 TB/mois gratuitement.

**Alternative écartée :** NewsAPI — limite 1 mois gratuit. Benzinga — payant.

**Impact :** `src/data/gdelt_fetcher.py`, `scripts/bootstrap_gdelt.py`.

---

## 2026-06-07 — Frontend : React 18 + TypeScript (pas Streamlit)

**Décision :** React 18 + TypeScript + Vite + TailwindCSS comme frontend de production.

**Raison :** utilisateur final = investisseur non technique. Streamlit est perçu comme un outil de démo data scientist. React permet une UI professionnelle et crédible.

**Alternative écartée :** Streamlit — conservé uniquement dans `notebooks/` pour l'exploration interne.

**Impact :** `frontend/`, `docker-compose.yml`, `AGENT_CONTEXT_FRONTEND.md`.

---

## 2026-06-07 — Architecture backend séparée : backend/ (routers + schemas + services)

**Décision :** séparer le backend FastAPI dans `backend/` structuré plutôt qu'un fichier unique `src/api/app.py`.

**Raison :** scalabilité — un fichier unique devient ingérable au-delà de 5 endpoints. Routers séparés permettent à chaque agent de travailler sans conflit.

**Alternative écartée :** `src/api/app.py` monolithique.

**Impact :** `backend/app/routers/`, `backend/app/schemas/`, `backend/app/services/`.

---

## 2026-06-07 — Seuil de décision Crush : 0.35 (pas 0.50)

**Décision :** abaisser le seuil de décision pour la classe Crush à 0.35.

**Raison :** coût asymétrique — manquer un vrai Crush est économiquement plus coûteux qu'une fausse alerte. Un investisseur préfère sortir inutilement du marché plutôt que rester investi pendant une vraie correction de -4%.

**Alternative écartée :** seuil 0.50 standard — symétrique, non représentatif de la réalité financière.

**Impact :** `src/models/train.py` fonction `probas_to_signal()`.

---

## 2026-06-07 — NLP : ProsusAI/finbert

**Décision :** utiliser `ProsusAI/finbert` comme modèle FinBERT.

**Raison :** entraîné sur des corpus financiers formels (rapports annuels, Reuters/Bloomberg). Scores continus dans [-1, +1] adaptés à l'agrégation.

**Alternative écartée :** `yiyanghkust/finbert-tone` — optimisé pour 3 classes, moins adapté à la régression continue.

**Impact :** `src/nlp/sentiment.py`.

---

## 2026-06-07 — Walk-forward glissant sur 5 folds (pas cross-validation)

**Décision :** walk-forward expanding window, cross-validation classique interdite.

**Raison :** les séries temporelles ont une dépendance temporelle forte. La cross-validation classique crée du data leakage en mélangeant passé et futur.

**Folds officiels :**
```
Fold 1 : Train 2018-2021 → Test 2022
Fold 2 : Train 2018-2022 → Test 2023
Fold 3 : Train 2018-2023 → Test 2024
Fold 4 : Train 2018-2024 → Test 2025
Fold 5 : Train 2018-2025 → Test 2026 Q1-Q2  ← out-of-sample final
```

**Impact :** `src/models/train.py`.

---

## 2026-06-07 — FRED vintages : données telles que publiées à la date réelle

**Décision :** utiliser les vintages FRED via `fred.get_series_vintage_dates()`.

**Raison :** utiliser les révisions rétrospectives FRED crée du look-ahead bias — on utiliserait des données non disponibles à la date de prédiction.

**Alternative écartée :** données FRED courantes — introduisent un biais de plusieurs mois sur CPI et UNRATE.

**Impact :** `src/data/fred_data.py`.

---

## 2026-06-07 — Backtest sur Fold 5 uniquement (2025-2026)

**Décision :** backtest financier de démonstration sur le Fold 5 uniquement.

**Raison :** seule période entièrement out-of-sample. Argument le plus crédible devant un jury — personne ne peut accuser ces résultats d'être du data snooping.

**Alternative écartée :** backtest sur 2018-2026 — inclut des données d'entraînement, résultats biaisés.

**Impact :** `src/models/backtest.py`.

---

## 2026-06-07 — Outils de développement : Gemini CLI (gratuit) + Claude.ai

**Décision :** Gemini CLI pour l'implémentation code, Claude.ai pour l'architecture.

**Raison :** budget zéro pour démarrer. Gemini CLI offre 1 000 requêtes/jour gratuitement avec Gemini 2.5 Pro et 1M tokens de contexte.

**Upgrade prévu :** Claude Code Pro (20$/mois) si les limites deviennent bloquantes.

**Impact :** `GEMINI.md`, workflow du SPRINT.md.

---

## 2026-06-07 — Nginx comme reverse proxy

**Décision :** Nginx sur port 80 — `/api/*` → backend:8000, `/*` → frontend:3000.

**Raison :** un seul point d'entrée, pas de CORS en production, support React Router SPA.

**Alternative écartée :** exposer directement les deux ports — deux URLs à gérer, problèmes CORS.

**Impact :** `nginx/nginx.conf`, `docker-compose.yml`.

---

## 2026-06-07 — PostgreSQL 16 + TimescaleDB

**Décision :** PostgreSQL + TimescaleDB pour toutes les données.

**Raison :** TimescaleDB optimise les requêtes sur séries temporelles. JSONB natif pour les SHAP values. Compatible MLflow. Production-grade dès le développement local.

**Alternative écartée :** SQLite — pas scalable, pas de JSONB, pas de TimescaleDB.

**Impact :** `docker-compose.yml`, `scripts/init_db.sql`.

---

## Template pour les prochaines décisions

```markdown
## AAAA-MM-DD — [Titre]
**Décision :** 
**Raison :** 
**Alternative écartée :** 
**Impact :** 
```

---

*DECISIONS.md — SentixPredict MVP v2 — Juin 2026*
*Mettre à jour après chaque décision non triviale.*

---

## 2026-06-07 — Multi-ticker dès le MVP : QQQ, SPY, AAPL, NVDA, MSFT

**Décision :** traiter les 5 tickers simultanément dès le MVP.

**Raison :** démontrer la généralisation du modèle sur des actifs différents (ETF large marché, mega-cap tech) renforce la crédibilité du projet. L'architecture est identique par ticker — pas de surcoût majeur.

**Alternative écartée :** QQQ uniquement — périmètre trop étroit pour convaincre un investisseur.

**Impact :** `TICKERS = ['QQQ', 'SPY', 'AAPL', 'NVDA', 'MSFT']` dans tous les modules. Chaque table DB inclut `ticker` comme clé. Walk-forward indépendant par ticker.

---

## 2026-06-07 — ChromaDB inclus dès le MVP avec rôle précis

**Décision :** ChromaDB intégré comme 7ème service Docker avec un rôle fonctionnel clair.

**Raison :** FinBERT génère deux outputs — score numérique (PostgreSQL) et embedding vectoriel (ChromaDB). La recherche sémantique dans l'UI ("actualités similaires") est une fonctionnalité visible et différenciante pour l'investisseur non technique.

**Alternative écartée :** ChromaDB Phase 2 — le rôle est maintenant précis et justifié, pas optionnel.

**Impact :** `src/nlp/embeddings.py`, `backend/app/routers/news.py`, `frontend/src/pages/News.tsx`, `docker-compose.yml` 7ème service, `scripts/init_chroma.py`.

---

## 2026-06-07 — 120 features (pas ~20) — détail complet par pilier

**Décision :** implémenter les 4 piliers complets avec ~120 variables.

**Raison :** le document PRODUCT_VISION.md détaille précisément les variables par pilier. Cette richesse de features est l'un des arguments centraux de la démonstration de valeur.

**Piliers :** Marché (35) · Fondamentaux (30) · Institutionnel (30) · Sentiment NLP (25).

**Impact :** `src/features/technical.py`, `src/features/fundamental.py`, `src/features/institutional.py`, `src/features/sentiment.py`, schéma `features_daily` dans ARCHITECTURE.md.

---

## 2026-06-07 — DVC ajouté pour reproductibilité datasets + modèles

**Décision :** DVC (Data Version Control) en complément de MLflow.

**Raison :** MLflow versionne les modèles et métriques. DVC versionne les datasets et le pipeline de données. Les deux ensemble garantissent la reproductibilité complète — quelqu'un peut recréer exactement les mêmes résultats depuis zéro.

**Alternative écartée :** MLflow seul — ne gère pas le versioning des fichiers de données volumineux.

**Impact :** `dvc.yaml`, `.dvc/`, `Makefile` commande `dvc-repro`.

---

## 2026-06-07 — Reddit WSB ajouté comme source Pilier 4

**Décision :** Reddit WallStreetBets via PRAW comme source de sentiment retail.

**Raison :** le sentiment retail (hype, FOMO) est une variable distincte du sentiment presse institutionnel. WSB capture des signaux de retournement que les news Reuters ne voient pas.

**Variables produites :** `reddit_sentiment_posts`, `reddit_sentiment_comments`, `reddit_positivity_ratio`, `reddit_mention_volume`.

**Impact :** `src/data/reddit_client.py`, `src/features/sentiment.py`, `.env.example` (REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET).

---

## 2026-06-14 — Conservation du texte brut dans news_corpus

**Décision :** le texte brut (title + summary + full_text) est conservé
dans `news_corpus` PostgreSQL. Il n'est jamais purgé après inférence FinBERT.

**Raison :**
1. **Explicabilité** : `/api/explain` doit retourner les articles sources complets
   (titre + résumé + URL) à l'investisseur. Sans texte conservé, on ne peut
   afficher que des UUIDs.
2. **Reproductibilité DVC** : si la version de FinBERT change (ex: 4.38 → 4.42),
   il faut pouvoir recalculer les embeddings sur le corpus original.
   Sans texte brut, les scores et embeddings deviennent non reproductibles.
3. **Auditabilité** : savoir exactement quels articles ont alimenté quel modèle
   à quelle date est une exigence de traçabilité.

**Champ `embedding_model` ajouté** dans `news_corpus` pour traçer la version
exacte de FinBERT utilisée lors de l'inférence.

**Volume estimé :**
- GDELT 2018-2025 : ~500k articles × 3 KB (title + summary) ≈ 1.5 GB
- RSS production : ~50 articles/jour × 3 KB ≈ négligeable
- Reddit : posts courts ≈ ~500 MB sur 8 ans
- Total : ~2 GB en DB + ~10 GB si full_text inclus

**Alternative écartée :** purge du texte brut après inférence — optimisation
stockage mais perte de l'explicabilité et de la reproductibilité DVC.

**Impact :** `news_corpus` table, `src/nlp/sentiment.py`, `AGENT_CONTEXT_NLP.md`,
`AGENT_CONTEXT_ETL.md`, `src/data/rss_fetcher.py`.

---

## 2026-06-14 — DVC sur le corpus textuel et les embeddings

**Décision :** DVC versionne les données brutes textuelles (data/raw/news/),
les embeddings générés (data/processed/embeddings/) et les features fusionnées
(data/processed/features/).

**Raison :**
- Garantir qu'une expérience MLflow peut être reproduite exactement,
  y compris les données textuelles qui l'ont alimentée.
- Permettre la comparaison équitable de deux expériences utilisant
  différentes versions de FinBERT sur le même corpus.
- Le `dvc.yaml` définit un pipeline en 5 étapes :
  bootstrap → run_finbert → build_features → train.

**DVC remote storage recommandé :** Google Drive (gratuit 15 GB) ou
AWS S3 (gratuit tier 5 GB) pour les équipes.

**Impact :** `dvc.yaml`, `AGENT_CONTEXT_DEVOPS.md`, `Makefile` (make dvc-repro).
