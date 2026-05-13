-- Sistema de Alerta Temprana Epidemiologica AIoT
-- Script 01: creacion de base de datos y tablas para SQL Server.

IF DB_ID('SistemaAlertaIA') IS NULL
BEGIN
    CREATE DATABASE SistemaAlertaIA;
END;
GO

USE SistemaAlertaIA;
GO

IF OBJECT_ID('dbo.Ultimos_Sintomas', 'U') IS NOT NULL
    DROP TABLE dbo.Ultimos_Sintomas;

IF OBJECT_ID('dbo.Historial_Clinico', 'U') IS NOT NULL
    DROP TABLE dbo.Historial_Clinico;

IF OBJECT_ID('dbo.Pacientes', 'U') IS NOT NULL
    DROP TABLE dbo.Pacientes;
GO

CREATE TABLE dbo.Pacientes (
    id_paciente INT IDENTITY(1,1) PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    edad INT NOT NULL,
    genero VARCHAR(10) NOT NULL,
    codigo_postal VARCHAR(5),

    CONSTRAINT CK_Pacientes_Genero
        CHECK (genero IN ('M', 'F', 'Otro')),

    CONSTRAINT CK_Pacientes_Edad
        CHECK (edad >= 0 AND edad <= 120)
);
GO

CREATE TABLE dbo.Historial_Clinico (
    id_historial INT IDENTITY(1,1) PRIMARY KEY,
    id_paciente INT NOT NULL,
    diabetes BIT DEFAULT 0,
    hipertension BIT DEFAULT 0,
    enfermedad_pulmonar BIT DEFAULT 0,
    imc DECIMAL(5,2),
    dosis_vacunacion INT DEFAULT 0,

    CONSTRAINT FK_Historial_Pacientes
        FOREIGN KEY (id_paciente) REFERENCES dbo.Pacientes(id_paciente)
);
GO

CREATE TABLE dbo.Ultimos_Sintomas (
    id_registro INT IDENTITY(1,1) PRIMARY KEY,
    id_paciente INT NOT NULL,
    fecha_registro DATETIME DEFAULT GETDATE(),
    oxigenacion_spo2 INT,
    ritmo_cardiaco INT,
    temperatura DECIMAL(4,1),
    tos_persistente BIT DEFAULT 0,

    CONSTRAINT FK_Sintomas_Pacientes
        FOREIGN KEY (id_paciente) REFERENCES dbo.Pacientes(id_paciente)
);
GO
