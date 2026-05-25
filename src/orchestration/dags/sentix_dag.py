from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
# Add project root to path
import os
import sys
DAG_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(DAG_DIR, "..", "..", "..")) # Points to /opt/airflow in container
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

TICKERS = ["QQQ", "AAPL", "SPY", "MSFT", "NVDA"]

def ingest_wrapper():
    from src.data.ingestion import run_ingestion
    for ticker in TICKERS:
        run_ingestion(ticker)

def train_wrapper():
    from src.models.run_training import run_training_multi
    run_training_multi(TICKERS)

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'sentix_pipeline',
    default_args=default_args,
    description='SentixPredict Ingestion and Training Pipeline',
    schedule_interval=timedelta(days=1),
    catchup=False,
) as dag:

    ingestion_task = PythonOperator(
        task_id='ingest_data',
        python_callable=ingest_wrapper,
    )

    training_task = PythonOperator(
        task_id='train_model',
        python_callable=train_wrapper,
    )

    ingestion_task >> training_task
