from pydantic import BaseModel, Field


class TopPrediction(BaseModel):
    class_name: str
    confidence: float = Field(ge=0, le=100)


class Prediction(BaseModel):
    crop: str
    disease: str
    class_name: str
    confidence: float = Field(ge=0, le=100)
    model_version: str
    top_predictions: list[TopPrediction] = Field(min_length=1, max_length=3)


class Recommendation(BaseModel):
    scientific_name: str | None = None
    cause: str
    symptoms: list[str]
    next_steps: list[str]
    prevention: list[str]
    severity: str
    recommended_action: str
    warning: str


class PredictionResponse(BaseModel):
    success: bool = True
    prediction: Prediction
    recommendation: Recommendation
    knowledge_base_version: str


class ErrorDetail(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    success: bool = False
    error: ErrorDetail


class LowConfidenceResponse(BaseModel):
    success: bool = False
    message: str
    confidence: float = Field(ge=0, le=100)
    guidance: list[str]
