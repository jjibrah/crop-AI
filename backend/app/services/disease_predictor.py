from pathlib import Path
from dataclasses import dataclass

import numpy as np
import onnxruntime as ort
from PIL import Image


# ImageFolder sorts directory names alphabetically; this is the order used in training.
PLANT_VILLAGE_CLASSES = [
    "Apple___Apple_scab", "Apple___Black_rot", "Apple___Cedar_apple_rust", "Apple___healthy",
    "Blueberry___healthy", "Cherry_(including_sour)___Powdery_mildew", "Cherry_(including_sour)___healthy",
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot", "Corn_(maize)___Common_rust_",
    "Corn_(maize)___Northern_Leaf_Blight", "Corn_(maize)___healthy", "Grape___Black_rot",
    "Grape___Esca_(Black_Measles)", "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)", "Grape___healthy",
    "Orange___Haunglongbing_(Citrus_greening)", "Peach___Bacterial_spot", "Peach___healthy",
    "Pepper,_bell___Bacterial_spot", "Pepper,_bell___healthy", "Potato___Early_blight",
    "Potato___Late_blight", "Potato___healthy", "Raspberry___healthy", "Soybean___healthy",
    "Squash___Powdery_mildew", "Strawberry___Leaf_scorch", "Strawberry___healthy",
    "Tomato___Bacterial_spot", "Tomato___Early_blight", "Tomato___Late_blight", "Tomato___Leaf_Mold",
    "Tomato___Septoria_leaf_spot", "Tomato___Spider_mites Two-spotted_spider_mite",
    "Tomato___Target_Spot", "Tomato___Tomato_Yellow_Leaf_Curl_Virus", "Tomato___Tomato_mosaic_virus",
    "Tomato___healthy",
]


@dataclass(frozen=True)
class ModelPrediction:
    class_name: str
    confidence: float


class DiseasePredictor:
    def __init__(self, model_path: Path) -> None:
        try:
            self.session = ort.InferenceSession(str(model_path), providers=["CPUExecutionProvider"])
        except Exception as exc:
            raise RuntimeError(f"Unable to load disease model at {model_path}.") from exc

    def _preprocess(self, image: Image.Image) -> np.ndarray:
        rgb_img = image.convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
        arr = np.array(rgb_img, dtype=np.float32) / 255.0
        mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
        std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
        norm_arr = (arr - mean) / std
        tensor = np.transpose(norm_arr, (2, 0, 1))
        return np.expand_dims(tensor, axis=0).astype(np.float32)

    def predict(self, image: Image.Image) -> list[ModelPrediction]:
        tensor = self._preprocess(image)
        outputs = self.session.run(None, {"input": tensor})[0]
        logits = outputs[0]
        exp_logits = np.exp(logits - np.max(logits))
        probabilities = exp_logits / np.sum(exp_logits)
        
        top_k = min(3, len(PLANT_VILLAGE_CLASSES))
        top_indices = np.argsort(probabilities)[::-1][:top_k]
        
        return [
            ModelPrediction(
                class_name=PLANT_VILLAGE_CLASSES[idx],
                confidence=round(float(probabilities[idx]) * 100, 2),
            )
            for idx in top_indices
        ]
