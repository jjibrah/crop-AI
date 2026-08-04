from pydantic import BaseModel, Field


class Prediction(BaseModel):
    disease: str
    confidence: float = Field(ge=0, le=100, examples=[99.54])


class PredictionResponse(BaseModel):
    success: bool = True
    prediction: Prediction
