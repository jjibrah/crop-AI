from contextlib import asynccontextmanager
import json
import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.routes import router as prediction_router
from app.routes.prediction import APIError
from app.schemas import ErrorDetail, ErrorResponse
from app.services import DiseasePredictor, LeafValidator, PredictionCache, RecommendationService


class JsonFormatter(logging.Formatter):
    """Emit operational logs without serializing request bodies or images."""

    def format(self, record: logging.LogRecord) -> str:
        payload = {"level": record.levelname, "event": record.getMessage(), "logger": record.name}
        for key in ("request_id", "status_code", "confidence", "duration_ms", "error_code", "class_name", "timing", "cache_hit"):
            value = getattr(record, key, None)
            if value is not None:
                payload[key] = value
        return json.dumps(payload)


handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
logging.basicConfig(level=logging.INFO, handlers=[handler], force=True)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("loading_inference_services")
    app.state.disease_predictor = DiseasePredictor(settings.disease_model_path)
    app.state.leaf_validator = LeafValidator(
        settings.leaf_validator_model_path, settings.imagenet_categories_path
    )
    app.state.recommendation_service = RecommendationService(
        settings.knowledge_base_path, settings.knowledge_base_version
    )
    app.state.prediction_cache = PredictionCache(max_size=500, ttl_seconds=3600)
    logger.info("application_ready", extra={"class_name": settings.model_version})
    yield


app = FastAPI(
    title="AgriVision API",
    version="1.0.0",
    description="Plant leaf validation, PlantVillage classification, and catalog-backed guidance.",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(prediction_router)


@app.exception_handler(APIError)
async def api_error_handler(_: Request, exc: APIError) -> JSONResponse:
    detail = exc.detail
    response = ErrorResponse(error=ErrorDetail(code=detail["code"], message=detail["message"]))
    logger.warning(
        "prediction_request_failed",
        extra={"error_code": detail["code"], "status_code": exc.status_code},
    )
    return JSONResponse(status_code=exc.status_code, content=response.model_dump())


@app.exception_handler(RequestValidationError)
async def validation_error_handler(_: Request, __: RequestValidationError) -> JSONResponse:
    response = ErrorResponse(error=ErrorDetail(
        code="INVALID_REQUEST", message="A valid image file is required in the 'file' form field."
    ))
    return JSONResponse(status_code=422, content=response.model_dump())


@app.get("/health", tags=["Health"])
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/ready", tags=["Health"], response_model=None)
async def ready(request: Request) -> dict[str, str]:
    required_services = ("disease_predictor", "leaf_validator", "recommendation_service")
    if not all(hasattr(request.app.state, service) for service in required_services):
        return JSONResponse(status_code=503, content={"status": "unavailable"})
    return {"status": "ready", "model_version": settings.model_version}
