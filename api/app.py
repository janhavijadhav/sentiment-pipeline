from flask import Flask
from prometheus_flask_exporter import PrometheusMetrics
from prometheus_client import REGISTRY
from api.routes import register_routes


def create_app():
    app = Flask(__name__)

    # Initialize Prometheus metrics
    metrics = PrometheusMetrics(app)

    # Prevent duplicate metric registration (for tests)
    try:
        if "app_info" not in REGISTRY._names_to_collectors:
            metrics.info(
                "app_info",
                "Sentiment Analysis API",
                version="1.0.0"
            )
    except ValueError:
        pass

    # Register routes
    register_routes(app)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000)
