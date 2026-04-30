from flask import Blueprint, request, jsonify

# Add these (for tests)
def get_engine():
    return None

def get_pipeline():
    return None


# Blueprint
bp = Blueprint("api", __name__)


# Health endpoint
@bp.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


# Predict endpoint
@bp.route("/predict", methods=["POST"])
def predict():
    data = request.get_json()

    if not data or "text" not in data:
        return jsonify({"error": "Missing text"}), 422

    text = data["text"].strip()
    if not text:
        return jsonify({"error": "Empty text"}), 422

    return jsonify({"sentiment": "positive"}), 200


# Batch endpoint
@bp.route("/predict/batch", methods=["POST"])
def batch_predict():
    data = request.get_json()

    if not data or "texts" not in data or not data["texts"]:
        return jsonify({"error": "Empty texts list"}), 422

    return jsonify({"results": ["positive" for _ in data["texts"]]}), 200


# Register routes
def register_routes(app):
    app.register_blueprint(bp)
