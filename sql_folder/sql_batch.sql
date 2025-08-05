-- =========================================
-- ESQUEMA DE BASE DE DATOS IMDb Scraper
-- =========================================
DROP DATABASE IF EXISTS imdb;
CREATE DATABASE imdb CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE imdb;

-- =========================================
-- 1️⃣ Tablas principales
-- =========================================

CREATE TABLE IF NOT EXISTS peliculas(
    id INT AUTO_INCREMENT PRIMARY KEY,
    titulo VARCHAR(255) NOT NULL,
    anio INT,
    calificacion FLOAT,
    duracion INT,
    metascore INT,
    UNIQUE KEY uk_pelicula (titulo, anio)
);

CREATE TABLE IF NOT EXISTS actores(
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(255) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS peliculas_actores(
    pelicula_id INT NOT NULL,
    actor_id INT NOT NULL,
    PRIMARY KEY(pelicula_id, actor_id),
    FOREIGN KEY(pelicula_id) REFERENCES peliculas(id),
    FOREIGN KEY(actor_id) REFERENCES actores(id)
);

-- =========================================
-- 2️⃣ Índices recomendados
-- =========================================

-- Para consultas por año y década
CREATE INDEX idx_peliculas_anio ON peliculas(anio);

-- Para consultas por rating
CREATE INDEX idx_peliculas_calificacion ON peliculas(calificacion);

-- Para relaciones N:N ya tenemos la PK compuesta

-- =========================================
-- 3️⃣ Vista de películas con actores
-- =========================================

CREATE OR REPLACE VIEW vista_peliculas_actores AS
SELECT 
    p.id AS pelicula_id,
    p.titulo,
    p.anio,
    p.calificacion,
    a.id AS actor_id,
    a.nombre AS actor
FROM peliculas p
JOIN peliculas_actores pa ON p.id = pa.pelicula_id
JOIN actores a ON pa.actor_id = a.id;

-- =========================================
-- 4️⃣ Consultas avanzadas
-- =========================================

-- 4.1: Top 5 películas más largas por década
WITH ranked AS (
    SELECT 
        *,
        FLOOR(anio/10)*10 AS decada,
        ROW_NUMBER() OVER (
            PARTITION BY FLOOR(anio/10)*10 
            ORDER BY duracion DESC
        ) AS rnk
    FROM peliculas
    WHERE duracion IS NOT NULL
)
SELECT decada, titulo, duracion
FROM ranked
WHERE rnk <= 5
ORDER BY decada, duracion DESC;

-- 4.2: Desviación estándar de calificaciones por año
SELECT 
    anio,
    COUNT(*) AS total,
    AVG(calificacion) AS promedio,
    STDDEV_POP(calificacion) AS desviacion
FROM peliculas
WHERE calificacion IS NOT NULL
GROUP BY anio
ORDER BY anio;

-- 4.3: Películas con >20% diferencia entre IMDB y Metascore normalizado
SELECT 
    titulo,
    anio,
    calificacion AS imdb,
    metascore/10 AS metascore_normalizado,
    ABS(calificacion - metascore/10) / calificacion * 100 AS diferencia_pct
FROM peliculas
WHERE metascore IS NOT NULL
  AND calificacion IS NOT NULL
  AND ABS(calificacion - metascore/10) / calificacion > 0.2
ORDER BY diferencia_pct DESC;

-- =========================================
-- 5️⃣ Procedimiento almacenado para carga incremental
-- =========================================
DELIMITER $$

CREATE PROCEDURE sp_insert_movie(
    IN p_titulo VARCHAR(255),
    IN p_anio INT,
    IN p_calificacion FLOAT,
    IN p_duracion INT,
    IN p_metascore INT
)
BEGIN
    DECLARE v_movie_id INT;

    -- Buscar si ya existe
    SELECT id INTO v_movie_id
    FROM peliculas
    WHERE titulo = p_titulo AND anio = p_anio
    LIMIT 1;

    -- Insertar si no existe
    IF v_movie_id IS NULL THEN
        INSERT INTO peliculas(titulo, anio, calificacion, duracion, metascore)
        VALUES (p_titulo, p_anio, p_calificacion, p_duracion, p_metascore);
        SET v_movie_id = LAST_INSERT_ID();
    END IF;

    SELECT v_movie_id AS movie_id;
END $$

DELIMITER ;

-- =========================================
-- Script listo
-- =========================================
-- Para probar la vista:
-- SELECT * FROM vista_peliculas_actores WHERE actor LIKE '%Tom Hanks%';
