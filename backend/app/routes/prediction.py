from io import BytesIO

from fastapi import APIRouter, File, HTTPException, Request, UploadFile, status
from fastapi.responses import JSONResponse
from PIL import Image, UnidentifiedImageError

from app.config import settings
from app.schemas import Prediction, PredictionResponse

router = APIRouter(tags=["Prediction"])
ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png"}


@router.post("/predict", response_model=PredictionResponse)
async def predict(request: Request, file: UploadFile = File(...)) -> PredictionResponse | JSONResponse:
    """Validate a leaf image then return the crop-disease prediction."""
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail="Only JPG, JPEG, and PNG images are supported.")

    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="The uploaded file is empty.")
    if len(contents) > settings.max_upload_bytes:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail="Image exceeds the 10 MB upload limit.")

    try:
        image = Image.open(BytesIO(contents))
        image.verify()
        image = Image.open(BytesIO(contents)).convert("RGB")
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="The uploaded file is not a valid image.") from exc

    if not request.app.state.leaf_validator.is_plant(image):
        return JSONResponse(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, content={
            "success": False,
            "message": "Please upload a plant leaf image.",
        })

    disease, confidence = request.app.state.disease_predictor.predict(image)
    return PredictionResponse(prediction=Prediction(disease=disease, confidence=confidence))
