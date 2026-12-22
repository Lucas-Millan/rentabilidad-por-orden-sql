"""Recalcula los totales desde los CSV, sin SQL, y los compara con la vista."""
import csv
import sqlite3
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).parent


def leer(nombre):
    with open(RAIZ / "datos" / f"{nombre}.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


ultima = {}
for o in leer("ordenes"):
    if o["orden_id"] not in ultima or o["fecha_carga"] > ultima[o["orden_id"]]["fecha_carga"]:
        ultima[o["orden_id"]] = o
entregadas = {i for i, o in ultima.items() if o["estado"] == "entregada"}

resultado = defaultdict(int)
for i in leer("items"):
    resultado[i["orden_id"]] += (int(i["cantidad"]) * (int(i["precio_unitario"]) - int(i["costo_unitario"]))
                                 - int(i["descuento"]) - int(i["comision"]))
for p in leer("pagos"):
    resultado[p["orden_id"]] -= int(p["costo_financiacion"])
for e in leer("envios"):
    resultado[e["orden_id"]] -= int(e["costo_vendedor"])
for d in leer("devoluciones"):
    resultado[d["orden_id"]] -= int(d["monto_reembolsado"]) - int(d["costo_recuperado"])
esperado = {int(i): resultado[i] for i in entregadas}

con = sqlite3.connect(RAIZ / "ventas.db")
obtenido = dict(con.execute("SELECT orden_id, resultado FROM rentabilidad_por_orden"))
assert obtenido == esperado, "La vista no coincide con el cálculo independiente"

pagado = con.execute("""SELECT COUNT(*) FROM rentabilidad_por_orden r
    JOIN (SELECT orden_id, SUM(monto) AS monto FROM pagos GROUP BY orden_id) p USING (orden_id)
    WHERE p.monto <> r.ingreso""").fetchone()[0]
assert pagado == 0, "Hay órdenes donde lo pagado no coincide con lo vendido"

categorias = con.execute((RAIZ / "sql" / "06_rentabilidad_por_categoria.sql").read_text(encoding="utf-8")).fetchall()
assert abs(sum(c[2] for c in categorias) - sum(esperado.values())) < 10, "El reparto por categoría no suma el total"

inflado = con.execute("""SELECT SUM(i.cantidad * i.precio_unitario - i.descuento)
    FROM ordenes o JOIN items i USING (orden_id) JOIN pagos p USING (orden_id)
    WHERE o.estado = 'entregada'""").fetchone()[0]
real = con.execute("SELECT SUM(ingreso) FROM rentabilidad_por_orden").fetchone()[0]
print(f"{len(esperado)} órdenes coinciden una por una. Resultado total: {sum(esperado.values())}")
print(f"Ingreso real: {real}. Uniendo ítems y pagos sin agrupar daría {inflado} ({100 * (inflado / real - 1):.1f} % de más).")
