from __future__ import annotations

import joblib
import matplotlib.pyplot as plt
import pandas as pd

from src.config import (
    FEATURE_IMPORTANCE_CSV_PATH,
    FEATURE_IMPORTANCE_PNG_PATH,
    FEATURES_PATH,
    MODEL_PATH,
    ensure_project_directories,
)


def build_feature_importance() -> pd.DataFrame:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"No existe {MODEL_PATH}. Ejecuta primero: python -m src.models.train_model"
        )
    if not FEATURES_PATH.exists():
        raise FileNotFoundError(
            f"No existe {FEATURES_PATH}. Ejecuta primero: python -m src.models.train_model"
        )

    model = joblib.load(MODEL_PATH)
    features = joblib.load(FEATURES_PATH)

    if not hasattr(model, "feature_importances_"):
        raise AttributeError("El modelo cargado no expone feature_importances_.")

    importance = pd.DataFrame(
        {
            "variable": features,
            "importancia": model.feature_importances_,
        }
    ).sort_values("importancia", ascending=False)

    return importance


def save_feature_importance_plot(importance: pd.DataFrame, top_n: int = 15) -> None:
    top_features = importance.head(top_n).sort_values("importancia", ascending=True)

    plt.figure(figsize=(10, 6))
    plt.barh(top_features["variable"], top_features["importancia"])
    plt.title("Importancia de Caracteristicas - Random Forest")
    plt.xlabel("Importancia")
    plt.ylabel("Variables")
    plt.tight_layout()
    plt.savefig(FEATURE_IMPORTANCE_PNG_PATH, dpi=150)
    plt.close()


def main() -> None:
    ensure_project_directories()
    importance = build_feature_importance()
    importance.to_csv(FEATURE_IMPORTANCE_CSV_PATH, index=False, encoding="utf-8")
    save_feature_importance_plot(importance)

    print(f"CSV de importancias guardado: {FEATURE_IMPORTANCE_CSV_PATH}")
    print(f"Grafica de importancias guardada: {FEATURE_IMPORTANCE_PNG_PATH}")


if __name__ == "__main__":
    main()
