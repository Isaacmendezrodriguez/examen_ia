# Sistema de Alerta Temprana Epidemiologica AIoT

Proyecto universitario de Inteligencia Artificial para modernizar el triage y monitoreo de enfermedades respiratorias agudas. La solucion integra datos clinicos desde SQL Server, lecturas IoT de sensores y un modelo `RandomForestClassifier` para predecir si un paciente tiene riesgo alto de requerir hospitalizacion en las proximas 48 horas.

## Arquitectura General

- **SQL Server:** base relacional con `Pacientes`, `Historial_Clinico` y `Ultimos_Sintomas`.
- **Python + Pandas:** extraccion, limpieza, imputacion y preparacion del dataset.
- **scikit-learn:** entrenamiento, optimizacion y evaluacion del Random Forest.
- **Feature Importance:** explicabilidad para mostrar que variables influyen mas en la prediccion.
- **FastAPI:** API de inferencia para exponer el modelo entrenado.
- **Kafka:** bus de eventos opcional para simular telemetria IoT en tiempo real.

## Estructura

```text
data/
  raw/
  processed/
models/
notebooks/
  exploracion_modelo.ipynb
reports/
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

## Configuracion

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

## Fase 1: Extraccion Y Limpieza

Extraer datos desde SQL Server:

```powershell
python -m src.database.extract_data
```

Esto genera:

```text
data/raw/dataset_pacientes.csv
```

Limpiar dataset:

```powershell
python -m src.data.clean_data
```

Esto genera:

```text
data/processed/dataset_limpio.csv
```

La limpieza elimina duplicados, normaliza nombres de columnas, crea `spo2_missing_flag`, imputa valores nulos con mediana, valida rangos medicos y codifica `genero` con one-hot encoding. La bandera `spo2_missing_flag` conserva evidencia de fallas de conexion del sensor IoT antes de imputar la saturacion de oxigeno.

## Fase 2: Entrenamiento Random Forest

Entrenar el modelo:

```powershell
python -m src.models.train_model
```

El script:

- usa `riesgo_alto_48h` como variable objetivo;
- separa entrenamiento/prueba con `test_size=0.20` y `random_state=42`;
- usa `GridSearchCV` con `scoring="recall"`;
- prioriza recall porque un falso negativo en triage medico puede ser peligroso;
- guarda el modelo en `models/modelo_random_forest.joblib`;
- guarda las columnas usadas en `models/features.joblib`;
- guarda metricas en `reports/metrics.json`.

## Fase 2 XAI: Feature Importance

Generar explicabilidad:

```powershell
python -m src.models.explain_model
```

Salidas:

```text
reports/feature_importance.csv
reports/feature_importance.png
```

Random Forest no es una caja negra total porque permite observar la importancia relativa de las variables usadas para clasificar el riesgo.

## Fase 3: API FastAPI

Ejecutar API:

```powershell
uvicorn src.api.main:app --reload
```

Health check:

```powershell
curl http://127.0.0.1:8000/health
```

Respuesta esperada:

```json
{"status":"ok"}
```

Probar `/predict`:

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

El valor exacto de probabilidad depende del entrenamiento.

## Kafka Opcional

Productor de eventos IoT:

```powershell
python -m src.streaming.kafka_producer
```

Consumidor:

```powershell
python -m src.streaming.kafka_consumer
```

Kafka no es obligatorio para entrenar el modelo; queda como evidencia de arquitectura AIoT para ingesta en tiempo real.

## Errores Comunes SQL Server Y pyodbc

- **Driver no encontrado:** instala `ODBC Driver 17 for SQL Server` o cambia `SQLSERVER_DRIVER` a `ODBC Driver 18 for SQL Server`.
- **Login failed:** revisa usuario, password y que SQL Server permita autenticacion mixta si usas usuario SQL.
- **Servidor no encontrado:** valida `SQLSERVER_HOST`, `SQLSERVER_PORT` y que SQL Server acepte conexiones TCP/IP.
- **Trust certificate:** el proyecto agrega `TrustServerCertificate=yes` para entornos academicos locales.
- **Base inexistente:** confirma que `SistemaAlertaIA` exista y que las tablas ya fueron creadas.

## Ensayo Tecnico Breve

Un sistema experto clasico como MYCIN dependia de reglas escritas manualmente por especialistas. Su principal limitacion era el cuello de botella de adquisicion del conocimiento: cada nueva regla, excepcion o variante clinica tenia que ser capturada, formalizada y mantenida por expertos humanos. En un contexto epidemiologico cambiante, este enfoque se vuelve rigido y dificil de actualizar.

Random Forest reduce ese problema porque aprende patrones a partir de datos historicos y lecturas recientes de sensores. En lugar de depender solamente de reglas fijas, el modelo puede entrenarse nuevamente cuando existan nuevos datos clinicos, nuevas variantes o cambios en el comportamiento de los pacientes. Esto permite una solucion mas adaptable para triage respiratorio.

Aunque una red neuronal profunda pudiera obtener 3% mas precision, Random Forest sigue siendo una decision arquitectonica defendible en este proyecto. En medicina no basta con acertar: tambien es necesario justificar. Random Forest permite calcular importancia de caracteristicas, facilitando explicar si la prediccion se relaciona con baja saturacion de oxigeno, fiebre, taquicardia, edad o enfermedad pulmonar. Esa transparencia mejora la confianza del personal medico y permite auditoria.

Desde la perspectiva de IA explicable y etica medica, evitar una caja negra puede ser mas importante que una mejora marginal de precision. En triage, las decisiones afectan priorizacion, atencion y posibles hospitalizaciones. Por eso, un modelo interpretable, auditable y suficientemente preciso es mas adecuado que uno opaco con una pequena ventaja numerica.
