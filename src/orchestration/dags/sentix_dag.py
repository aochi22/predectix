from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import os
import sys
DAG_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(DAG_DIR, "..", "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

def get_tickers_from_db():
    import psycopg2
    postgres_url = os.getenv("POSTGRES_URL", "postgresql://user:password@db:5432/sentix")
    # Extraire les paramètres de connexion depuis l'URL
    from urllib.parse import urlparse
    p = urlparse(postgres_url)
    conn = psycopg2.connect(
        host=p.hostname, port=p.port or 5432,
        dbname=p.path.lstrip("/"),
        user=p.username, password=p.password
    )
    cur = conn.cursor()
    cur.execute("SELECT symbol FROM tickers WHERE active = TRUE ORDER BY id")
    tickers = [row[0] for row in cur.fetchall()]
    cur.close()
    conn.close()
    return tickers

def ingest_wrapper():
    from src.data.ingestion import run_ingestion
    tickers = get_tickers_from_db()
    for ticker in tickers:
        run_ingestion(ticker)

def train_wrapper():
    from src.models.run_training import run_training_multi
    tickers = get_tickers_from_db()
    run_training_multi(tickers)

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
