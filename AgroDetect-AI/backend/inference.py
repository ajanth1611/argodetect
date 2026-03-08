import io
import json
from pathlib import Path

import numpy as np
import tensorflow as tf
from PIL import Image, UnidentifiedImageError

from config import (
    DISEASE_CLASSES_PATH,
    DISEASE_MODEL_PATH,
    IMAGE_SIZE,
    PLANT_CHECKER_MODEL_PATH,
    PLANT_CONFIDENCE_THRESHOLD,
    SUPPORTED_LANGUAGES,
)
from disease_info import DEFAULT_DISEASE_RESPONSE, DISEASE_DETAILS


class AgroPredictor:
    def __init__(self) -> None:
        self.disease_model = self._load_model(DISEASE_MODEL_PATH)
        self.plant_checker_model = self._load_model(PLANT_CHECKER_MODEL_PATH)
        self.class_names = self._load_classes(DISEASE_CLASSES_PATH)

    @staticmethod
    def _load_model(path: Path):
        return tf.keras.models.load_model(path) if path.exists() else None

    @staticmethod
    def _load_classes(path: Path):
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
        return []

    @property
    def is_ready(self) -> bool:
        return (
            self.disease_model is not None
            and self.plant_checker_model is not None
            and len(self.class_names) > 0
        )

    def _preprocess(self, image_bytes: bytes) -> np.ndarray:
        try:
            image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        except UnidentifiedImageError as exc:
            raise ValueError("Uploaded file is not a valid image.") from exc

        image = image.resize(IMAGE_SIZE)
        arr = np.asarray(image, dtype=np.float32) / 255.0
        return np.expand_dims(arr, axis=0)

    def _plant_probability(self, tensor: np.ndarray) -> float:
        pred = self.plant_checker_model.predict(tensor, verbose=0)
        return float(pred[0][0])

    @staticmethod
    def _pick_language(language: str | None) -> str:
        lang = (language or "en").strip().lower()
        return lang if lang in SUPPORTED_LANGUAGES else "en"

    @staticmethod
    def _localize(details: dict, key: str, lang: str) -> str:
        field = details.get(key, {})
        if isinstance(field, dict):
            return field.get(lang) or field.get("en") or ""
        return str(field)

    def _disease_prediction(self, tensor: np.ndarray, lang: str):
        probs = self.disease_model.predict(tensor, verbose=0)[0]
        top_index = int(np.argmax(probs))
        disease_class = self.class_names[top_index]
        confidence = float(probs[top_index])
        details = DISEASE_DETAILS.get(disease_class, DEFAULT_DISEASE_RESPONSE)

        top_indices = np.argsort(probs)[::-1][:3]
        top_predictions = []
        for idx in top_indices:
            class_name = self.class_names[int(idx)]
            class_details = DISEASE_DETAILS.get(class_name, DEFAULT_DISEASE_RESPONSE)
            top_predictions.append(
                {
                    "disease_class": class_name,
                    "disease_name": self._localize(class_details, "name", lang),
                    "confidence": round(float(probs[int(idx)]), 4),
                }
            )

        return {
            "disease_class": disease_class,
            "disease_name": self._localize(details, "name", lang),
            "confidence": round(confidence, 4),
            "treatment": self._localize(details, "treatment", lang),
            "prevention": self._localize(details, "prevention", lang),
            "top_predictions": top_predictions,
        }

    def predict(self, image_bytes: bytes, language: str = "en") -> dict:
        if not self.is_ready:
            raise RuntimeError(
                "Models or class labels are missing. Train models first or place them in /models."
            )

        lang = self._pick_language(language)
        tensor = self._preprocess(image_bytes)
        plant_prob = self._plant_probability(tensor)

        if plant_prob < PLANT_CONFIDENCE_THRESHOLD:
            reject_message = {
                "en": "This image does not appear to be a plant leaf. Please upload a clear leaf photo.",
                "hi": "यह चित्र पौधे की पत्ती जैसा नहीं लग रहा। कृपया साफ पत्ती की फोटो अपलोड करें।",
                "te": "ఈ చిత్రం మొక్క ఆకు వంటి లేదు. దయచేసి స్పష్టమైన ఆకు ఫోటో అప్లోడ్ చేయండి.",
            }
            return {
                "status": "rejected",
                "language": lang,
                "is_plant": False,
                "plant_confidence": round(plant_prob, 4),
                "message": reject_message.get(lang, reject_message["en"]),
            }

        disease_result = self._disease_prediction(tensor, lang)
        return {
            "status": "success",
            "language": lang,
            "is_plant": True,
            "plant_confidence": round(plant_prob, 4),
            **disease_result,
        }
