from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

from config import ALLOWED_EXTENSIONS, FRONTEND_DIR, MAX_CONTENT_LENGTH, SUPPORTED_LANGUAGES
from inference import AgroPredictor


app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")
CORS(app)
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH

predictor = AgroPredictor()


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def resolve_language(raw_lang: str | None) -> str:
    lang = (raw_lang or "en").strip().lower()
    return lang if lang in SUPPORTED_LANGUAGES else "en"


@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify(
        {
            "status": "ok",
            "model_ready": predictor.is_ready,
            "supported_languages": sorted(SUPPORTED_LANGUAGES),
        }
    )


@app.route("/api/predict", methods=["POST"])
def predict():
    if "image" not in request.files:
        return jsonify({"status": "error", "message": "No image file provided."}), 400

    file = request.files["image"]

    if file.filename == "":
        return jsonify({"status": "error", "message": "Empty filename."}), 400

    if not allowed_file(file.filename):
        return jsonify(
            {
                "status": "error",
                "message": "Unsupported image type. Use JPG, JPEG, PNG, or WEBP.",
            }
        ), 400

    lang = resolve_language(request.form.get("lang"))

    try:
        result = predictor.predict(file.read(), language=lang)
    except ValueError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400
    except RuntimeError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 503
    except Exception as exc:  # noqa: BLE001
        return jsonify({"status": "error", "message": f"Unexpected server error: {exc}"}), 500

    return jsonify(result), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
