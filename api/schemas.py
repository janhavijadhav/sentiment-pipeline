from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime


class PredictRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)
    save_result: bool = Field(default=False)
    review_id: Optional[str] = Field(default=None)

    @field_validator("text")
    @classmethod
    def text_must_not_be_blank(cls, v):
        if not v.strip():
            raise ValueError("text must not be blank")
        return v.strip()


class BatchPredictRequest(BaseModel):
    texts: list[str] = Field(..., min_length=1, max_length=100)

    @field_validator("texts")
    @classmethod
    def texts_must_not_be_empty(cls, v):
        if not v:
            raise ValueError("texts list cannot be empty")
        return [t.strip() for t in v if t.strip()]


class PredictResponse(BaseModel):
    model_config = {"protected_namespaces": ()}
    label: str
    score: float
    all_scores: dict[str, float]
    model_version: str
    review_id: Optional[str] = None


class ReviewOut(BaseModel):
    review_id: str
    product_id: str
    reviewer_name: Optional[str]
    review_text: str
    rating: int
    source: Optional[str]
    created_at: Optional[datetime]
    sentiment_label: Optional[str] = None
    sentiment_score: Optional[float] = None

    class Config:
        from_attributes = True


class DataResponse(BaseModel):
    total: int
    page: int
    page_size: int
    results: list[ReviewOut]


class HealthResponse(BaseModel):
    status: str
    db: str
    model: str
    version: str = "1.0.0"


class PipelineRunOut(BaseModel):
    run_id: str
    status: str
    records_in: int
    records_out: int
    errors: int
    started_at: Optional[datetime]
    finished_at: Optional[datetime]
