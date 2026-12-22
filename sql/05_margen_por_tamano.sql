-- ¿Las órdenes más grandes dejan más margen? El envío gratis empieza en $33.000.
SELECT franja,
       COUNT(*) AS ordenes,
       ROUND(AVG(resultado)) AS resultado_promedio,
       ROUND(100.0 * SUM(resultado) / SUM(ingreso), 1) AS margen_pct,
       ROUND(100.0 * SUM(envio) / SUM(ingreso), 1)     AS envio_pct,
       ROUND(100.0 * SUM(CASE WHEN resultado < 0 THEN 1 ELSE 0 END) / COUNT(*), 1) AS con_perdida_pct
FROM rentabilidad_por_orden
GROUP BY franja
ORDER BY franja;
