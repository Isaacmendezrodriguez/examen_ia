# Scripts SQL Server

Ejecutar en SQL Server Management Studio o Azure Data Studio en este orden:

```text
01_create_database.sql
02_seed_data.sql
03_master_query.sql
04_validation_checks.sql
```

`01_create_database.sql` elimina y recrea las tablas si ya existen. Usalo solo en pruebas o cuando quieras reiniciar el ambiente academico.

`03_master_query.sql` contiene la consulta maestra usada por `src.database.extract_data` para construir el dataset del modelo Random Forest.
