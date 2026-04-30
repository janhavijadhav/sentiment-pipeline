# Product Sentiment Analysis Pipeline

An end-to-end MLOps pipeline that processes 500K+ product reviews, scores them with a transformer-based sentiment model, serves real-time predictions via a REST API, and monitors everything through Grafana dashboards — all containerized with Docker and automated with Airflow.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Data processing | Python, Pandas, SQLAlchemy |
| Database | PostgreSQL 15 |
| Sentiment model | HuggingFace cardiffnlp/twitter-roberta-base-sentiment-latest |
| REST API | Flask, Pydantic |
| Orchestration | Apache Airflow 2.8 |
| Monitoring | Prometheus, Grafana |
| Containerization | Docker, Docker Compose |
| CI/CD | GitHub Actions |
| Logging | structlog |
| Testing | pytest |

## Quick Start

### 1. Clone and setup
```bash
git clone <your-repo-url>
cd sentiment-pipeline
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Generate data
```bash
python data/generate.py
```

### 3. Start all services
```bash
docker compose up airflow-init
docker compose up -d
```

### 4. Run the ETL pipeline
```bash
python -m etl.pipeline
```

### 5. Start the API
```bash
flask --app "api.app:create_app" run --port 5001
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/predict` | Single prediction |
| POST | `/predict/batch` | Batch prediction |
| GET | `/data/reviews` | Paginated reviews |
| GET | `/data/stats` | Pipeline stats |
| GET | `/data/pipeline-runs` | Run history |
| GET | `/metrics` | Prometheus metrics |

## Example Request

```bash
curl -X POST http://localhost:5001/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "This product is absolutely amazing!"}'
```

## Response

```json
{
  "label": "positive",
  "score": 0.9851,
  "all_scores": {
    "positive": 0.9851,
    "neutral": 0.0088,
    "negative": 0.0061
  },
  "model_version": "cardiffnlp/twitter-roberta-base-sentiment-latest"
}
```

## Services

| Service | URL | Credentials |
|---------|-----|-------------|
| Flask API | http://localhost:5001 | - |
| Airflow | http://localhost:8080 | admin / admin |
| Grafana | http://localhost:3000 | admin / admin |
| Prometheus | http://localhost:9090 | - |
| PostgreSQL | localhost:5433 | sentiment_user / sentiment_pass |

## Running Tests

```bash
pytest tests/ -v
```

## CI/CD

GitHub Actions runs on every push to main:
1. Spins up PostgreSQL
2. Installs dependencies
3. Runs test suite
4. Builds Docker image

## Screenshots

### Airflow DAG — all tasks successful
![Airflow DAG](screenshots/airflow_dag.png)

### Grafana Monitoring Dashboard
![Grafana Dashboard](screenshots/grafana_dashboard.png)

### Prometheus Targets
![Prometheus Targets](screenshots/prometheus_targets.png)

### API Prediction Response
![API Predict](screenshots/api_predict.png)
