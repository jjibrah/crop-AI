# Crop AI Game Plan & Roadmap

## Current System Status (Production Optimization Complete)

CropAI is a deployed, high-performance crop disease assistant consisting of:
- **Production Backend:** FastAPI service deployed on Railway (`https://crop-ai-production-f1b8.up.railway.app`) powered by **ONNX Runtime** C++ inference, SHA-256 in-memory LRU prediction caching, and structured execution timing breakdown logs.
- **Production Frontend:** React + Vite SPA deployed on Vercel (`https://crop-ai-sandy.vercel.app`) with client-side image compression (512px canvas resizer, JPEG/WebP encoding).
- **Disease Catalog:** Versioned JSON knowledge base (`plant-diseases-v1`) providing structured symptoms, causes, next steps, and agronomist guidance.

---

## 1. Product Vision

CropAI helps farmers, gardeners, and agricultural extension workers identify likely plant leaf diseases early from a photo, receive confidence metrics and top candidate predictions, and obtain actionable next-step advice before disease spreads.

---

## 2. Core Architecture Strategy

1. **Client-side Image Optimization**:
   - Resizes uploads to 512px maximum dimension before transmission to minimize network latency.
2. **Fast Validation & Guard**:
   - `LeafValidator` (MobileNetV3 ONNX) verifies plant imagery prior to running classification.
3. **Optimized Inference**:
   - `DiseasePredictor` (ResNet18 ONNX) calculates 38 PlantVillage class probabilities in ~40–60ms on CPU.
4. **Prediction Caching**:
   - In-memory SHA-256 LRU cache returns instant cached responses (~0.15ms) for repeat specimen scans.
5. **Knowledge Base Lookup**:
   - Catalog-backed advice (`plant_diseases_v1.json`) prevents hallucinations and delivers safe, curated advice.

---

## 3. Milestones & Progress

- [x] **Phase 1: Dataset & Baseline Models** — PlantVillage dataset exploration, custom CNN baseline, and ResNet18 transfer learning (`resnet18_plant_disease.pth`).
- [x] **Phase 2: FastAPI Backend & React Frontend** — Full application build with upload flow, readiness probes, and catalog lookups.
- [x] **Phase 3: Production Deployment** — Railway backend deployment and Vercel frontend deployment.
- [x] **Phase 4: High-Performance ONNX Optimization**:
  - Export PyTorch weights to ONNX format.
  - Implement ONNX Runtime CPU inference.
  - Add client-side image compression (`prepareUploadSpecimen`).
  - Implement SHA-256 LRU prediction cache.
  - Add sub-millisecond execution timing breakdown logs.
  - Reduce Docker container image size by ~80%.
- [ ] **Phase 5: Future Enhancements**:
  - Redis database backend for persistent cross-instance caching.
  - Dedicated leaf segmentation / object detection pre-filter.
  - Multi-crop dataset expansion beyond PlantVillage.
