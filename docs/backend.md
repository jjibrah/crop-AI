# Backend

The backend is a FastAPI service powered by ONNX Runtime for CPU-optimized inference. It validates uploads, checks for plant-like imagery, checks an in-memory SHA-256 LRU prediction cache, runs disease classification, logs execution timing breakdowns, and returns catalog-backed recommendations.

## Architecture

- `app/main.py` defines the FastAPI application.
- A startup lifespan hook initializes the backend services:
  - `DiseasePredictor` (ONNX Runtime session for `plant_disease_model.onnx`)
  - `LeafValidator` (ONNX Runtime session for `leaf_validator_model.onnx`)
  - `RecommendationService` (loads disease guidance catalog `plant_diseases_v1.json`)
  - `PredictionCache` (in-memory LRU prediction cache with 500 max size and 1-hour TTL)
- CORS middleware supports allowed origins from environment settings.
- Structured JSON logging emits operational logs and request execution timing breakdowns.

## Routes

- `GET /health` returns a lightweight liveness check (`{"status": "ok"}`).
- `GET /ready` confirms all ONNX models and services are loaded.
- `POST /predict` accepts a multipart image upload in the `file` field.

## Prediction flow (`app/routes/prediction.py`)

1. Read uploaded file bytes and validate MIME type/extension.
2. Enforce maximum upload size limit (`MAX_UPLOAD_BYTES`).
3. Compute SHA-256 hash of the image bytes.
4. Check `PredictionCache`:
   - **Cache Hit**: Return cached JSON payload immediately (~0.15ms server time).
5. On Cache Miss:
   - Parse image bytes into a PIL RGB Image.
   - Run `LeafValidator.is_plant()` (MobileNetV3 ONNX model) to verify plant imagery.
   - Run `DiseasePredictor.predict()` (ResNet18 ONNX model) to compute top 3 PlantVillage class probabilities.
   - If top confidence is below `CONFIDENCE_THRESHOLD`, return a HTTP `422` low-confidence response.
   - Normalize class name into user-friendly crop and disease strings.
   - Retrieve disease details from `RecommendationService`.
   - Calculate sub-millisecond phase timings (`upload`, `preprocessing`, `validation`, `inference`, `lookup`, `total`) and emit structured JSON log.
   - Save prediction payload in `PredictionCache`.
   - Return structured `PredictionResponse`.

## Services

- `DiseasePredictor` (`app/services/disease_predictor.py`): Runs ONNX Runtime inference for `plant_disease_model.onnx` using NumPy preprocessing (224x224 resize, ImageNet normalization) and softmax top-3 sorting.
- `LeafValidator` (`app/services/leaf_validator.py`): Runs ONNX Runtime inference for `leaf_validator_model.onnx` and checks top predicted ImageNet label against plant keywords.
- `PredictionCache` (`app/services/cache.py`): In-memory LRU prediction cache storing up to 500 predictions with 1-hour TTL.
- `RecommendationService` (`app/services/recommendation_service.py`): Loads `app/knowledge/plant_diseases_v1.json` and supplies disease recommendation metadata.

## Scripts

- `scripts/export_models_to_onnx.py`: Converter script that exports PyTorch ResNet18 and MobileNetV3 model checkpoints to ONNX format.
- `scripts/benchmark_api.py`: Automated test client script for verifying `/health`, `/ready`, `/docs`, and measuring inference & cache hit latency.

## Configuration

- `app/config.py` loads environment variables from `.env`:
  - `MAX_UPLOAD_BYTES` (default: 10 MB)
  - `CONFIDENCE_THRESHOLD` (default: 80%)
  - `MODEL_VERSION` (default: `resnet18-v1.0`)
  - `KNOWLEDGE_BASE_VERSION` (default: `plant-diseases-v1`)
  - `ALLOWED_IMAGE_CONTENT_TYPES` (default: `image/jpeg,image/png,image/webp`)
  - `CORS_ORIGINS` (default: `https://crop-ai-sandy.vercel.app,http://localhost:5173`)

## Dependencies

- FastAPI & Starlette
- Uvicorn
- ONNX Runtime (`onnxruntime`)
- NumPy
- Pillow
- python-multipart
- python-dotenv
- pydantic
