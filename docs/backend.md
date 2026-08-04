# Backend

The backend is a FastAPI service that validates uploads, runs inference, and combines model output with a versioned disease catalog.

## Architecture

- `app/main.py` defines the FastAPI application.
- A startup lifespan hook loads the inference services once:
  - `DiseasePredictor`
  - `LeafValidator`
  - `RecommendationService`
- CORS is enabled using origins from `.env`.
- Error handling is centralized with custom exception handlers for API errors and request validation failures.

## Routes

- `GET /health` returns a lightweight liveness check.
- `GET /ready` verifies the inference services are loaded.
- `POST /predict` accepts a multipart image upload in the `file` field.

## Prediction flow (`app/routes/prediction.py`)

1. Validate the request and file content type.
2. Enforce maximum upload size from settings.
3. Parse the uploaded bytes into a PIL image and verify the image is valid.
4. Use `LeafValidator.is_plant()` to confirm the image appears plant-related.
5. Run `DiseasePredictor.predict()` to compute the top 3 PlantVillage class probabilities.
6. If the top confidence is below `CONFIDENCE_THRESHOLD`, return a `422` low-confidence response with guidance.
7. Otherwise, normalize the model class name into a user-friendly crop and disease label.
8. Look up the matching catalog entry from `RecommendationService`.
9. Return a structured `PredictionResponse` with prediction details, recommendation content, and knowledge base version.

## Services

- `DiseasePredictor` loads a ResNet18 model and adapts its final layer to 38 PlantVillage classes.
- `LeafValidator` uses a pretrained MobileNetV3 ImageNet model as a heuristic plant-content guard.
- `RecommendationService` loads `backend/app/knowledge/plant_diseases_v1.json` and returns cataloged disease guidance.

## Schema models

- `app/schemas/prediction.py` defines:
  - `PredictionResponse`
  - `Prediction`
  - `Recommendation`
  - `TopPrediction`
  - `ErrorResponse`
  - `LowConfidenceResponse`

## Configuration

- `app/config.py` loads settings from `.env`.
- Important values:
  - `MAX_UPLOAD_BYTES`
  - `CONFIDENCE_THRESHOLD`
  - `MODEL_VERSION`
  - `KNOWLEDGE_BASE_VERSION`
  - `ALLOWED_IMAGE_CONTENT_TYPES`
  - `CORS_ORIGINS`

## Dependencies

- FastAPI
- Uvicorn
- python-multipart
- torch / torchvision
- Pillow
- python-dotenv
- pydantic

## Notes

- The backend is the authoritative execution layer. It handles the actual model inference and catalog lookup.
- The service is designed so the JSON recommendation catalog can be replaced by a database later without changing the API.
