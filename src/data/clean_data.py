from __future__ import annotations

import pandas as pd

from src.config import PROCESSED_DATASET_PATH, RAW_DATASET_PATH, ensure_project_directories


TARGET_COLUMN = "riesgo_alto_48h"


def normalize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("-", "_", regex=False)
    )
    return df


def impute_with_median(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    df = df.copy()
    for column in columns:
        if column in df.columns:
            median_value = df[column].median()
            if pd.isna(median_value):
                median_value = 0
            df[column] = df[column].fillna(median_value)
    return df


def clean_dataset(df: pd.DataFrame) -> pd.DataFrame:
    df = normalize_column_names(df)
    df = df.drop_duplicates()

    # Los NaN en SpO2 pueden representar perdida de senal del sensor IoT.
    # Antes de imputar, conservamos esa evidencia en una bandera binaria para
    # que el modelo pueda aprender si la ausencia de telemetria tambien aporta riesgo.
    df["spo2_missing_flag"] = df["oxigenacion_spo2"].isna().astype(int)

    numeric_columns = [
        "edad",
        "diabetes",
        "hipertension",
        "enfermedad_pulmonar",
        "imc",
        "dosis_vacunacion",
        "oxigenacion_spo2",
        "ritmo_cardiaco",
        "temperatura",
        "tos_persistente",
        TARGET_COLUMN,
    ]
    for column in numeric_columns:
        if column in df.columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")

    df = impute_with_median(
        df,
        ["oxigenacion_spo2", "ritmo_cardiaco", "temperatura", "imc"],
    )

    df = df[df["edad"].between(0, 120)]
    df = df[df["oxigenacion_spo2"].between(50, 100)]
    df = df[df["ritmo_cardiaco"].between(30, 220)]
    df = df[df["temperatura"].between(30, 45)]
    df = df[df["imc"].between(10, 80)]

    columns_to_drop = [
        "id_paciente",
        "id_historial",
        "id_registro",
        "nombre",
        "fecha_registro",
        "codigo_postal",
    ]
    df = df.drop(columns=[column for column in columns_to_drop if column in df.columns])

    if "genero" in df.columns:
        df = pd.get_dummies(df, columns=["genero"], drop_first=True, dtype=int)

    if TARGET_COLUMN not in df.columns:
        raise ValueError(f"No existe la variable objetivo '{TARGET_COLUMN}'.")

    df[TARGET_COLUMN] = df[TARGET_COLUMN].astype(int)
    return df


def main() -> None:
    ensure_project_directories()
    if not RAW_DATASET_PATH.exists():
        raise FileNotFoundError(
            f"No existe {RAW_DATASET_PATH}. Ejecuta primero: python -m src.database.extract_data"
        )

    raw_dataset = pd.read_csv(RAW_DATASET_PATH)
    clean = clean_dataset(raw_dataset)
    clean.to_csv(PROCESSED_DATASET_PATH, index=False, encoding="utf-8")
    print(f"Dataset limpio guardado: {PROCESSED_DATASET_PATH}")
    print(f"Filas: {len(clean)} | Columnas: {len(clean.columns)}")


if __name__ == "__main__":
    main()
