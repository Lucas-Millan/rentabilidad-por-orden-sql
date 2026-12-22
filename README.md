# Rentabilidad por orden de compra

Análisis en SQL de cuánto deja cada venta de un comercio que vende por internet, con un tablero para explorar los resultados.

**[Abrir el tablero](https://lucas-millan.github.io/rentabilidad-por-orden-sql/)**

Los datos son **sintéticos**: los genera `generar_datos.py`. Son 12.000 órdenes de 2025, y salen con repetidos y provincias mal escritas a propósito para limpiarlos en SQL.

## Qué se ve

- Las órdenes de $15.000 a $33.000 dejan un margen del 22,0 %. Las de $33.000 a $45.000, apenas 2,3 %: ahí empieza el envío gratis, que se lleva el 20,7 % de la venta.
- Electrónica es la categoría que más vende y la única que pierde plata (margen de -3,4 %).
- Subir el envío gratis a $45.000 mejoraría el resultado hasta un 24,6 % si se vendiera lo mismo. El cambio alcanza a 1.584 órdenes, y se podrían perder hasta 1.428 sin quedar peor que hoy.

Como los datos son inventados, estas conclusiones muestran el método y no describen un negocio real.

## Las consultas

| Archivo | Qué responde | Qué usa |
|---|---|---|
| `01_tablas.sql` | Estructura de los datos | Claves, restricciones, índices |
| `02_limpieza.sql` | Una fila por orden y provincias unificadas | `ROW_NUMBER`, `CASE` |
| `03_rentabilidad_por_orden.sql` | Ingreso, costos y resultado de cada orden | Vista, CTE, `LEFT JOIN` |
| `04_resultado_mensual.sql` | Evolución y variación mensual | `LAG` |
| `05_margen_por_tamano.sql` | Margen según el monto de la orden | Agregación condicional |
| `06_rentabilidad_por_categoria.sql` | Qué categoría deja más | Reparto de costos, `RANK` |
| `07_top_productos.sql` | Tres productos principales por categoría | Ventanas con `PARTITION BY` |
| `08_umbral_envio_gratis.sql` | Qué pasa si cambia el envío gratis | `CROSS JOIN` con escenarios |
| `09_recompra.sql` | Cuántos compradores vuelven | `LEAD` |

Un cuidado importante: una orden puede tener varios ítems y varios pagos. Si se unen las dos tablas sin sumar antes por orden, los ingresos salen inflados un 7,6 %.

## Cómo correrlo

Solo hace falta Python 3, porque la base es SQLite.

```bash
python generar_datos.py   # opcional: los CSV ya están en datos/
python armar.py           # crea ventas.db, corre las consultas y actualiza el tablero
python verificar.py       # recalcula todo sin SQL y compara orden por orden
```

No se incluyen impuestos ni gastos fijos.
