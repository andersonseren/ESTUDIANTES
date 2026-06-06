-- Crear la base de datos
CREATE DATABASE estudiantes_db;

-- Conectar a la base de datos
\c estudiantes_db;

-- Crear la tabla de estudiantes
CREATE TABLE IF NOT EXISTS estudiantes (
    id SERIAL PRIMARY KEY,
    documento VARCHAR(20) UNIQUE NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    correo VARCHAR(100) NOT NULL,
    programa VARCHAR(100) NOT NULL,
    ficha VARCHAR(20) NOT NULL
);

-- Crear índices para mejorar el rendimiento
CREATE INDEX IF NOT EXISTS idx_documento ON estudiantes(documento);
CREATE INDEX IF NOT EXISTS idx_nombre ON estudiantes(nombre);

-- Mostrar mensaje de éxito
SELECT 'Base de datos y tabla creadas exitosamente' AS mensaje;