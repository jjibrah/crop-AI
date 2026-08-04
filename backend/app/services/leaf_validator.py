from PIL import Image
import torch
from torchvision import models, transforms


PLANT_KEYWORDS = (
    "leaf", "plant", "flower", "tree", "vegetable", "fruit", "corn", "potato", "tomato",
    "cabbage", "broccoli", "cauliflower", "pepper", "bell", "lettuce", "green",
)


class LeafValidator:
    """Uses ImageNet classification as a lightweight plant-content guard."""

    def __init__(self) -> None:
        weights = models.MobileNet_V3_Small_Weights.DEFAULT
        try:
            self.model = models.mobilenet_v3_small(weights=weights).eval()
        except Exception as exc:
            raise RuntimeError("Unable to load the leaf validation model.") from exc
        self.categories = weights.meta["categories"]
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)), transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ])

    @torch.inference_mode()
    def is_plant(self, image: Image.Image) -> bool:
        tensor = self.transform(image.convert("RGB")).unsqueeze(0)
        index = self.model(tensor).argmax(dim=1).item()
        label = self.categories[index].lower()
        return any(keyword in label for keyword in PLANT_KEYWORDS)
