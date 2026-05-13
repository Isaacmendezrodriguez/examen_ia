# Resolucion Del Examen: Sistema De Alerta Temprana Epidemiologica AIoT

## Planteamiento

La red hospitalaria requiere modernizar su sistema de triage respiratorio. El sistema anterior, basado en reglas estaticas tipo MYCIN, no se adapta bien a nuevas variantes virales ni al volumen de datos generado por sensores IoT. La solucion propuesta usa una arquitectura hibrida: SQL Server para datos clinicos, Kafka para telemetria en tiempo real, Python para ingenieria de datos y un modelo `RandomForestClassifier` para clasificar si un paciente tiene riesgo alto de hospitalizacion en las proximas 48 horas.

## Fase 1: Ingenieria De Datos Y Pipeline De Ingesta

### Consulta SQL Maestra

La consulta consolida datos estaticos y dinamicos desde `Pacientes`, `Historial_Clinico` y `Ultimos_Sintomas`. Tambien crea la variable objetivo simulada `riesgo_alto_48h`, ya que la base no contiene una columna real de hospitalizacion.

```sql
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
FROM dbo.Pacientes p
INNER JOIN dbo.Historial_Clinico hc
    ON p.id_paciente = hc.id_paciente
INNER JOIN dbo.Ultimos_Sintomas us
    ON p.id_paciente = us.id_paciente;
```

### Estrategia De Limpieza Con Pandas

La limpieza se implementa en `src/data/clean_data.py`. Primero se eliminan duplicados y se normalizan los nombres de columnas para evitar errores por espacios, mayusculas o formatos inconsistentes. Despues se crea `spo2_missing_flag` antes de imputar, porque un valor nulo en saturacion de oxigeno puede indicar una falla de conexion del sensor IoT. Esa ausencia de senal puede tener valor predictivo y no debe perderse.

Los nulos de `oxigenacion_spo2`, `ritmo_cardiaco`, `temperatura` e `imc` se imputan con la mediana, ya que es una medida robusta ante valores extremos. Despues se validan rangos medicos: edad entre 0 y 120, SpO2 entre 50 y 100, ritmo cardiaco entre 30 y 220, temperatura entre 30 y 45, e IMC entre 10 y 80. Finalmente, `genero` se codifica con one-hot encoding y se eliminan columnas no entrenables como identificadores, fecha y codigo postal.

### Kafka Para Telemetria IoT

Kafka se configura como bus de eventos para evitar que miles de sensores escriban directamente en SQL Server. Los sensores publican en el topic `iot.raw.vitals`, particionado idealmente por `id_paciente`. Un consumidor Python valida rangos y prepara la insercion en la base. Esta separacion desacopla la recepcion de eventos del almacenamiento relacional, permite absorber picos de trafico y conserva eventos temporalmente si SQL Server esta ocupado.

Configuracion recomendada para el cluster: tres brokers para tolerancia a fallos, factor de replicacion 3, particiones segun volumen esperado, retencion de eventos de varios dias y consumidores escalables por grupo. Para el proyecto universitario se entrega una simulacion con `src/streaming/kafka_producer.py` y `src/streaming/kafka_consumer.py`.

## Fase 2: Modelado Analitico Con Random Forest

El entrenamiento productivo esta en `src/models/train_model.py`. El script carga `data/processed/dataset_limpio.csv`, separa `X` e `y`, usa `riesgo_alto_48h` como variable objetivo y divide datos con `train_test_split`, `test_size=0.20` y `random_state=42`. Cuando el tamano de clases lo permite, se usa `stratify=y`.

El modelo principal es `RandomForestClassifier`, apropiado para este caso porque maneja relaciones no lineales, mezcla variables numericas y binarias, es robusto y ofrece explicabilidad mediante importancia de variables. La optimizacion se realiza con `GridSearchCV` y `scoring="recall"`, porque en un sistema medico el error mas peligroso es el falso negativo: clasificar como bajo riesgo a un paciente que realmente necesita hospitalizacion.

Hiperparametros evaluados:

```python
param_grid = {
    "n_estimators": [50, 100, 200, 300],
    "max_depth": [4, 6, 8, 10, None],
    "min_samples_split": [2, 5, 10],
    "min_samples_leaf": [1, 2, 4],
}
```

El entrenamiento guarda:

- `models/modelo_random_forest.joblib`
- `models/features.joblib`
- `reports/metrics.json`

Las metricas calculadas son accuracy, precision, recall, f1-score, classification report y confusion matrix.

## Fase 2 XAI: Feature Importance

La explicabilidad se implementa en `src/models/explain_model.py`. El script carga el modelo entrenado y extrae `feature_importances_`. Con esto genera:

- `reports/feature_importance.csv`
- `reports/feature_importance.png`

La grafica horizontal muestra las variables mas influyentes. Esto permite explicar al equipo medico si la decision estuvo asociada con baja saturacion de oxigeno, fiebre, ritmo cardiaco elevado, edad, IMC o enfermedad pulmonar. Por esa razon, Random Forest no se presenta como una caja negra total.

## Fase 3: Arquitectura C4 Y Despliegue

El diagrama C4 Nivel 2 debe mostrar contenedores, no clases. La arquitectura recomendada es:

```mermaid
flowchart LR
    A["Sensores IoT en domicilio"] --> B["Apache Kafka<br>Topic: iot.raw.vitals"]
    B --> C["Consumidor Python<br>Validacion de telemetria"]
    C --> D["SQL Server<br>Pacientes, Historial_Clinico, Ultimos_Sintomas"]
    D --> E["Pipeline ML<br>Pandas + scikit-learn"]
    E --> F["Modelo serializado<br>modelo_random_forest.joblib"]
    F --> G["API FastAPI<br>/health y /predict"]
    D --> G
    G --> H["Dashboard medico<br>Triage y monitoreo"]
    H --> I["Medicos"]
```

La API FastAPI en `src/api/main.py` carga el modelo serializado, valida el JSON con Pydantic, alinea las columnas con `models/features.joblib` y devuelve prediccion numerica, etiqueta textual y probabilidad de riesgo alto.

Endpoints:

- `GET /health`
- `POST /predict`

Ejemplo de respuesta:

```json
{
  "prediccion": 1,
  "etiqueta": "Riesgo Alto",
  "probabilidad_riesgo_alto": 0.85
}
```

## Fase 4: Sustento Teorico Y Analisis Critico

Un sistema experto clasico como MYCIN dependia de reglas escritas manualmente por especialistas. Su principal limitacion era el cuello de botella de adquisicion del conocimiento: cada regla clinica, excepcion o nueva variante debia ser identificada, formalizada y mantenida manualmente. En un escenario epidemiologico cambiante, ese enfoque se vuelve rigido porque no aprende por si mismo de nuevos datos.

Random Forest reduce ese problema al aprender patrones directamente desde historiales clinicos y telemetria IoT. En lugar de depender solo de reglas fijas, el modelo puede reentrenarse cuando aparecen nuevos casos, cambios en las variantes respiratorias o nuevos comportamientos clinicos. Esto lo hace mas adaptable que un sistema experto puro.

Aunque una red neuronal profunda pudiera obtener 3% mas precision, mantener Random Forest sigue siendo una decision correcta para este proyecto. En triage medico no basta con maximizar una metrica: tambien es necesario explicar, auditar y justificar las decisiones. Random Forest permite usar feature importance para identificar que variables influyeron en la prediccion, como saturacion de oxigeno, fiebre, ritmo cardiaco o enfermedad pulmonar.

Desde la perspectiva de XAI y etica medica, una mejora pequena de precision no compensa necesariamente la perdida de interpretabilidad. El personal medico necesita confiar en el sistema y entender por que un paciente fue marcado como riesgo alto. Por eso, un modelo interpretable, robusto y suficientemente preciso es mas adecuado que una caja negra en esta etapa de triage.

## Evidencia De Implementacion

Comandos principales:

```powershell
python -m src.database.extract_data
python -m src.data.clean_data
python -m src.models.train_model
python -m src.models.explain_model
uvicorn src.api.main:app --reload
```

Archivos de evidencia:

- `sql/03_master_query.sql`: consulta SQL maestra.
- `src/data/clean_data.py`: limpieza e imputacion de datos.
- `src/models/train_model.py`: entrenamiento, GridSearchCV y metricas.
- `src/models/explain_model.py`: feature importance.
- `src/api/main.py`: despliegue del modelo como API.
- `src/streaming/`: simulacion Kafka.
