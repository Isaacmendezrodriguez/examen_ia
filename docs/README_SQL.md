# Scripts SQL Server

Los scripts de SQL Server estan en la carpeta `sql/` y permiten recrear el ambiente academico, insertar datos de prueba, ejecutar la consulta maestra y validar resultados.

## Orden De Ejecucion

Ejecutar en SQL Server Management Studio o Azure Data Studio:

```text
01_create_database.sql
02_seed_data.sql
03_master_query.sql
04_validation_checks.sql
```

## Descripcion De Scripts

- `01_create_database.sql`: crea la base `SistemaAlertaIA` si no existe y recrea las tablas `Pacientes`, `Historial_Clinico` y `Ultimos_Sintomas`.
- `02_seed_data.sql`: inserta cuatro pacientes de prueba con historial clinico y lecturas de sintomas/telemetria.
- `03_master_query.sql`: consolida las variables requeridas por el examen y genera `riesgo_alto_48h`.
- `04_validation_checks.sql`: valida conteos y muestra una clasificacion de referencia por paciente.

## Precaucion

`01_create_database.sql` elimina las tablas si ya existen. Usalo para pruebas o reinicio del ambiente, no sobre una base con datos reales que debas conservar.

## Consulta Maestra

La consulta maestra une:

- `Pacientes`
- `Historial_Clinico`
- `Ultimos_Sintomas`

Y crea la variable objetivo simulada:

```sql
CASE
    WHEN us.oxigenacion_spo2 < 92
         OR us.ritmo_cardiaco > 100
         OR us.temperatura >= 38.0
         OR hc.enfermedad_pulmonar = 1
    THEN 1
    ELSE 0
END AS riesgo_alto_48h
```
