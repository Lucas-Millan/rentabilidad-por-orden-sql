-- Los tres productos que más ingreso generan dentro de cada categoría.
WITH ventas AS (
    SELECT p.categoria, p.nombre,
           SUM(i.cantidad) AS unidades,
           SUM(i.cantidad * i.precio_unitario - i.descuento) AS ingreso
    FROM items i
    JOIN productos p USING (producto_id)
    JOIN ordenes o USING (orden_id)
    WHERE o.estado = 'entregada'
    GROUP BY p.producto_id
),
ordenados AS (
    SELECT *,
           ROW_NUMBER() OVER (PARTITION BY categoria ORDER BY ingreso DESC) AS puesto,
           ROUND(100.0 * ingreso / SUM(ingreso) OVER (PARTITION BY categoria), 1) AS pct_categoria
    FROM ventas
)
SELECT categoria, puesto, nombre, unidades, ingreso, pct_categoria
FROM ordenados
WHERE puesto <= 3
ORDER BY categoria, puesto;
