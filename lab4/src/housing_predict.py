from datetime import datetime
import os

import joblib
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, field_validator
from fastapi_simple_redis_cache.NaiveCache import NaiveCache

app = FastAPI()

# Model expected at lab2/model_pipeline.pkl
MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "model_pipeline.pkl")

# Redis connection settings for local dev / future Kubernetes deployment
REDIS_URL = os.getenv("REDIS_URL", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_DB = int(os.getenv("REDIS_DB", "0"))

app.add_middleware(
    NaiveCache,
    redis_host=REDIS_URL,
    redis_port=REDIS_PORT,
    redis_db=REDIS_DB,
    redis_prefix="w255-cache-prediction",
    redis_ttl=300,
    excluded_paths=["/health", "/hello"],
)

model = None


@app.on_event("startup")
def load_model():
    """
    Best-effort eager load. In some run modes/process models this may not execute
    in the worker that serves requests, so predict() also has a lazy-load fallback.
    """
    global model
    if os.path.exists(MODEL_PATH):
        model = joblib.load(MODEL_PATH)
    else:
        model = None


class HousingRequest(BaseModel):
    # Reject extra fields (autograder requirement)
    model_config = ConfigDict(extra="forbid")

    MedInc: float
    HouseAge: float
    AveRooms: float
    AveBedrms: float
    Population: float
    AveOccup: float
    Latitude: float
    Longitude: float

    @field_validator("Latitude")
    @classmethod
    def validate_latitude(cls, v: float) -> float:
        if not (-90 <= v <= 90):
            raise ValueError("Invalid value for Latitude")
        return v

    @field_validator("Longitude")
    @classmethod
    def validate_longitude(cls, v: float) -> float:
        if not (-180 <= v <= 180):
            raise ValueError("Invalid value for Longitude")
        return v


# Required autograder model name
class House(HousingRequest):
    pass


class HousingResponse(BaseModel):
    prediction: float


# Required autograder model name
class SingleHousePrediction(HousingResponse):
    pass


class BulkHousingRequest(BaseModel):
    houses: list[House]


class BulkHousingResponse(BaseModel):
    predictions: list[float]


class ListHouses(BulkHousingRequest):
    pass


class MultiHousePrediction(BulkHousingResponse):
    pass


def _single_house_to_feature_row(house: House) -> list[float]:
    return [
        house.MedInc,
        house.HouseAge,
        house.AveRooms,
        house.AveBedrms,
        house.Population,
        house.AveOccup,
        house.Latitude,
        house.Longitude,
    ]


def _bulk_houses_to_feature_matrix(houses: list[House]) -> list[list[float]]:
    return list(map(_single_house_to_feature_row, houses))


@app.get("/health")
def health() -> dict:
    return {"time": datetime.utcnow().isoformat()}


@app.get("/hello")
def hello(name: str) -> dict:
    return {"message": f"Hello {name}"}


@app.post("/predict", response_model=SingleHousePrediction)
def predict(payload: House) -> SingleHousePrediction:
    global model

    # Robust fallback: lazy-load if startup didn't load it
    if model is None:
        if not os.path.exists(MODEL_PATH):
            raise HTTPException(status_code=503, detail="Model not loaded.")
        model = joblib.load(MODEL_PATH)

    try:
        features = [_single_house_to_feature_row(payload)]
        y_pred = model.predict(features)
        return SingleHousePrediction(prediction=float(y_pred[0]))
    except Exception:
        raise HTTPException(status_code=400, detail="Prediction failed.")


@app.post("/bulk-predict", response_model=MultiHousePrediction)
def multi_predict(payload: ListHouses) -> MultiHousePrediction:
    global model

    # Robust fallback: lazy-load if startup didn't load it
    if model is None:
        if not os.path.exists(MODEL_PATH):
            raise HTTPException(status_code=503, detail="Model not loaded.")
        model = joblib.load(MODEL_PATH)

    try:
        features = _bulk_houses_to_feature_matrix(payload.houses)
        y_pred = model.predict(features)
        return MultiHousePrediction(predictions=list(map(float, y_pred)))
    except Exception:
        raise HTTPException(status_code=400, detail="Prediction failed.")


# Required autograder symbol
sub_application_housing_predict = app