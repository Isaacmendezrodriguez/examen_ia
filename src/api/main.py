from __future__ import annotations

from functools import lru_cache

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.config import FEATURES_PATH, MODEL_PATH


app = FastAPI(
    title="Sistema de Alerta Temprana Epidemiologica AIoT",
    version="1.0.0",
    description="API para predecir riesgo alto de hospitalizacion en 48 horas.",
)


class PredictionInput(BaseModel):
    edad: int = Field(..., ge=0, le=120)
    diabetes: int = Field(..., ge=0, le=1)
    hipertension: int = Field(..., ge=0, le=1)
    enfermedad_pulmonar: int = Field(..., ge=0, le=1)
    imc: float = Field(..., ge=10, le=80)
    dosis_vacunacion: int = Field(..., ge=0)
    oxigenacion_spo2: int = Field(..., ge=50, le=100)
    ritmo_cardiaco: int = Field(..., ge=30, le=220)
    temperatura: float = Field(..., ge=30, le=45)
    tos_persistente: int = Field(..., ge=0, le=1)
    spo2_missing_flag: int = Field(0, ge=0, le=1)
    genero_M: int = Field(0, ge=0, le=1)
    genero_Otro: int = Field(0, ge=0, le=1)


@lru_cache(maxsize=1)
def load_model_artifacts():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Modelo no encontrado: {MODEL_PATH}")
    if not FEATURES_PATH.exists():
        raise FileNotFoundError(f"Archivo de features no encontrado: {FEATURES_PATH}")

    model = joblib.load(MODEL_PATH)
    features = joblib.load(FEATURES_PATH)
    return model, features


def align_features(payload: PredictionInput, features: list[str]) -> pd.DataFrame:
    data = payload.model_dump() if hasattr(payload, "model_dump") else payload.dict()
    missing = [feature for feature in features if feature not in data]
    if missing:
        raise ValueError(f"Columnas faltantes para el modelo: {missing}")

    row = {feature: data.get(feature, 0) for feature in features}
    return pd.DataFrame([row], columns=features)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/predict")
def predict(payload: PredictionInput) -> dict[str, float | int | str]:
    try:
        model, features = load_model_artifacts()
        X = align_features(payload, features)
        prediction = int(model.predict(X)[0])

        if hasattr(model, "predict_proba") and len(getattr(model, "classes_", [])) > 1:
            proba = model.predict_proba(X)[0]
            class_index = list(model.classes_).index(1) if 1 in model.classes_ else 0
            probability = float(proba[class_index])
        else:
            probability = float(prediction)

        return {
            "prediccion": prediction,
            "etiqueta": "Riesgo Alto" if prediction == 1 else "Riesgo Bajo",
            "probabilidad_riesgo_alto": probability,
        }
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Error de prediccion: {exc}") from exc
