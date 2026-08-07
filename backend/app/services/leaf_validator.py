import json
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image


PLANT_KEYWORDS = (
    "leaf", "plant", "flower", "tree", "vegetable", "fruit", "corn", "potato", "tomato",
    "cabbage", "broccoli", "cauliflower", "pepper", "bell", "lettuce", "green",
)


class LeafValidator:
    """Uses ImageNet classification as a lightweight plant-content guard."""

    def __init__(self, model_path: Path, categories_path: Path) -> None:
        try:
            self.session = ort.InferenceSession(str(model_path), providers=["CPUExecutionProvider"])
            self.categories = json.loads(categories_path.read_text(encoding="utf-8"))
        except Exception as exc:
            raise RuntimeError("Unable to load the leaf validation model.") from exc

    def _preprocess(self, image: Image.Image) -> np.ndarray:
        rgb_img = image.convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
        arr = np.array(rgb_img, dtype=np.float32) / 255.0
        mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
        std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
        norm_arr = (arr - mean) / std
        tensor = np.transpose(norm_arr, (2, 0, 1))
        return np.expand_dims(tensor, axis=0).astype(np.float32)

    def is_plant(self, image: Image.Image) -> bool:
        tensor = self._preprocess(image)
        outputs = self.session.run(None, {"input": tensor})[0]
        index = int(np.argmax(outputs[0]))
        label = self.categories[index].lower()
        return any(keyword in label for keyword in PLANT_KEYWORDS)

