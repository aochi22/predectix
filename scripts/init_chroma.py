"""
init_chroma.py — Initialisation de la collection ChromaDB
Exécuté via : make init-chroma → docker compose exec backend python scripts/init_chroma.py
"""
import os
import sys
import chromadb
from chromadb.config import Settings

CHROMA_HOST       = os.getenv("CHROMA_HOST", "localhost")
CHROMA_PORT       = int(os.getenv("CHROMA_PORT", "8002"))
COLLECTION_NAME   = "sentix_news_vectors"


def init_collection() -> chromadb.Collection:
    """Crée ou récupère la collection ChromaDB avec distance cosine."""
    try:
        client = chromadb.HttpClient(
            host=CHROMA_HOST,
            port=CHROMA_PORT,
            settings=Settings(anonymized_telemetry=False)
        )
        # Test de connectivité
        client.heartbeat()
        print(f"✅ ChromaDB connecté sur {CHROMA_HOST}:{CHROMA_PORT}")
    except Exception as e:
        print(f"❌ Impossible de se connecter à ChromaDB : {e}")
        sys.exit(1)

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )

    count = collection.count()
    print(f"✅ Collection '{COLLECTION_NAME}' prête")
    print(f"   Documents existants : {count}")
    print(f"   Distance metric : cosine")
    print(f"   Embedding dimension : 768 (ProsusAI/finbert natif)")

    return collection


def verify_collection(collection: chromadb.Collection) -> None:
    """Vérifie que la collection est opérationnelle."""
    try:
        # Test d'insertion + requête + suppression
        test_id = "test_init_sentixpredict"
        test_embedding = [0.0] * 768

        collection.upsert(
            ids=[test_id],
            embeddings=[test_embedding],
            metadatas=[{
                "article_uuid":    test_id,
                "date":            "2026-01-01",
                "source":          "test",
                "sentiment_score": 0.0,
                "ticker_mentions": "[]"
            }]
        )

        results = collection.query(
            query_embeddings=[test_embedding],
            n_results=1
        )
        assert len(results["ids"][0]) == 1, "Query test failed"

        collection.delete(ids=[test_id])
        print("✅ Test insertion/query/suppression : OK")

    except Exception as e:
        print(f"⚠️  Test collection échoué : {e}")


if __name__ == "__main__":
    print("=" * 60)
    print("  SentixPredict — Initialisation ChromaDB")
    print("=" * 60)
    collection = init_collection()
    verify_collection(collection)
    print("=" * 60)
    print("  ✅ ChromaDB prêt pour SentixPredict")
    print(f"  Collection : {COLLECTION_NAME}")
    print(f"  Endpoint   : http://{CHROMA_HOST}:{CHROMA_PORT}")
    print("=" * 60)
