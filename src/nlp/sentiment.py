from transformers import BertTokenizer, BertForSequenceClassification, pipeline
import pandas as pd
from src.utils.logger import setup_logger
from src.config.config import Config

logger = setup_logger(__name__)

class SentimentAnalyzer:
    def __init__(self, model_name: str = Config.FINBERT_MODEL):
        logger.info(f"Initializing SentimentAnalyzer with model {model_name}")
        try:
            self.tokenizer = BertTokenizer.from_pretrained(model_name)
            self.model = BertForSequenceClassification.from_pretrained(model_name)
            self.nlp = pipeline("sentiment-analysis", model=self.model, tokenizer=self.tokenizer)
        except Exception as e:
            logger.error(f"Failed to load NLP model: {e}")
            self.nlp = None

    def analyze_texts(self, texts: list):
        if not self.nlp:
            logger.warning("NLP pipeline not initialized")
            return []
        
        results = self.nlp(texts)
        # Convert to sentiment scores (-1 to 1)
        # Assuming FinBERT-tone labels are Neutral, Positive, Negative
        scores = []
        for res in results:
            label = res['label']
            score = res['score']
            if label == 'Positive':
                scores.append(score)
            elif label == 'Negative':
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
