from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline
import pandas as pd
from src.utils.logger import setup_logger
from src.config.config import Config

logger = setup_logger(__name__)

class SentimentAnalyzer:
    def __init__(self, model_name: str = Config.FINBERT_MODEL):
        logger.info(f"Initializing SentimentAnalyzer with model {model_name}")
        try:
            tokenizer = AutoTokenizer.from_pretrained(model_name)
            model = AutoModelForSequenceClassification.from_pretrained(model_name)
            self.nlp = pipeline("text-classification", model=model, tokenizer=tokenizer)
        except Exception as e:
            logger.error(f"Failed to load NLP model: {e}")
            self.nlp = None

    def analyze_texts(self, texts: list):
        if not self.nlp:
            logger.warning("NLP pipeline not initialized")
            return []

        results = self.nlp(texts)
        scores = []
        for res in results:
            label = res['label'].lower()
            score = res['score']
            if label == 'positive':
                scores.append(score)
            elif label == 'negative':
                scores.append(-score)
            else:
                scores.append(0)
        return scores

    def aggregate_sentiment(self, df: pd.DataFrame, text_col: str, date_col: str):
        logger.info("Aggregating sentiment scores")
        df['sentiment'] = self.analyze_texts(df[text_col].tolist())
        daily_sentiment = df.groupby(date_col)['sentiment'].agg(['mean', 'std']).reset_index()
        daily_sentiment.columns = [date_col, 'sentiment_mean', 'sentiment_std']
        return daily_sentiment
