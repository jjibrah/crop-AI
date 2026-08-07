import logging
from io import BytesIO
from time import perf_counter
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse
from PIL import Image, UnidentifiedImageError

from app.config import settings
from app.schemas import ErrorResponse, LowConfidenceResponse, Prediction, PredictionResponse, Recommendation, TopPrediction
from app.services import DiseasePredictor, LeafValidator, PredictionCache, RecommendationService


logger = logging.getLogger(__name__)
router = APIRouter(tags=["Prediction"])
LOW_CONFIDENCE_GUIDANCE = [
    "Capture the entire leaf.", "Use natural lighting.", "Avoid blurry photos.", "Use a plain background."
]


def get_predictor(request: Request) -> DiseasePredictor:
    return request.app.state.disease_predictor


def get_leaf_validator(request: Request) -> LeafValidator:
    return request.app.state.leaf_validator


def get_recommendation_service(request: Request) -> RecommendationService:
    return request.app.state.recommendation_service


def get_prediction_cache(request: Request) -> PredictionCache:
    return request.app.state.prediction_cache


PredictorDependency = Annotated[DiseasePredictor, Depends(get_predictor)]
ValidatorDependency = Annotated[LeafValidator, Depends(get_leaf_validator)]
RecommendationDependency = Annotated[RecommendationService, Depends(get_recommendation_service)]
CacheDependency = Annotated[PredictionCache, Depends(get_prediction_cache)]


class APIError(HTTPException):
    def __init__(self, status_code: int, code: str, message: str) -> None:
        super().__init__(status_code=status_code, detail={"code": code, "message": message})


def normalize_class_name(class_name: str) -> tuple[str, str]:
    """Map PlantVillage's filesystem labels to concise UI labels."""
    crop_raw, disease_raw = class_name.split("___", maxsplit=1)
    crop_overrides = {
        "Corn_(maize)": "Corn (maize)",
        "Pepper,_bell": "Bell pepper",
        "Cherry_(including_sour)": "Cherry (including sour)",
    }
    return crop_overrides.get(crop_raw, crop_raw.replace("_", " ")), disease_raw.replace("_", " ")


def _parse_image(contents: bytes) -> Image.Image:
    try:
        image = Image.open(BytesIO(contents))
        image.verify()
        return Image.open(BytesIO(contents)).convert("RGB")
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise APIError(422, "INVALID_IMAGE", "Please upload a valid, uncorrupted image.") from exc


@router.post(
    "/predict", response_model=PredictionResponse,
    responses={413: {"model": ErrorResponse}, 415: {"model": ErrorResponse}, 422: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
)
async def predict(
    request: Request,
    predictor: PredictorDependency,
    leaf_validator: ValidatorDependency,
    recommendation_service: RecommendationDependency,
    cache: CacheDependency,
    file: UploadFile = File(...),
) -> JSONResponse:
    """Combine image validation, model output, and catalog-backed guidance."""
    t0 = perf_counter()
    request_id = request.headers.get("X-Request-ID", str(uuid4()))
    content_type = (file.content_type or "").lower()
    filename = (file.filename or "").lower()
    is_valid_type = (
        content_type in settings.allowed_image_content_types
        or content_type.startswith("image/")
        or filename.endswith((".jpg", ".jpeg", ".png", ".webp"))
    )
    if not is_valid_type:
        raise APIError(415, "UNSUPPORTED_FILE_TYPE", "Only JPG, PNG, and WebP images are supported.")
    contents = await file.read()
    if not contents:
        raise APIError(422, "INVALID_IMAGE", "The uploaded image is empty.")
    if len(contents) > settings.max_upload_bytes:
        raise APIError(413, "FILE_TOO_LARGE", f"Image exceeds the {settings.max_upload_bytes // (1024 * 1024)} MB upload limit.")

    image_hash = cache.generate_hash(contents)
    t_upload = perf_counter()
    upload_ms = round((t_upload - t0) * 1000, 2)

    cached_response = cache.get(image_hash)
    if cached_response is not None:
        total_ms = round((perf_counter() - t0) * 1000, 2)
        timing_info = {
            "upload": upload_ms, "preprocessing": 0.0, "validation": 0.0,
            "inference": 0.0, "lookup": 0.0, "total": total_ms
        }
        logger.info("prediction_completed_cached", extra={
            "request_id": request_id, "duration_ms": total_ms,
            "timing": timing_info, "cache_hit": True
        })
        return JSONResponse(content=cached_response)

    image = _parse_image(contents)
    t_prep = perf_counter()
    preprocessing_ms = round((t_prep - t_upload) * 1000, 2)

    try:
        is_plant = leaf_validator.is_plant(image)
    except Exception as exc:
        logger.exception("plant_validation_failed", extra={"request_id": request_id, "error_code": "VALIDATION_MODEL_ERROR"})
        raise APIError(500, "VALIDATION_MODEL_ERROR", "The image validation service is unavailable.") from exc

    t_val = perf_counter()
    validation_ms = round((t_val - t_prep) * 1000, 2)

    if not is_plant:
        raise APIError(422, "NOT_A_PLANT", "Please upload a clear image of a single plant leaf.")

    try:
        predictions = predictor.predict(image)
    except Exception as exc:
        logger.exception("model_inference_failed", extra={"request_id": request_id, "error_code": "INFERENCE_ERROR"})
        raise APIError(500, "INFERENCE_ERROR", "The prediction service could not analyze this image.") from exc

    t_inf = perf_counter()
    inference_ms = round((t_inf - t_val) * 1000, 2)

    best_prediction = predictions[0]

    if best_prediction.confidence < settings.confidence_threshold:
        response = LowConfidenceResponse(
            message="The model could not determine the disease reliably.",
            confidence=best_prediction.confidence, guidance=LOW_CONFIDENCE_GUIDANCE,
        )
        return JSONResponse(status_code=422, content=response.model_dump())

    crop, disease = normalize_class_name(best_prediction.class_name)
    knowledge = recommendation_service.get(best_prediction.class_name)

    t_lookup = perf_counter()
    lookup_ms = round((t_lookup - t_inf) * 1000, 2)
    total_ms = round((t_lookup - t0) * 1000, 2)

    timing_info = {
        "upload": upload_ms, "preprocessing": preprocessing_ms,
        "validation": validation_ms, "inference": inference_ms,
        "lookup": lookup_ms, "total": total_ms
    }

    logger.info("prediction_completed", extra={
        "request_id": request_id, "class_name": best_prediction.class_name,
        "confidence": best_prediction.confidence, "duration_ms": total_ms,
        "timing": timing_info, "cache_hit": False
    })

    result_payload = PredictionResponse(
        success=True,
        prediction=Prediction(
            crop=crop, disease=disease, class_name=best_prediction.class_name,
            confidence=best_prediction.confidence, model_version=settings.model_version,
            top_predictions=[TopPrediction(class_name=item.class_name, confidence=item.confidence) for item in predictions],
        ),
        recommendation=Recommendation(
            scientific_name=knowledge.get("scientific_name"), cause=knowledge["cause"],
            symptoms=knowledge["symptoms"], next_steps=knowledge["next_steps"],
            prevention=knowledge["prevention"], severity=knowledge["severity"],
            recommended_action=knowledge["recommended_action"], warning=knowledge["warning"],
        ),
        knowledge_base_version=recommendation_service.version,
    ).model_dump()

    cache.set(image_hash, result_payload)
    return JSONResponse(content=result_payload)

