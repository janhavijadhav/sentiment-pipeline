import pandas as pd
from typing import Tuple
from etl.logger import get_logger

log = get_logger(__name__)

def validate_reviews(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Returns (valid_df, invalid_df).
    Logs every validation failure with a reason tag.
    """
    invalid_mask = pd.Series(False, index=df.index)
    reasons = pd.Series("", index=df.index)

    # Rule 1: review_text must not be empty
    empty_text = df["review_text"].isna() | (df["review_text"].str.strip() == "")
    reasons[empty_text] = "empty_review_text"
    invalid_mask |= empty_text

    # Rule 2: rating must be 1–5
    bad_rating = ~df["rating"].between(1, 5)
    reasons[bad_rating & ~invalid_mask] = "invalid_rating"
    invalid_mask |= bad_rating

    # Rule 3: product_id must be present
    no_product = df["product_id"].isna()
    reasons[no_product & ~invalid_mask] = "missing_product_id"
    invalid_mask |= no_product

    # Rule 4: review_text must be at least 10 characters
    too_short = df["review_text"].str.strip().str.len() < 10
    reasons[too_short & ~invalid_mask] = "review_too_short"
    invalid_mask |= too_short

    # Rule 5: no duplicate review_ids within this chunk
    dupes = df.duplicated(subset=["review_id"], keep="first")
    reasons[dupes & ~invalid_mask] = "duplicate_review_id"
    invalid_mask |= dupes

    valid_df = df[~invalid_mask].copy()
    invalid_df = df[invalid_mask].copy()
    invalid_df["failure_reason"] = reasons[invalid_mask]

    log.info(
        "validation_complete",
        total=len(df),
        valid=len(valid_df),
        invalid=len(invalid_df),
    )

    if len(invalid_df) > 0:
        log.warning(
            "invalid_records_found",
            count=len(invalid_df),
            reasons=invalid_df["failure_reason"].value_counts().to_dict(),
        )

    return valid_df, invalid_df
