-- Cuántos compradores vuelven y cuánto tardan en hacer la segunda compra.
WITH compras AS (
    SELECT comprador_id, fecha,
           ROW_NUMBER() OVER (PARTITION BY comprador_id ORDER BY fecha, orden_id) AS numero,
           LEAD(fecha)  OVER (PARTITION BY comprador_id ORDER BY fecha, orden_id) AS siguiente
    FROM rentabilidad_por_orden
)
SELECT COUNT(*) AS compradores,
       COUNT(siguiente) AS volvieron,
       ROUND(100.0 * COUNT(siguiente) / COUNT(*), 1) AS recompra_pct,
       ROUND(AVG(julianday(siguiente) - julianday(fecha))) AS dias_promedio
FROM compras
WHERE numero = 1;
