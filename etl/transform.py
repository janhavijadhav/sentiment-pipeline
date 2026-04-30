import pandas as pd
import re
import uuid
from datetime import datetime, timezone
from etl.logger import get_logger

log = get_logger(__name__)

def clean_text(text: str) -> str:
    if not isinstance(text, str):
        return ""
    text = text.strip()
    text = re.sub(r"<[^>]+>", "", text)          # strip HTML tags
    text = re.sub(r"http\S+|www\.\S+", "", text)  # strip URLs
    text = re.sub(r"\s+", " ", text)              # collapse whitespace
    return text.strip()

def transform_reviews(df: pd.DataFrame) -> pd.DataFrame:
    log.info("transforming_reviews", rows=len(df))

    df = df.copy()

    # Clean text
    df["review_text"] = df["review_text"].apply(clean_text)

    # Normalise rating to int
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce").fillna(0).astype(int)

    # Add metadata tags
    df["word_count"] = df["review_text"].str.split().str.len()
    df["char_count"] = df["review_text"].str.len()
    df["has_short_review"] = df["word_count"] < 5

    # Derive a rating_label for quick filtering
    df["rating_label"] = pd.cut(
        df["rating"],
        bins=[0, 2, 3, 5],
        labels=["negative", "neutral", "positive"],
    )

    # Ensure ingested_at is set
    now = datetime.now(timezone.utc).isoformat()
    df["ingested_at"] = now

    # Ensure source column exists
    if "source" not in df.columns:
        df["source"] = "unknown"
    df["source"] = df["source"].fillna("unknown")

    log.info(
        "transform_complete",
        rows=len(df),
        avg_word_count=round(df["word_count"].mean(), 1),
        rating_dist=df["rating_label"].value_counts().to_dict(),
    )

    return df


def transform_products(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["name"] = df["name"].str.strip()
    df["category"] = df["category"].str.strip().str.title()
    return df
