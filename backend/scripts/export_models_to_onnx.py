import os
from pathlib import Path
import torch
from torch import nn
from torchvision import models

def export_disease_model(model_path: Path, output_path: Path):
    print(f"Loading disease PyTorch model from {model_path}...")
    num_classes = 38
    model = models.resnet18(weights=None)
    model.fc = nn.Linear(model.fc.in_features, num_classes)
    state_dict = torch.load(model_path, map_location="cpu", weights_only=True)
    model.load_state_dict(state_dict)
    model.eval()

    dummy_input = torch.randn(1, 3, 224, 224)
    print(f"Exporting disease model to {output_path}...")
    try:
        torch.onnx.export(
            model,
            dummy_input,
            str(output_path),
            input_names=["input"],
            output_names=["output"],
            dynamic_axes={"input": {0: "batch_size"}, "output": {0: "batch_size"}},
            opset_version=14,
            dynamo=False,
        )
    except TypeError:
        torch.onnx.export(
            model,
            dummy_input,
            str(output_path),
            input_names=["input"],
            output_names=["output"],
            dynamic_axes={"input": {0: "batch_size"}, "output": {0: "batch_size"}},
            opset_version=14,
        )
    print("Exported plant_disease_model.onnx successfully.")

def export_leaf_validator_model(output_path: Path):
    print("Loading MobileNetV3 leaf validator model...")
    weights = models.MobileNet_V3_Small_Weights.DEFAULT
    model = models.mobilenet_v3_small(weights=weights).eval()

    dummy_input = torch.randn(1, 3, 224, 224)
    print(f"Exporting leaf validator model to {output_path}...")
    try:
        torch.onnx.export(
            model,
            dummy_input,
            str(output_path),
            input_names=["input"],
            output_names=["output"],
            dynamic_axes={"input": {0: "batch_size"}, "output": {0: "batch_size"}},
            opset_version=14,
            dynamo=False,
        )
    except TypeError:
        torch.onnx.export(
            model,
            dummy_input,
            str(output_path),
            input_names=["input"],
            output_names=["output"],
            dynamic_axes={"input": {0: "batch_size"}, "output": {0: "batch_size"}},
            opset_version=14,
        )
    print("Exported leaf_validator_model.onnx successfully.")

def main():
    base_dir = Path(__file__).resolve().parent.parent
    model_dir = base_dir / "model"
    disease_pth = model_dir / "resnet18_plant_disease.pth"
    disease_onnx = model_dir / "plant_disease_model.onnx"
    validator_onnx = model_dir / "leaf_validator_model.onnx"

    export_disease_model(disease_pth, disease_onnx)
    export_leaf_validator_model(validator_onnx)
    print("All models exported successfully!")

if __name__ == "__main__":
    main()
