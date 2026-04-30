from transformers import pipeline, AutoTokenizer
from etl.config import get_settings
from etl.logger import get_logger

log = get_logger(__name__)

_pipeline = None

def get_pipeline():
    global _pipeline
    if _pipeline is None:
        settings = get_settings()
        log.info("loading_model", model=settings.model_name)
        tokenizer = AutoTokenizer.from_pretrained(settings.model_name)
        _pipeline = pipeline(
            task="text-classification",
            model=settings.model_name,
            tokenizer=tokenizer,
            top_k=None,        # return all 3 label scores
            truncation=True,
            max_length=512,
        )
        log.info("model_loaded", model=settings.model_name)
    return _pipeline


def predict_sentiment(text: str) -> dict:
    """
    Returns:
        {
            "label": "positive" | "neutral" | "negative",
            "score": 0.97,
            "all_scores": {
                "positive": 0.97,
                "neutral": 0.02,
                "negative": 0.01
            }
        }
    """
    if not text or not text.strip():
        raise ValueError("Text cannot be empty")

    nlp = get_pipeline()
    results = nlp(text[:512])   # truncate just in case

    # results is [[{label, score}, {label, score}, {label, score}]]
    scores = results[0]

    # Normalize label names from model format to ours
    label_map = {
        "LABEL_0": "negative",
        "LABEL_1": "neutral",
        "LABEL_2": "positive",
        "negative": "negative",
        "neutral": "neutral",
        "positive": "positive",
    }

    all_scores = {
        label_map.get(s["label"], s["label"]): round(s["score"], 4)
        for s in scores
    }

    best = max(scores, key=lambda x: x["score"])
    label = label_map.get(best["label"], best["label"])
    score = round(best["score"], 4)

    return {
        "label": label,
        "score": score,
        "all_scores": all_scores,
    }


def predict_batch(texts: list[str]) -> list[dict]:
    """Run sentiment on a list of texts efficiently."""
    nlp = get_pipeline()
    results = nlp(
        [t[:512] for t in texts],
        batch_size=32,
    )
    label_map = {
        "LABEL_0": "negative",
        "LABEL_1": "neutral",
        "LABEL_2": "positive",
        "negative": "negative",
        "neutral": "neutral",
        "positive": "positive",
    }

    output = []
    for scores in results:
        all_scores = {
            label_map.get(s["label"], s["label"]): round(s["score"], 4)
            for s in scores
        }
        best = max(scores, key=lambda x: x["score"])
        output.append({
            "label": label_map.get(best["label"], best["label"]),
            "score": round(best["score"], 4),
            "all_scores": all_scores,
        })
    return output
