-- Deja una fila por orden (la última carga) y una sola forma de escribir cada provincia.
CREATE TABLE ordenes AS
WITH numeradas AS (
    SELECT *,
           ROW_NUMBER() OVER (PARTITION BY orden_id ORDER BY fecha_carga DESC) AS version
    FROM ordenes_crudas
)
SELECT orden_id,
       comprador_id,
       fecha,
       substr(fecha, 1, 7) AS mes,
       CASE lower(trim(provincia))
           WHEN 'bs as'           THEN 'Buenos Aires'
           WHEN 'buenos aires'    THEN 'Buenos Aires'
           WHEN 'caba'            THEN 'CABA'
           WHEN 'capital federal' THEN 'CABA'
           WHEN 'cordoba'         THEN 'Córdoba'
           WHEN 'santa fe'        THEN 'Santa Fe'
           WHEN 'neuquen'         THEN 'Neuquén'
           ELSE trim(provincia)
       END AS provincia,
       estado
FROM numeradas
WHERE version = 1;

CREATE UNIQUE INDEX idx_ordenes ON ordenes (orden_id);
