"""
FastAPI — Anomaly Detection Service
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
import mlflow.pyfunc
import numpy as np
import logging

logger = logging.getLogger(__name__)
model = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global model
    logger.info("Loading model from MLflow registry...")
    model = mlflow.pyfunc.load_model("models:/anomaly-detector/Production")
    logger.info("Model loaded successfully.")
    yield
    logger.info("Shutting down...")


app = FastAPI(
    title="Anomaly Detection API",
    description="Détection d'anomalies en batch via MLflow + Scikit-learn",
    version="1.0.0",
    lifespan=lifespan,
)


# ── SCHEMAS ───────────────────────────────────────────────────────

class PredictRequest(BaseModel):
    entity_id: str = Field(..., example="entity_42")
    features: list[float] = Field(..., min_length=1, example=[0.1, 0.5, 1.2, 3.3])


class PredictResponse(BaseModel):
    entity_id: str
    anomaly_score: float
    is_anomaly: bool
    threshold: float = 0.75


class BatchRequest(BaseModel):
    records: list[PredictRequest]


class BatchResponse(BaseModel):
    total: int
    anomalies: int
    results: list[PredictResponse]


# ── ENDPOINTS ─────────────────────────────────────────────────────

@app.get("/health")
async def health():
    return {"status": "ok", "model_loaded": model is not None}


@app.post("/predict", response_model=PredictResponse)
async def predict(req: PredictRequest, bg: BackgroundTasks):
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    X = np.array(req.features).reshape(1, -1)
    raw_score = float(model.predict(X)[0])
    # Isolation Forest : -1 = anomalie, 1 = normal → on normalise
    anomaly_score = round((1 - raw_score) / 2, 4)

    bg.add_task(log_prediction, req.entity_id, anomaly_score)

    return PredictResponse(
        entity_id=req.entity_id,
        anomaly_score=anomaly_score,
        is_anomaly=anomaly_score > 0.75,
    )


@app.post("/predict/batch", response_model=BatchResponse)
async def predict_batch(req: BatchRequest):
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    results = []
    for record in req.records:
        X = np.array(record.features).reshape(1, -1)
        raw_score = float(model.predict(X)[0])
        anomaly_score = round((1 - raw_score) / 2, 4)
        results.append(PredictResponse(
            entity_id=record.entity_id,
            anomaly_score=anomaly_score,
            is_anomaly=anomaly_score > 0.75,
        ))

    anomaly_count = sum(1 for r in results if r.is_anomaly)
    return BatchResponse(total=len(results), anomalies=anomaly_count, results=results)


# ── HELPERS ───────────────────────────────────────────────────────

async def log_prediction(entity_id: str, score: float):
    logger.info(f"Prediction logged — entity={entity_id} score={score}")
