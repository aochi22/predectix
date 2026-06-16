"""
logger.py — Logger structuré SentixPredict
Utiliser ce module partout — jamais print() en production.

Usage :
    from src.utils.logger import get_logger
    logger = get_logger(__name__)
    logger.info("Message", extra={"ticker": "QQQ", "date": "2026-06-14"})
"""
import logging
import json
import sys
from datetime import datetime, timezone


class JSONFormatter(logging.Formatter):
    """Formateur JSON structuré pour les logs de production."""

    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level":     record.levelname,
            "module":    record.name,
            "message":   record.getMessage(),
        }
        # Ajouter les champs extra si présents
        extra_fields = {
            k: v for k, v in record.__dict__.items()
            if k not in {
                "name", "msg", "args", "levelname", "levelno", "pathname",
                "filename", "module", "exc_info", "exc_text", "stack_info",
                "lineno", "funcName", "created", "msecs", "relativeCreated",
                "thread", "threadName", "processName", "process", "message",
                "taskName"
            }
        }
        if extra_fields:
            log_entry["context"] = extra_fields

        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_entry, ensure_ascii=False)


def get_logger(name: str) -> logging.Logger:
    """
    Retourne un logger configuré pour le module donné.

    Args:
        name: Nom du module (utiliser __name__)

    Returns:
        Logger configuré avec handler JSON sur stdout

    Example:
        logger = get_logger(__name__)
        logger.info("ETL démarré", extra={"ticker": "QQQ"})
        logger.warning("API rate limit", extra={"source": "yfinance"})
        logger.error("Connexion DB échouée", extra={"url": DATABASE_URL})
    """
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger   # Éviter les handlers dupliqués

    logger.setLevel(logging.INFO)

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JSONFormatter())
    logger.addHandler(handler)

    # Ne pas propager vers le root logger
    logger.propagate = False

    return logger


# Logger racine du projet
root_logger = get_logger("sentixpredict")
