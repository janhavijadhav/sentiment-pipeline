import pytest
from unittest.mock import patch, MagicMock
from api.app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_health_endpoint(client):
    with patch("api.routes.get_engine") as mock_engine, \
         patch("api.routes.get_pipeline") as mock_pipeline:
        mock_conn = MagicMock()
        mock_engine.return_value.connect.return_value.__enter__ = lambda s: mock_conn
        mock_engine.return_value.connect.return_value.__exit__ = MagicMock(return_value=False)
        response = client.get("/health")
        assert response.status_code in [200, 503]


def test_predict_missing_text(client):
    response = client.post("/predict",
        json={},
        content_type="application/json"
    )
    assert response.status_code == 422


def test_predict_empty_text(client):
    response = client.post("/predict",
        json={"text": "   "},
        content_type="application/json"
    )
    assert response.status_code == 422


def test_batch_predict_empty_list(client):
    response = client.post("/predict/batch",
        json={"texts": []},
        content_type="application/json"
    )
    assert response.status_code == 422
