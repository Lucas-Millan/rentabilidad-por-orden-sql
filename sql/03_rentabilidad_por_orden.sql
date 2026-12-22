-- Una fila por orden entregada, con su ingreso, sus costos y lo que quedó.
--
-- Una orden puede tener varios ítems y varios pagos. Si se unieran las tablas directamente,
-- cada pago se repetiría por cada ítem y los totales saldrían inflados.
-- Por eso primero se suma cada tabla por orden y recién después se unen.
CREATE VIEW rentabilidad_por_orden AS
WITH items_orden AS (
    SELECT orden_id,
           SUM(cantidad * precio_unitario - descuento) AS ingreso,
           SUM(cantidad * costo_unitario)              AS costo_producto,
           SUM(comision)                               AS comision
    FROM items
    GROUP BY orden_id
),
pagos_orden AS (
    SELECT orden_id, SUM(costo_financiacion) AS financiacion
    FROM pagos
    GROUP BY orden_id
),
costos AS (
    SELECT o.orden_id, o.comprador_id, o.fecha, o.mes, o.provincia,
           e.envio_gratis,
           i.ingreso, i.costo_producto, i.comision,
           p.financiacion,
           e.costo_vendedor AS envio,
           COALESCE(d.monto_reembolsado - d.costo_recuperado, 0) AS devolucion
    FROM ordenes o
    JOIN items_orden i USING (orden_id)
    JOIN pagos_orden p USING (orden_id)
    JOIN envios e USING (orden_id)
    LEFT JOIN devoluciones d USING (orden_id)
    WHERE o.estado = 'entregada'
)
SELECT *,
       ingreso - costo_producto - comision - financiacion - envio - devolucion AS resultado,
       CASE
           WHEN ingreso < 15000 THEN '1. Menos de $15.000'
           WHEN ingreso < 33000 THEN '2. $15.000 a $33.000'
           WHEN ingreso < 45000 THEN '3. $33.000 a $45.000'
           WHEN ingreso < 70000 THEN '4. $45.000 a $70.000'
           ELSE                      '5. $70.000 o más'
       END AS franja
FROM costos;
