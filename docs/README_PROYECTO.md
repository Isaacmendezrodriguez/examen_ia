# Sistema de Alerta Temprana Epidemiologica AIoT

Proyecto universitario de Inteligencia Artificial para modernizar el triage y monitoreo de enfermedades respiratorias agudas. La solucion integra datos clinicos desde SQL Server, lecturas IoT de sensores y un modelo `RandomForestClassifier` para predecir si un paciente tiene riesgo alto de requerir hospitalizacion en las proximas 48 horas.

## Arquitectura General

- **SQL Server:** base relacional con `Pacientes`, `Historial_Clinico` y `Ultimos_Sintomas`.
- **Python + Pandas:** extraccion, limpieza, imputacion y preparacion del dataset.
- **scikit-learn:** entrenamiento, optimizacion y evaluacion del Random Forest.
- **Feature Importance:** explicabilidad para mostrar que variables influyen mas en la prediccion.
- **FastAPI:** API de inferencia para exponer el modelo entrenado.
- **Kafka:** bus de eventos opcional para simular telemetria IoT en tiempo real.

## Estructura Del Proyecto

```text
data/
  raw/
  processed/
docs/
models/
notebooks/
  exploracion_modelo.ipynb
reports/
sql/
src/
  config.py
  database/
    connection.py
    extract_data.py
  data/
    clean_data.py
  models/
    train_model.py
    explain_model.py
  api/
    main.py
  streaming/
    kafka_producer.py
    kafka_consumer.py
```

## Configuracion Inicial

Crear entorno virtual e instalar dependencias:

```powershell
cd C:\Users\mende\examen_de_ia
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Crear `.env` a partir de `.env.example` y ajustar los datos de conexion:

```text
SQLSERVER_HOST=localhost
SQLSERVER_PORT=1433
SQLSERVER_DATABASE=SistemaAlertaIA
SQLSERVER_USER=
SQLSERVER_PASSWORD=
SQLSERVER_DRIVER=ODBC Driver 17 for SQL Server
```

Si usas autenticacion de Windows, deja `SQLSERVER_USER` y `SQLSERVER_PASSWORD` vacios. Si usas usuario SQL Server, llena ambos valores.

## Scripts SQL Server

Los scripts de base de datos estan en `sql/` y se ejecutan en este orden:

```text
sql/01_create_database.sql
sql/02_seed_data.sql
sql/03_master_query.sql
sql/04_validation_checks.sql
```

`01_create_database.sql` recrea las tablas para pruebas. No lo ejecutes sobre una base con datos reales que necesites conservar.

## Flujo De Ejecucion

Extraer datos desde SQL Server:

```powershell
python -m src.database.extract_data
```

Limpiar dataset:

```powershell
python -m src.data.clean_data
```

Entrenar modelo Random Forest:

```powershell
python -m src.models.train_model
```

Generar explicabilidad:

```powershell
python -m src.models.explain_model
```

Ejecutar API:

```powershell
uvicorn src.api.main:app --reload
```

## Prueba De API

Health check:

```powershell
curl http://127.0.0.1:8000/health
```

Prediccion:

```powershell
curl -X POST "http://127.0.0.1:8000/predict" `
  -H "Content-Type: application/json" `
  -d '{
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
  }'
```

Respuesta esperada:

```json
{
  "prediccion": 1,
  "etiqueta": "Riesgo Alto",
  "probabilidad_riesgo_alto": 0.85
}
```

La probabilidad exacta depende del entrenamiento.

## Errores Comunes SQL Server Y pyodbc

- **Driver no encontrado:** instala `ODBC Driver 17 for SQL Server` o cambia `SQLSERVER_DRIVER` a `ODBC Driver 18 for SQL Server`.
- **Login failed:** revisa usuario, password y que SQL Server permita autenticacion mixta si usas usuario SQL.
- **Servidor no encontrado:** valida `SQLSERVER_HOST`, `SQLSERVER_PORT` y que SQL Server acepte conexiones TCP/IP.
- **Base inexistente:** confirma que `SistemaAlertaIA` exista y que las tablas ya fueron creadas.
- **Tablas no encontradas:** confirma que la conexion apunta a la base correcta.
