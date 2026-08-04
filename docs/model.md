# Model

This document explains how the notebooks in `notebooka/` build up the CropAI model pipeline from data loading to inference, evaluation, and validation.

## Overview

The model workflow is divided into six notebooks:

1. `01_data_loading.ipynb` — inspect the PlantVillage dataset and confirm the data pipeline.
2. `02_model_training.ipynb` — train a simple CNN on PlantVillage images and save the weights.
3. `03_inference.ipynb` — load the trained model and run a prediction on a sample image.
4. `04_model_evaluation.ipynb` — evaluate the saved model using train/validation splitting and metrics.
5. `05_transfer_learning_resnet18.ipynb` — train a ResNet18 transfer learning model and save the production weights.
6. `06_leaf_validation.ipynb` — validate whether uploaded photos appear plant-related using ImageNet labels.

## Notebook summaries

### `01_data_loading.ipynb`

- Loads the PlantVillage dataset with `torchvision.datasets.ImageFolder`.
- Applies a basic `Resize((224, 224))` and `ToTensor()` transform.
- Builds a `DataLoader` for batching and shuffling.
- Displays sample images and labels to confirm class names and image shape.
- This notebook is the first sanity check that the dataset structure and preprocessing are correct.

### `02_model_training.ipynb`

- Defines a simple convolutional neural network (`SimpleCNN`) with two convolutional layers and two fully connected layers.
- Trains on the PlantVillage dataset using cross-entropy loss and Adam.
- Prints training progress and per-epoch accuracy on the training data.
- Saves the trained model state to `../backend/model/plant_disease_model.pth`.
- This notebook demonstrates the initial end-to-end training loop and verifies that a model can learn from the dataset.

### `03_inference.ipynb`

- Recreates the same `SimpleCNN` architecture used during training.
- Loads saved weights from `../backend/model/plant_disease_model.pth`.
- Defines a prediction function that preprocesses an image, runs the model, and prints the top predicted class and confidence.
- Visualizes the input image and confirms the inference path.
- This notebook is the first verification that the saved model can perform offline prediction.

### `04_model_evaluation.ipynb`

- Loads the PlantVillage dataset and splits it into training and validation subsets.
- Reuses the `SimpleCNN` architecture and loads the saved model.
- Computes validation accuracy, precision, recall, and F1 score.
- Generates a confusion matrix and a simple accuracy plot.
- This notebook provides quantitative assessment of model performance and helps identify class-level weaknesses.

### `05_transfer_learning_resnet18.ipynb`

- Switches from the small custom CNN to a pretrained `resnet18` backbone.
- Loads ImageNet weights with `weights="DEFAULT"` and replaces the final fully connected layer with `len(classes)` outputs.
- Applies normalized transforms matching ResNet18 expectations.
- Trains the model using a train/validation split and saves the optimized weights to `../backend/model/resnet18_plant_disease.pth`.
- This notebook is the core production model training path: it produces the actual ResNet18 weights used by the backend service.

### `06_leaf_validation.ipynb`

- Loads a pretrained `mobilenet_v3_small` model with ImageNet weights.
- Downloads ImageNet class labels and defines the same preprocessing used by the validator service.
- Classifies a sample image and checks whether the top label contains plant-related keywords.
- Includes a simple threshold-based heuristic to reject low-confidence non-plant predictions.
- This notebook documents the plant-content validation approach used before disease inference.

## How the notebooks relate to the backend

- `05_transfer_learning_resnet18.ipynb` produces `backend/model/resnet18_plant_disease.pth`, which is the actual disease model loaded by `backend/app/services/disease_predictor.py`.
- `06_leaf_validation.ipynb` mirrors the logic in `backend/app/services/leaf_validator.py`, showing how MobileNetV3 is used as a lightweight plant guard.
- The earlier notebooks (`01`–`04`) establish the data pipeline, training sanity checks, inference mechanics, and evaluation metrics that led to the final ResNet18 approach.

## Main idea

The notebook sequence builds from raw dataset inspection to a production-ready model in stages:

- Start by confirming the dataset and preprocessing.
- Train and validate a simple baseline model.
- Verify inference and metrics.
- Upgrade to transfer learning with ResNet18 for a stronger production model.
- Add a separate leaf/plant validation step using ImageNet labels.

## Limitations and future work

- The notebooks do not include a dedicated dataset split for a separate held-out test set.
- The plant validation step is heuristic and not a full object detection or leaf segmentation model.
- The current model expects mostly clear leaf images; it is not tuned for arbitrary background scenes or non-PlantVillage varieties.
- These notebooks are intended to document the model-building steps rather than serve as a final production training workflow.
