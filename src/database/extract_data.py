from __future__ import annotations

import pandas as pd

from src.config import RAW_DATASET_PATH, ensure_project_directories
from src.database.connection import create_sqlserver_engine


MASTER_QUERY = """
SELECT
    p.id_paciente,
    p.edad,
    p.genero,
    p.codigo_postal,
    hc.diabetes,
    hc.hipertension,
    hc.enfermedad_pulmonar,
    hc.imc,
    hc.dosis_vacunacion,
    us.fecha_registro,
    us.oxigenacion_spo2,
    us.ritmo_cardiaco,
    us.temperatura,
    us.tos_persistente,
    CASE
        WHEN us.oxigenacion_spo2 < 92
             OR us.ritmo_cardiaco > 100
             OR us.temperatura >= 38.0
             OR hc.enfermedad_pulmonar = 1
        THEN 1
        ELSE 0
    END AS riesgo_alto_48h
FROM Pacientes p
INNER JOIN Historial_Clinico hc
    ON p.id_paciente = hc.id_paciente
INNER JOIN Ultimos_Sintomas us
    ON p.id_paciente = us.id_paciente;
"""


def extract_dataset() -> pd.DataFrame:
    engine = create_sqlserver_engine()
    with engine.connect() as connection:
        return pd.read_sql(MASTER_QUERY, connection)


def main() -> None:
    ensure_project_directories()
    dataset = extract_dataset()
    dataset.to_csv(RAW_DATASET_PATH, index=False, encoding="utf-8")
    print(f"Dataset extraido: {RAW_DATASET_PATH}")
    print(f"Filas: {len(dataset)} | Columnas: {len(dataset.columns)}")


if __name__ == "__main__":
    main()
