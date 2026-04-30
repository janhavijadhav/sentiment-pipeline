import pandas as pd
import uuid
from pathlib import Path
from etl.logger import get_logger

log = get_logger(__name__)

def extract_products(filepath: str) -> pd.DataFrame:
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Products file not found: {filepath}")

    log.info("extracting_products", filepath=filepath)
    df = pd.read_csv(filepath)

    required = {"product_id", "name", "category"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns in products file: {missing}")

    original_count = len(df)
    df = df.drop_duplicates(subset=["product_id"])
    df = df.dropna(subset=["product_id", "name"])

    log.info(
        "products_extracted",
        total=original_count,
        after_dedup=len(df),
        dropped=original_count - len(df),
    )
    return df


def extract_reviews(filepath: str, chunksize: int = 50_000):
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Reviews file not found: {filepath}")

    log.info("extracting_reviews", filepath=filepath, chunksize=chunksize)

    total_rows = 0
    for chunk_num, chunk in enumerate(pd.read_csv(filepath, chunksize=chunksize)):
        required = {"review_id", "product_id", "review_text", "rating"}
        missing = required - set(chunk.columns)
        if missing:
            raise ValueError(f"Missing columns in reviews file: {missing}")

        total_rows += len(chunk)
        log.info(
            "chunk_extracted",
            chunk=chunk_num + 1,
            rows=len(chunk),
            cumulative=total_rows,
        )
        yield chunk

    log.info("extraction_complete", total_rows=total_rows)
