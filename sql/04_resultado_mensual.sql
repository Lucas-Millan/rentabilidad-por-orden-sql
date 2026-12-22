-- Resultado de cada mes y variación contra el mes anterior.
WITH mensual AS (
    SELECT mes,
           COUNT(*)       AS ordenes,
           SUM(ingreso)   AS ingreso,
           SUM(resultado) AS resultado
    FROM rentabilidad_por_orden
    GROUP BY mes
)
SELECT mes, ordenes, ingreso, resultado,
       ROUND(100.0 * resultado / ingreso, 1) AS margen_pct,
       ROUND(100.0 * (resultado - LAG(resultado) OVER (ORDER BY mes))
             / LAG(resultado) OVER (ORDER BY mes), 1) AS variacion_pct
FROM mensual
ORDER BY mes;
