import feedparser
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

FEEDS = {
    "yahoo_finance": "https://finance.yahoo.com/news/rssindex",
    "cnbc":          "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=100003114",
    "marketwatch":   "http://feeds.marketwatch.com/marketwatch/topstories/",
}

HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"}

def clean_html(text):
    if not text:
        return ""
    return BeautifulSoup(text, "html.parser").get_text(separator=" ").strip()

def fetch_news(max_per_source=15):
    articles = []
    for source, url in FEEDS.items():
        try:
            response = requests.get(url, headers=HEADERS, timeout=10)
            feed = feedparser.parse(response.content)
            for entry in feed.entries[:max_per_source]:
                title   = clean_html(entry.get("title", ""))
                summary = clean_html(entry.get("summary", entry.get("description", "")))[:500]
                if not title:
                    continue
                articles.append({
                    "source":  source,
                    "title":   title,
                    "summary": summary,
                    "text":    f"{title} {summary}".strip(),
                })
            logger.info(f"[{source}] {len(feed.entries[:max_per_source])} articles")
        except Exception as e:
            logger.warning(f"[{source}] Erreur fetch: {e}")
    logger.info(f"Total news fetched: {len(articles)}")
    return articles
