import pandas as pd

def limpiar_dataset(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Eliminar duplicados
    df = df.drop_duplicates()

    # Crear bandera de pérdida de señal del sensor
    df["spo2_missing_flag"] = df["oxigenacion_spo2"].isna().astype(int)

    # Imputar oxigenación faltante con la mediana
    df["oxigenacion_spo2"] = df["oxigenacion_spo2"].fillna(
        df["oxigenacion_spo2"].median()
    )

    # Imputar ritmo cardiaco
    df["ritmo_cardiaco"] = df["ritmo_cardiaco"].fillna(
        df["ritmo_cardiaco"].median()
    )

    # Imputar temperatura
    df["temperatura"] = df["temperatura"].fillna(
        df["temperatura"].median()
    )

    # Imputar IMC
    df["imc"] = df["imc"].fillna(
        df["imc"].median()
    )

    # Validación de rangos médicos
    df = df[(df["edad"] >= 0) & (df["edad"] <= 120)]
    df = df[(df["oxigenacion_spo2"] >= 50) & (df["oxigenacion_spo2"] <= 100)]
    df = df[(df["ritmo_cardiaco"] >= 30) & (df["ritmo_cardiaco"] <= 220)]
    df = df[(df["temperatura"] >= 30) & (df["temperatura"] <= 45)]

    # Codificar variable categórica genero
    df = pd.get_dummies(df, columns=["genero"], drop_first=True)

    return df