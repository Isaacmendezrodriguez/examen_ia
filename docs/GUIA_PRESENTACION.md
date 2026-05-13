# Guia Rapida Para Presentar El Proyecto

## Orden Recomendado En La Exposicion

1. Explicar el problema: triage respiratorio con datos clinicos e IoT.
2. Mostrar SQL Server como fuente de datos relacional.
3. Mostrar la consulta maestra y la variable `riesgo_alto_48h`.
4. Explicar limpieza con Pandas y el manejo de NaN en SpO2.
5. Explicar Random Forest y por que se optimiza recall.
6. Mostrar Feature Importance como elemento XAI.
7. Mostrar FastAPI como despliegue del modelo.
8. Explicar Kafka como bus de eventos para miles de sensores.
9. Cerrar con comparacion contra MYCIN y defensa etica de Random Forest.

## Frase Para Defender Recall

En un sistema medico de triage, un falso negativo es mas critico que un falso positivo. Si el modelo marca como bajo riesgo a un paciente que realmente necesitaba hospitalizacion, el dano potencial es mayor. Por eso se optimiza recall para la clase de riesgo alto.

## Frase Para Defender Random Forest

Random Forest ofrece un equilibrio entre desempeno e interpretabilidad. A diferencia de una red neuronal profunda, permite analizar la importancia de variables, lo que facilita la auditoria y la aceptacion clinica.

## Archivos Que Conviene Mostrar

- `sql/03_master_query.sql`
- `src/data/clean_data.py`
- `src/models/train_model.py`
- `src/models/explain_model.py`
- `src/api/main.py`
- `docs/RESOLUCION_EXAMEN.md`

## Comandos De Demostracion

```powershell
python -m src.database.extract_data
python -m src.data.clean_data
python -m src.models.train_model
python -m src.models.explain_model
uvicorn src.api.main:app --reload
```

## JSON Para Probar La API

```json
{
  "edad": 65,
  "diabetes": 1,
  "hipertension": 1,
  "enfermedad_pulmonar": 1,
  "imc": 28.5,
  "dosis_vacunacion": 2,
  "oxigenacion_spo2": 88,
  "ritmo_cardiaco": 105,
  "temperatura": 38.2,
  "tos_persistente": 1,
  "spo2_missing_flag": 0,
  "genero_M": 1,
  "genero_Otro": 0
}
```
