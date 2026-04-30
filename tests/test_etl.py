import pandas as pd
import pytest
from etl.transform import clean_text, transform_reviews
from etl.validate import validate_reviews


def test_clean_text_strips_html():
    assert clean_text("<b>Hello</b>") == "Hello"


def test_clean_text_strips_urls():
    assert clean_text("Visit http://example.com today") == "Visit today"


def test_clean_text_collapses_whitespace():
    assert clean_text("hello   world") == "hello world"


def test_validate_reviews_empty_text():
    df = pd.DataFrame([{
        "review_id": "1", "product_id": "p1",
        "review_text": "", "rating": 5
    }])
    valid, invalid = validate_reviews(df)
    assert len(valid) == 0
    assert len(invalid) == 1
    assert invalid.iloc[0]["failure_reason"] == "empty_review_text"


def test_validate_reviews_bad_rating():
    df = pd.DataFrame([{
        "review_id": "1", "product_id": "p1",
        "review_text": "Great product!", "rating": 6
    }])
    valid, invalid = validate_reviews(df)
    assert len(invalid) == 1
    assert invalid.iloc[0]["failure_reason"] == "invalid_rating"


def test_validate_reviews_passes_valid():
    df = pd.DataFrame([{
        "review_id": "1", "product_id": "p1",
        "review_text": "Great product!", "rating": 5
    }])
    valid, invalid = validate_reviews(df)
    assert len(valid) == 1
    assert len(invalid) == 0


def test_transform_adds_metadata():
    df = pd.DataFrame([{
        "review_id": "1", "product_id": "p1",
        "review_text": "Great product!", "rating": 5,
        "source": "web", "created_at": "2024-01-01"
    }])
    result = transform_reviews(df)
    assert "word_count" in result.columns
    assert "char_count" in result.columns
    assert "rating_label" in result.columns
    assert result.iloc[0]["rating_label"] == "positive"
