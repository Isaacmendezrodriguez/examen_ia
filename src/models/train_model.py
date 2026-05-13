from __future__ import annotations

import json
import warnings
from collections import Counter
from typing import Any

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import GridSearchCV, train_test_split

from src.config import (
    FEATURES_PATH,
    METRICS_PATH,
    MODEL_PATH,
    PROCESSED_DATASET_PATH,
    ensure_project_directories,
)
from src.data.clean_data import TARGET_COLUMN


RANDOM_STATE = 42


def can_stratify(y: pd.Series) -> bool:
    counts = Counter(y)
    expected_test_size = max(1, int(round(len(y) * 0.20)))
    return (
        len(counts) > 1
        and min(counts.values()) >= 2
        and expected_test_size >= len(counts)
    )


def choose_cv_folds(y_train: pd.Series, requested_folds: int = 5) -> int:
    counts = Counter(y_train)
    if len(counts) < 2:
        return 0
    return min(requested_folds, min(counts.values()))


def split_features_target(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    if TARGET_COLUMN not in df.columns:
        raise ValueError(f"No existe la columna objetivo '{TARGET_COLUMN}'.")

    y = df[TARGET_COLUMN].astype(int)
    X = df.drop(columns=[TARGET_COLUMN])
    return X, y


def train_random_forest(X_train: pd.DataFrame, y_train: pd.Series) -> RandomForestClassifier:
    param_grid = {
        "n_estimators": [50, 100, 200, 300],
        "max_depth": [4, 6, 8, 10, None],
        "min_samples_split": [2, 5, 10],
        "min_samples_leaf": [1, 2, 4],
    }

    cv_folds = choose_cv_folds(y_train)
    base_model = RandomForestClassifier(random_state=RANDOM_STATE, class_weight="balanced")

    if cv_folds < 2:
        warnings.warn(
            "El dataset tiene muy pocas muestras por clase para GridSearchCV. "
            "Se entrenara un RandomForestClassifier base.",
            RuntimeWarning,
        )
        model = RandomForestClassifier(
            n_estimators=100,
            max_depth=6,
            random_state=RANDOM_STATE,
            class_weight="balanced",
        )
        model.fit(X_train, y_train)
        return model

    grid_search = GridSearchCV(
        estimator=base_model,
        param_grid=param_grid,
        cv=cv_folds,
        scoring="recall",
        n_jobs=-1,
        error_score="raise",
    )
    grid_search.fit(X_train, y_train)
    print("Mejores parametros:", grid_search.best_params_)
    print("Mejor recall CV:", grid_search.best_score_)
    return grid_search.best_estimator_


def evaluate_model(
    model: RandomForestClassifier,
    X_test: pd.DataFrame,
    y_test: pd.Series,
) -> dict[str, Any]:
    y_pred = model.predict(X_test)

    metrics = {
        "accuracy": accuracy_score(y_test, y_pred),
        "precision": precision_score(y_test, y_pred, zero_division=0),
        "recall": recall_score(y_test, y_pred, zero_division=0),
        "f1_score": f1_score(y_test, y_pred, zero_division=0),
        "classification_report": classification_report(
            y_test,
            y_pred,
            zero_division=0,
            output_dict=True,
        ),
        "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
    }
    return metrics


def main() -> None:
    ensure_project_directories()
    if not PROCESSED_DATASET_PATH.exists():
        raise FileNotFoundError(
            f"No existe {PROCESSED_DATASET_PATH}. Ejecuta primero: python -m src.data.clean_data"
        )

    df = pd.read_csv(PROCESSED_DATASET_PATH)
    X, y = split_features_target(df)

    stratify = y if can_stratify(y) else None
    if stratify is None:
        warnings.warn(
            "No se usara stratify porque hay muy pocas muestras por clase.",
            RuntimeWarning,
        )

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=RANDOM_STATE,
        stratify=stratify,
    )

    model = train_random_forest(X_train, y_train)
    metrics = evaluate_model(model, X_test, y_test)

    joblib.dump(model, MODEL_PATH)
    joblib.dump(list(X.columns), FEATURES_PATH)

    with METRICS_PATH.open("w", encoding="utf-8") as file:
        json.dump(metrics, file, indent=2, ensure_ascii=False)

    print(f"Modelo guardado: {MODEL_PATH}")
    print(f"Features guardadas: {FEATURES_PATH}")
    print(f"Metricas guardadas: {METRICS_PATH}")
    print("Recall Riesgo Alto:", metrics["recall"])


if __name__ == "__main__":
    main()
