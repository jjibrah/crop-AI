# AgriVision Crop Disease Detection

AgriVision is an educational, high-performance crop-health decision-support web application. The system consists of a React + Vite frontend and a FastAPI backend powered by ONNX Runtime for CPU-optimized inference. The frontend compresses and uploads leaf images, the backend validates and classifies them using ONNX models, checks a SHA-256 LRU prediction cache, and combines results with a versioned disease catalog to deliver instant, structured guidance.

> This application is not a medical or agricultural diagnosis service. It classifies images only, and its recommendations are sourced from a curated catalog rather than generated on demand.

## Live Production Deployment

- **Frontend Application (Vercel):** [https://crop-ai-sandy.vercel.app](https://crop-ai-sandy.vercel.app)
- **Backend API Service (Railway):** [https://crop-ai-production-f1b8.up.railway.app](https://crop-ai-production-f1b8.up.railway.app)

## System overview

- **Frontend:** React + Vite TypeScript client with client-side image optimization (512px max dimension, quality 0.85 compression), interactive upload dropzone, progress indicators, and disease recommendations.
- **Backend:** FastAPI service using ONNX Runtime for CPU inference, SHA-256 LRU prediction caching (500 capacity, 1-hour TTL), sub-millisecond execution timing breakdown logging, and strict error handling.
- **Inference Model:** ResNet18 classifier converted to ONNX (`plant_disease_model.onnx`) for 38 PlantVillage classes.
- **Validation Guard:** MobileNetV3 ImageNet model converted to ONNX (`leaf_validator_model.onnx`) as a plant-content guard.
- **Catalog:** A versioned JSON knowledge base providing disease descriptions, causes, symptoms, next steps, prevention tips, and professional guidance.

## Architecture

```text
Browser Image Selection (JPG / PNG / WebP)
  -> Client-side image compression (max 512px, JPEG/WebP)
  -> Multipart upload to FastAPI (/predict)
  -> Compute SHA-256 image hash & check LRU cache
       |--> [Cache Hit]: Return cached JSON immediately (~0.15ms)
       |--> [Cache Miss]:
              -> MobileNetV3 ONNX plant-content check
              -> ResNet18 ONNX PlantVillage classifier (38 classes, top 3)
              -> Confidence threshold check
              -> JSON disease knowledge base lookup
              -> Save result to LRU cache
              -> Log sub-millisecond execution timing breakdown
              -> Return structured JSON response
```

The backend loads its ONNX inference engines into memory during startup and does not persist uploaded image files.

## Project structure

```text
backend/
  app/
    config.py                         # Environment settings & ONNX model paths
    main.py                           # FastAPI application, lifespan, JSON logger, health checks
    knowledge/
      plant_diseases_v1.json          # Versioned catalog for all 38 model classes
      imagenet_categories.json        # 1000 ImageNet categories for leaf validation
    routes/prediction.py              # Upload, validation, ONNX inference, cache & timing logs
    schemas/prediction.py             # Pydantic request-response models
    services/
      cache.py                        # SHA-256 in-memory LRU prediction cache (500 capacity, 1h TTL)
      disease_predictor.py            # ResNet18 ONNX Runtime predictor & top-3 calculation
      leaf_validator.py               # MobileNetV3 ONNX Runtime plant-content validator
      recommendation_service.py       # Catalog loader & lookup abstraction
  model/
    plant_disease_model.onnx          # Exported ONNX ResNet18 disease classifier (44.7 MB)
    leaf_validator_model.onnx         # Exported ONNX MobileNetV3 plant validator (10.1 MB)
    resnet18_plant_disease.pth        # Original PyTorch weights
  scripts/
    export_models_to_onnx.py          # PyTorch-to-ONNX model converter script
    benchmark_api.py                  # API verification and latency benchmarking script
  Dockerfile                          # Lightweight container build (~300MB) without PyTorch runtime
  requirements.txt                    # Production dependencies (FastAPI, ONNX Runtime, Pillow, NumPy)
frontend/                             # React/Vite client
  src/
    services/
      imageCompressor.ts              # Client-side 512px canvas resizer & compressor
      predictionService.ts            # API client for /predict with environment URL handling
notebooka/                            # Model-training and evaluation notebooks
test_images/                          # Sample test images for manual and benchmark verification
```

## API endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/health` | Lightweight liveness check (`{"status": "ok"}`). |
| `GET` | `/ready` | Confirms ONNX inference services and cache are loaded. |
| `POST` | `/predict` | Upload a leaf image with `file` multipart field. |

### Successful prediction example

```json
{
  "success": true,
  "prediction": {
    "crop": "Tomato",
    "disease": "Leaf Mold",
    "class_name": "Tomato___Leaf_Mold",
    "confidence": 99.87,
    "model_version": "resnet18-v1.0",
    "top_predictions": [
      {"class_name": "Tomato___Leaf_Mold", "confidence": 99.87},
      {"class_name": "Tomato___Septoria_leaf_spot", "confidence": 0.05},
      {"class_name": "Tomato___Late_blight", "confidence": 0.03}
    ]
  },
  "recommendation": {
    "scientific_name": "Passalora fulva",
    "cause": "A fungal disease favored by high humidity and poor air circulation.",
    "symptoms": ["Pale yellow patches on upper leaf surfaces", "Olive-green to brown growth beneath leaves"],
    "next_steps": ["Improve ventilation", "Remove heavily affected leaves where practical"],
    "prevention": ["Reduce humidity", "Avoid overcrowding"],
    "severity": "Moderate",
    "recommended_action": "Improve growing conditions and consult local guidance if it spreads.",
    "warning": "This prediction is generated by an AI model and should be confirmed with a qualified agronomist."
  },
  "knowledge_base_version": "plant-diseases-v1"
}
```

### Low-confidence response

When top class confidence is below `CONFIDENCE_THRESHOLD`, the backend returns HTTP `422`:

```json
{
  "success": false,
  "message": "The model could not determine the disease reliably.",
  "confidence": 61.4,
  "guidance": ["Capture the entire leaf.", "Use natural lighting.", "Avoid blurry photos.", "Use a plain background."]
}
```

## Execution Timing Logs

Every `/predict` request emits a structured JSON log containing phase timing details:

```json
{
  "level": "INFO",
  "event": "prediction_completed",
  "request_id": "909b008c-c391-4648-811a-0557f8050586",
  "confidence": 99.87,
  "duration_ms": 93.93,
  "class_name": "Tomato___Leaf_Mold",
  "timing": {
    "upload": 0.11,
    "preprocessing": 31.49,
    "validation": 21.61,
    "inference": 40.72,
    "lookup": 0.01,
    "total": 93.93
  },
  "cache_hit": false
}
```

## Running locally

### Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### Export ONNX Models (Optional)

To re-export PyTorch weights to ONNX format:
```powershell
python scripts/export_models_to_onnx.py
```

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Then open `http://localhost:5173`.

### Verify & Benchmark Services

Run the automated test and latency benchmark:
```powershell
python scripts/benchmark_api.py
```

## Configuration

Configure settings in `backend/.env`:

| Setting | Default | Meaning |
| --- | --- | --- |
| `CORS_ORIGINS` | `https://crop-ai-sandy.vercel.app,http://localhost:5173` | Allowed browser origins. |
| `MAX_UPLOAD_BYTES` | `10485760` | Maximum upload size in bytes (10 MB). |
| `CONFIDENCE_THRESHOLD` | `80` | Minimum percentage required for a disease result. |
| `MODEL_VERSION` | `resnet18-v1.0` | Model version returned with predictions. |
| `KNOWLEDGE_BASE_VERSION` | `plant-diseases-v1` | Catalog version returned with guidance. |
| `ALLOWED_IMAGE_CONTENT_TYPES` | `image/jpeg,image/png,image/webp` | Accepted upload MIME types. |

---

**Author:** Ibrahim
