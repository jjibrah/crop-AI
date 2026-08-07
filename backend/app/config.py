from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv


load_dotenv(Path(__file__).resolve().parents[1] / ".env")


@dataclass(frozen=True)
class Settings:
    project_root: Path = Path(__file__).resolve().parents[1]
    max_upload_bytes: int = int(os.getenv("MAX_UPLOAD_BYTES", 10 * 1024 * 1024))
    confidence_threshold: float = float(os.getenv("CONFIDENCE_THRESHOLD", "80"))
    model_version: str = os.getenv("MODEL_VERSION", "resnet18-v1.0")
    knowledge_base_version: str = os.getenv("KNOWLEDGE_BASE_VERSION", "plant-diseases-v1")
    allowed_image_content_types: tuple[str, ...] = tuple(
        content_type.strip()
        for content_type in os.getenv("ALLOWED_IMAGE_CONTENT_TYPES", "image/jpeg,image/png,image/webp").split(",")
        if content_type.strip()
    )
    cors_origins: tuple[str, ...] = tuple(
        origin.strip().rstrip("/")
        for origin in os.getenv("CORS_ORIGINS", "https://crop-ai-sandy.vercel.app,http://localhost:5173,https://crop-ai.vercel.app").split(",")
        if origin.strip()
    )

    def __post_init__(self) -> None:
        if not 0 <= self.confidence_threshold <= 100:
            raise ValueError("CONFIDENCE_THRESHOLD must be between 0 and 100.")
        if self.max_upload_bytes <= 0:
            raise ValueError("MAX_UPLOAD_BYTES must be greater than zero.")
        if not self.allowed_image_content_types:
            raise ValueError("At least one ALLOWED_IMAGE_CONTENT_TYPE is required.")

    @property
    def disease_model_path(self) -> Path:
        return self.project_root / "model" / "plant_disease_model.onnx"

    @property
    def leaf_validator_model_path(self) -> Path:
        return self.project_root / "model" / "leaf_validator_model.onnx"

    @property
    def knowledge_base_path(self) -> Path:
        return self.project_root / "app" / "knowledge" / "plant_diseases_v1.json"

    @property
    def imagenet_categories_path(self) -> Path:
        return self.project_root / "app" / "knowledge" / "imagenet_categories.json"


settings = Settings()
