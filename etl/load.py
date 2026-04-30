import pandas as pd
import uuid
from datetime import datetime, timezone
from sqlalchemy import create_engine, text
from sqlalchemy.dialects.postgresql import insert
from etl.config import get_settings
from etl.logger import get_logger

log = get_logger(__name__)

def get_engine():
    settings = get_settings()
    return create_engine(settings.database_url, pool_pre_ping=True)

def load_products(df: pd.DataFrame) -> int:
    engine = get_engine()
    rows = df[["product_id", "name", "category"]].to_dict(orient="records")

    with engine.begin() as conn:
        stmt = insert(__import__("sqlalchemy").table(
            "products",
            *[__import__("sqlalchemy").column(c) for c in ["product_id", "name", "category"]]
        )).values(rows)
        stmt = stmt.on_conflict_do_nothing(index_elements=["product_id"])
        result = conn.execute(stmt)

    log.info("products_loaded", inserted=result.rowcount)
    return result.rowcount

def load_reviews(df: pd.DataFrame) -> int:
    engine = get_engine()

    cols = ["review_id", "product_id", "reviewer_name", "review_text",
            "rating", "source", "created_at", "ingested_at"]
    available = [c for c in cols if c in df.columns]
    chunk = df[available].copy()

    # Ensure created_at exists
    if "created_at" not in chunk.columns:
        chunk["created_at"] = datetime.now(timezone.utc).isoformat()

    rows = chunk.to_dict(orient="records")

    inserted = 0
    batch_size = 5_000
    with engine.begin() as conn:
        for i in range(0, len(rows), batch_size):
            batch = rows[i : i + batch_size]
            conn.execute(
                text("""
                    INSERT INTO reviews
                        (review_id, product_id, reviewer_name, review_text,
                         rating, source, created_at, ingested_at)
                    VALUES
                        (:review_id, :product_id, :reviewer_name, :review_text,
                         :rating, :source, :created_at, :ingested_at)
                    ON CONFLICT (review_id) DO NOTHING
                """),
                batch,
            )
            inserted += len(batch)
            log.info("batch_loaded", batch_start=i, batch_size=len(batch))

    log.info("reviews_loaded", total_inserted=inserted)
    return inserted

def record_pipeline_run(run_id: str, status: str, records_in: int,
                        records_out: int, errors: int):
    engine = get_engine()
    with engine.begin() as conn:
        conn.execute(
            text("""
                INSERT INTO pipeline_runs
                    (run_id, status, records_in, records_out, errors, finished_at)
                VALUES
                    (:run_id, :status, :records_in, :records_out, :errors, NOW())
                ON CONFLICT (run_id) DO UPDATE SET
                    status = EXCLUDED.status,
                    records_out = EXCLUDED.records_out,
                    errors = EXCLUDED.errors,
                    finished_at = EXCLUDED.finished_at
            """),
            {
                "run_id": run_id,
                "status": status,
                "records_in": records_in,
                "records_out": records_out,
                "errors": errors,
            },
        )
    log.info("pipeline_run_recorded", run_id=run_id, status=status)
