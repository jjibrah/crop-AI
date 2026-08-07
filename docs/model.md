# Model & ONNX Optimization

This document explains how the CropAI models were trained, evaluated, and optimized into ONNX format for production CPU inference.

## Overview

The model pipeline combines offline PyTorch training with ONNX Runtime production deployment:

1. `01_data_loading.ipynb` — PlantVillage dataset inspection and PyTorch DataLoader pipeline.
2. `02_model_training.ipynb` — Baseline CNN training.
3. `03_inference.ipynb` — Offline PyTorch prediction checks.
4. `04_model_evaluation.ipynb` — Evaluation metrics and confusion matrix.
5. `05_transfer_learning_resnet18.ipynb` — ResNet18 transfer learning training for 38 PlantVillage classes (`resnet18_plant_disease.pth`).
6. `06_leaf_validation.ipynb` — MobileNetV3 ImageNet plant-content guard evaluation.
7. `backend/scripts/export_models_to_onnx.py` — Production converter exporting PyTorch models to ONNX format.

## Production ONNX Export

To eliminate PyTorch's ~1.5 GB runtime dependency and accelerate CPU prediction speed by 4x–7x, models are exported to ONNX format:

```bash
python backend/scripts/export_models_to_onnx.py
```

### Exported Artifacts

- **`backend/model/plant_disease_model.onnx`** (44.7 MB):
  - ResNet18 classification backbone for 38 PlantVillage disease classes.
  - Input shape: `(1, 3, 224, 224)` (float32).
  - Dynamic batch dimension enabled.
- **`backend/model/leaf_validator_model.onnx`** (10.1 MB):
  - MobileNetV3 Small ImageNet model used as a plant-content guard.
  - Input shape: `(1, 3, 224, 224)` (float32).
  - Category mapping: [`backend/app/knowledge/imagenet_categories.json`](file:///c:/Users/ibrab/Desktop/projects/crop-AI/backend/app/knowledge/imagenet_categories.json).

## Why ONNX Runtime?

1. **Latency Reduction**: Uncached prediction latency dropped from ~800–1400ms down to **~90–200ms**.
2. **Container Size Reduction**: Eliminates PyTorch (~120MB+ wheel) and Torchvision (~4MB+ wheel + CUDA dependencies), reducing container image size by ~80% (~1.5GB -> ~300MB).
3. **Memory Savings**: ONNX Runtime C++ execution engine drastically reduces RAM consumption on CPU-bound servers (e.g. Railway).
