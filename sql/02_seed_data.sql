-- Sistema de Alerta Temprana Epidemiologica AIoT
-- Script 02: datos de prueba para SQL Server.

USE SistemaAlertaIA;
GO

INSERT INTO dbo.Pacientes (nombre, edad, genero, codigo_postal) VALUES
('Juan Perez', 65, 'M', '04510'),
('Maria Garcia', 45, 'F', '07700'),
('Roberto Ruiz', 72, 'M', '09000'),
('Elena Torres', 29, 'F', '01000');
GO

INSERT INTO dbo.Historial_Clinico
(id_paciente, diabetes, hipertension, enfermedad_pulmonar, imc, dosis_vacunacion)
VALUES
(1, 1, 1, 1, 28.5, 2),
(2, 0, 0, 0, 24.2, 3),
(3, 1, 1, 1, 31.0, 1),
(4, 0, 0, 0, 21.5, 3);
GO

INSERT INTO dbo.Ultimos_Sintomas
(id_paciente, fecha_registro, oxigenacion_spo2, ritmo_cardiaco, temperatura, tos_persistente)
VALUES
(1, GETDATE(), 88, 95, 38.2, 1),
(2, GETDATE(), 96, 75, 36.6, 0),
(3, GETDATE(), 91, 105, 37.8, 1),
(4, GETDATE(), 98, 70, 36.5, 0);
GO
