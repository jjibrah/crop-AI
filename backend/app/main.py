from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routes import router as prediction_router
from app.services import DiseasePredictor, LeafValidator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Loading AgriVision inference models")
    app.state.disease_predictor = DiseasePredictor(settings.disease_model_path)
    app.state.leaf_validator = LeafValidator()
    yield


app = FastAPI(
    title="AgriVision API",
    version="1.0.0",
    description="Plant leaf validation and PlantVillage disease classification.",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(prediction_router)


@app.get("/health", tags=["Health"])
async def health() -> dict[str, str]:
    return {"status": "ok"}
