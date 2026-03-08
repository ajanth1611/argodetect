# AgroDetect AI

AgroDetect AI is a production-ready full-stack plant intelligence system for farmers, agronomists, and field teams.

## What It Delivers
- Plant vs non-plant screening using a dedicated CNN gate model
- Leaf disease detection using TensorFlow CNN classifier
- Confidence score visualization (plant confidence + disease confidence + top-3 classes)
- Treatment recommendation system
- Prevention guidance for field-level risk reduction
- Live camera detection in browser (capture + infer)
- Multilingual UX and responses: English, Hindi, Telugu
- Mobile responsive farmer-friendly interface
- Flask API backend with clean response contracts

## Project Structure
```text
AgroDetect-AI/
+-- backend/
¦   +-- __init__.py
¦   +-- app.py
¦   +-- config.py
¦   +-- disease_info.py
¦   +-- inference.py
¦   +-- train_disease_model.py
¦   +-- train_plant_checker.py
+-- frontend/
¦   +-- index.html
¦   +-- styles.css
¦   +-- app.js
+-- data/
¦   +-- disease_dataset/
¦   +-- plant_nonplant_dataset/
+-- models/
+-- artifacts/
+-- requirements.txt
+-- README.md
```

## Dataset Requirements
### 1) Disease Dataset
Place class folders in:
`data/disease_dataset/`

Example:
```text
data/disease_dataset/
+-- Tomato___Early_blight/
+-- Tomato___Late_blight/
+-- Tomato___healthy/
+-- Potato___Late_blight/
+-- Pepper__bell___Bacterial_spot/
```

### 2) Plant Gate Dataset
Must be exactly:
```text
data/plant_nonplant_dataset/
+-- non_plant/
+-- plant/
```

## Setup
```bash
cd AgroDetect-AI
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Train CNN Models
```bash
python backend/train_plant_checker.py
python backend/train_disease_model.py
```

Model outputs:
- `models/plant_checker.keras`
- `models/disease_model.keras`
- `models/disease_classes.json`

## Run App
### Development
```bash
python backend/app.py
```

### Production (Windows-friendly)
```bash
waitress-serve --listen=0.0.0.0:5000 backend.app:app
```

Open: [http://127.0.0.1:5000](http://127.0.0.1:5000)

## API
### `GET /api/health`
Returns status, model readiness, and supported languages.

### `POST /api/predict`
Form-data fields:
- `image` (required)
- `lang` (`en`, `hi`, `te`, optional; default `en`)

Success response:
```json
{
  "status": "success",
  "language": "en",
  "is_plant": true,
  "plant_confidence": 0.94,
  "disease_class": "Tomato___Late_blight",
  "disease_name": "Tomato Late Blight",
  "confidence": 0.88,
  "treatment": "...",
  "prevention": "...",
  "top_predictions": [
    {
      "disease_class": "Tomato___Late_blight",
      "disease_name": "Tomato Late Blight",
      "confidence": 0.88
    }
  ]
}
```

Rejected response:
```json
{
  "status": "rejected",
  "language": "en",
  "is_plant": false,
  "plant_confidence": 0.29,
  "message": "This image does not appear to be a plant leaf. Please upload a clear leaf photo."
}
```
