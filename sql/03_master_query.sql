-- Sistema de Alerta Temprana Epidemiologica AIoT
-- Script 03: consulta maestra para consolidar variables del modelo.

USE SistemaAlertaIA;
GO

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
GO
