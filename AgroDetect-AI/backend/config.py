from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"
FRONTEND_DIR = BASE_DIR / "frontend"

DISEASE_MODEL_PATH = MODELS_DIR / "disease_model.keras"
PLANT_CHECKER_MODEL_PATH = MODELS_DIR / "plant_checker.keras"
DISEASE_CLASSES_PATH = MODELS_DIR / "disease_classes.json"

IMAGE_SIZE = (224, 224)
PLANT_CONFIDENCE_THRESHOLD = 0.60
MAX_CONTENT_LENGTH = 8 * 1024 * 1024
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
SUPPORTED_LANGUAGES = {"en", "hi", "te"}
