from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.utils.dates import days_ago
import sys

sys.path.insert(0, "/opt/airflow")

default_args = {
    "owner": "sentiment-pipeline",
    "depends_on_past": False,
    "retries": 3,
    "retry_delay": timedelta(minutes=5),
    "retry_exponential_backoff": True,
    "email_on_failure": False,
    "email_on_retry": False,
}

dag = DAG(
    dag_id="sentiment_etl_pipeline",
    description="Daily ETL pipeline for product sentiment analysis",
    default_args=default_args,
    schedule_interval="0 2 * * *",
    start_date=days_ago(1),
    catchup=False,
    max_active_runs=1,
    tags=["etl", "sentiment", "production"],
)


# ── Task functions ────────────────────────────────────────────────────────────

def task_extract_products(**context):
    from etl.extract import extract_products
    from etl.transform import transform_products
    from etl.load import load_products
    import structlog
    log = structlog.get_logger()

    df = extract_products("/opt/airflow/data/products.csv")
    df = transform_products(df)
    count = load_products(df)
    log.info("airflow_products_loaded", count=count)
    context["ti"].xcom_push(key="products_count", value=len(df))


def task_extract_reviews(**context):
    from etl.extract import extract_reviews
    from etl.transform import transform_reviews
    from etl.validate import validate_reviews
    from etl.load import load_reviews
    import structlog
    log = structlog.get_logger()

    total_loaded = 0
    total_errors = 0

    for chunk in extract_reviews("/opt/airflow/data/reviews.csv"):
        valid_df, invalid_df = validate_reviews(chunk)
        total_errors += len(invalid_df)
        transformed = transform_reviews(valid_df)
        loaded = load_reviews(transformed)
        total_loaded += loaded

    log.info("airflow_reviews_loaded", total=total_loaded, errors=total_errors)
    context["ti"].xcom_push(key="reviews_loaded", value=total_loaded)
    context["ti"].xcom_push(key="reviews_errors", value=total_errors)


def task_run_sentiment_scoring(**context):
    import requests
    from sqlalchemy import create_engine, text
    from etl.config import get_settings
    import structlog
    log = structlog.get_logger()

    settings = get_settings()
    engine = create_engine(settings.database_url)

    # Get unscored reviews
    with engine.connect() as conn:
        rows = conn.execute(text("""
            SELECT r.review_id, r.review_text
            FROM reviews r
            LEFT JOIN sentiment_results sr ON sr.review_id = r.review_id
            WHERE sr.review_id IS NULL
            LIMIT 10000
        """)).mappings().all()

    if not rows:
        log.info("no_unscored_reviews")
        return

    log.info("scoring_reviews", count=len(rows))

    api_url = "http://api:5001/predict/batch"

    # Warm up the model first (first call loads model into memory)
    log.info("warming_up_api")
    warmup = requests.post(api_url, json={"texts": ["test"]}, timeout=120)
    log.info("api_warmed_up", status=warmup.status_code)

    # Call Flask API in batches of 50
    batch_size = 50
    all_results = []
    rows = list(rows)

    for i in range(0, len(rows), batch_size):
        batch = rows[i:i + batch_size]
        texts = [r["review_text"] for r in batch]
        response = requests.post(api_url, json={"texts": texts}, timeout=120)
        response.raise_for_status()
        all_results.extend(response.json()["results"])

    # Save results to DB
    with engine.begin() as conn:
        for row, result in zip(rows, all_results):
            conn.execute(text("""
                INSERT INTO sentiment_results
                    (review_id, label, score, model_version)
                VALUES
                    (:review_id, :label, :score, :model_version)
                ON CONFLICT DO NOTHING
            """), {
                "review_id": row["review_id"],
                "label": result["label"],
                "score": result["score"],
                "model_version": settings.model_name,
            })

    log.info("scoring_complete", scored=len(all_results))
    context["ti"].xcom_push(key="scored", value=len(all_results))


def task_validate_output(**context):
    from sqlalchemy import create_engine, text
    from etl.config import get_settings
    import structlog
    log = structlog.get_logger()

    engine = create_engine(get_settings().database_url)
    with engine.connect() as conn:
        total = conn.execute(text("SELECT COUNT(*) FROM reviews")).scalar()
        scored = conn.execute(text("SELECT COUNT(*) FROM sentiment_results")).scalar()

    pct = round((scored / total * 100), 1) if total > 0 else 0
    log.info("validation_complete", total=total, scored=scored, pct_scored=pct)

    if total == 0:
        raise ValueError("No reviews found in database — pipeline may have failed")


def task_record_run(**context):
    from etl.load import record_pipeline_run
    import uuid

    ti = context["ti"]
    reviews_loaded = ti.xcom_pull(key="reviews_loaded", task_ids="extract_reviews") or 0
    reviews_errors = ti.xcom_pull(key="reviews_errors", task_ids="extract_reviews") or 0

    record_pipeline_run(
        run_id=str(uuid.uuid4()),
        status="success",
        records_in=reviews_loaded + reviews_errors,
        records_out=reviews_loaded,
        errors=reviews_errors,
    )


# ── Task definitions ──────────────────────────────────────────────────────────

t1 = PythonOperator(
    task_id="extract_products",
    python_callable=task_extract_products,
    dag=dag,
)

t2 = PythonOperator(
    task_id="extract_reviews",
    python_callable=task_extract_reviews,
    dag=dag,
)

t3 = PythonOperator(
    task_id="run_sentiment_scoring",
    python_callable=task_run_sentiment_scoring,
    dag=dag,
)

t4 = PythonOperator(
    task_id="validate_output",
    python_callable=task_validate_output,
    dag=dag,
)

t5 = PythonOperator(
    task_id="record_pipeline_run",
    python_callable=task_record_run,
    dag=dag,
)

# ── Dependencies ──────────────────────────────────────────────────────────────

t1 >> t2 >> t3 >> t4 >> t5
