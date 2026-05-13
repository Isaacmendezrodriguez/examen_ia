-- Sistema de Alerta Temprana Epidemiologica AIoT
-- Script 04: validaciones rapidas de tablas y conteos.

USE SistemaAlertaIA;
GO

SELECT 'Pacientes' AS tabla, COUNT(*) AS total FROM dbo.Pacientes
UNION ALL
SELECT 'Historial_Clinico' AS tabla, COUNT(*) AS total FROM dbo.Historial_Clinico
UNION ALL
SELECT 'Ultimos_Sintomas' AS tabla, COUNT(*) AS total FROM dbo.Ultimos_Sintomas;
GO

SELECT
    p.id_paciente,
    p.nombre,
    p.edad,
    us.oxigenacion_spo2,
    us.ritmo_cardiaco,
    us.temperatura,
    CASE
        WHEN us.oxigenacion_spo2 < 92
             OR us.ritmo_cardiaco > 100
             OR us.temperatura >= 38.0
             OR hc.enfermedad_pulmonar = 1
        THEN 'Riesgo Alto'
        ELSE 'Riesgo Bajo'
    END AS clasificacion_referencia
FROM dbo.Pacientes p
INNER JOIN dbo.Historial_Clinico hc
    ON p.id_paciente = hc.id_paciente
INNER JOIN dbo.Ultimos_Sintomas us
    ON p.id_paciente = us.id_paciente;
GO
