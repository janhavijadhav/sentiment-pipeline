import uuid
from datetime import datetime, timezone
from etl.extract import extract_products, extract_reviews
from etl.transform import transform_products, transform_reviews
from etl.validate import validate_reviews
from etl.load import load_products, load_reviews, record_pipeline_run
from etl.logger import get_logger

log = get_logger(__name__)

def run_pipeline(
    products_path: str = "data/products.csv",
    reviews_path: str = "data/reviews.csv",
):
    run_id = str(uuid.uuid4())
    started = datetime.now(timezone.utc)
    log.info("pipeline_started", run_id=run_id)

    total_in = 0
    total_out = 0
    total_errors = 0

    try:
        # --- Products ---
        products_df = extract_products(products_path)
        products_df = transform_products(products_df)
        load_products(products_df)

        # --- Reviews (chunked) ---
        for chunk in extract_reviews(reviews_path):
            total_in += len(chunk)

            valid_df, invalid_df = validate_reviews(chunk)
            total_errors += len(invalid_df)

            transformed_df = transform_reviews(valid_df)
            loaded = load_reviews(transformed_df)
            total_out += loaded

        duration = (datetime.now(timezone.utc) - started).total_seconds()
        log.info(
            "pipeline_complete",
            run_id=run_id,
            total_in=total_in,
            total_out=total_out,
            errors=total_errors,
            duration_seconds=round(duration, 2),
        )

        record_pipeline_run(run_id, "success", total_in, total_out, total_errors)

    except Exception as e:
        log.error("pipeline_failed", run_id=run_id, error=str(e), exc_info=True)
        record_pipeline_run(run_id, "failed", total_in, total_out, total_errors)
        raise

if __name__ == "__main__":
    run_pipeline()
