-- Qué pasaría si el envío gratis empezara en un monto más alto.
-- Supone que se venden las mismas órdenes. En la realidad algunas se perderían,
-- así que "ordenes_que_puede_perder" dice cuántas de las afectadas se podrían perder sin quedar peor que hoy.
WITH umbrales (umbral) AS (VALUES (33000), (40000), (45000), (50000), (60000)),
escenarios AS (
    SELECT u.umbral,
           SUM(r.resultado) AS resultado_hoy,
           SUM(CASE WHEN r.ingreso < u.umbral THEN r.envio ELSE 0 END) AS ahorro_envio,
           SUM(CASE WHEN r.envio > 0 AND r.ingreso < u.umbral THEN 1 ELSE 0 END) AS ordenes_afectadas,
           SUM(CASE WHEN r.envio > 0 AND r.ingreso < u.umbral THEN r.resultado + r.envio ELSE 0 END) AS resultado_afectadas
    FROM rentabilidad_por_orden r
    CROSS JOIN umbrales u
    GROUP BY u.umbral
)
SELECT umbral, ordenes_afectadas, ahorro_envio,
       ROUND(100.0 * ahorro_envio / resultado_hoy, 1) AS mejora_maxima_pct,
       CAST(ordenes_afectadas * 1.0 * ahorro_envio / NULLIF(resultado_afectadas, 0) AS INTEGER) AS ordenes_que_puede_perder
FROM escenarios
ORDER BY umbral;
