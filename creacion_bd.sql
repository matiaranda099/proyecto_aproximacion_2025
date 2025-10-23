-- create_invernadero.sql
CREATE DATABASE IF NOT EXISTS invernadero CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE invernadero;

CREATE TABLE IF NOT EXISTS lecturas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    temperatura DECIMAL(6,2) NULL,
    humedad DECIMAL(6,2) NULL,
    luminosidad INT NULL,
    timestamp_unix BIGINT NULL,
    recibido_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    origen VARCHAR(100) DEFAULT NULL
);

-- Índice por timestamp para consultas rápidas
CREATE INDEX idx_timestamp ON lecturas(timestamp_unix);










-- CREATE DATABASE invernadero_db;
-- USE conexion_mqtt_db;

-- CREATE TABLE conexion_mqtt (
--   ID INT AUTO_INCREMENT PRIMARY KEY,
--   FechaDeActualizacion DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
--   EstadoActualPuerta VARCHAR(20) NOT NULL,
--   ContadorIngresos INT NOT NULL
-- );
