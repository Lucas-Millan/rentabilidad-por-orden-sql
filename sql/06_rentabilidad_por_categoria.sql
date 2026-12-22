-- Resultado por categoría.
-- Financiación, envío y devolución son de la orden entera: se reparten entre sus ítems
-- según cuánto pesa cada uno en el ingreso.
WITH items_repartidos AS (
    SELECT p.categoria,
           i.cantidad * i.precio_unitario - i.descuento AS ingreso,
           i.cantidad * i.costo_unitario + i.comision   AS costo_directo,
           (r.financiacion + r.envio + r.devolucion)
               * 1.0 * (i.cantidad * i.precio_unitario - i.descuento) / r.ingreso AS costo_repartido
    FROM items i
    JOIN productos p USING (producto_id)
    JOIN rentabilidad_por_orden r USING (orden_id)
)
SELECT categoria,
       SUM(ingreso) AS ingreso,
       ROUND(SUM(ingreso - costo_directo - costo_repartido)) AS resultado,
       ROUND(100.0 * SUM(ingreso - costo_directo - costo_repartido) / SUM(ingreso), 1) AS margen_pct,
       RANK() OVER (ORDER BY SUM(ingreso - costo_directo - costo_repartido) DESC) AS puesto
FROM items_repartidos
GROUP BY categoria
ORDER BY puesto;
