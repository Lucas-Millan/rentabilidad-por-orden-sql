"""Carga los CSV en SQLite, corre las consultas de sql/ y guarda los datos del tablero."""
import csv
import json
import sqlite3
from pathlib import Path

RAIZ = Path(__file__).parent
BASE = RAIZ / "ventas.db"
ARCHIVOS = {"productos": "productos", "ordenes": "ordenes_crudas", "items": "items",
            "pagos": "pagos", "envios": "envios", "devoluciones": "devoluciones"}


def leer(nombre):
    return (RAIZ / "sql" / nombre).read_text(encoding="utf-8")


def mostrar(cursor):
    filas = [[d[0] for d in cursor.description]] + [["" if v is None else str(v) for v in f] for f in cursor]
    anchos = [max(map(len, col)) for col in zip(*filas)]
    for fila in filas:
        print("  " + "  ".join(v.ljust(a) for v, a in zip(fila, anchos)))


BASE.unlink(missing_ok=True)
con = sqlite3.connect(BASE)
con.executescript(leer("01_tablas.sql"))
for archivo, tabla in ARCHIVOS.items():
    with open(RAIZ / "datos" / f"{archivo}.csv", encoding="utf-8") as f:
        _, *filas = csv.reader(f)
    con.executemany(f"INSERT INTO {tabla} VALUES ({','.join('?' * len(filas[0]))})", filas)
con.executescript(leer("02_limpieza.sql"))
con.executescript(leer("03_rentabilidad_por_orden.sql"))
con.commit()

for consulta in sorted((RAIZ / "sql").glob("0[4-9]_*.sql")):
    print(f"\n{consulta.stem}")
    mostrar(con.execute(consulta.read_text(encoding="utf-8")))

# El tablero filtra por provincia y trimestre: se exportan sumas, no filas de detalle.
con.row_factory = sqlite3.Row
ordenes = con.execute("""
    SELECT mes, provincia, franja, COUNT(*) AS ordenes, SUM(resultado < 0) AS perdida,
           SUM(ingreso) AS ingreso, SUM(costo_producto) AS costo_producto, SUM(comision) AS comision,
           SUM(financiacion) AS financiacion, SUM(envio) AS envio, SUM(devolucion) AS devolucion,
           SUM(resultado) AS resultado
    FROM rentabilidad_por_orden GROUP BY mes, provincia, franja""").fetchall()
categorias = con.execute("""
    SELECT r.mes, r.provincia, p.categoria,
           SUM(i.cantidad * i.precio_unitario - i.descuento) AS ingreso,
           ROUND(SUM(i.cantidad * i.precio_unitario - i.descuento - i.cantidad * i.costo_unitario - i.comision
               - (r.financiacion + r.envio + r.devolucion) * 1.0
                 * (i.cantidad * i.precio_unitario - i.descuento) / r.ingreso), 2) AS resultado
    FROM items i JOIN productos p USING (producto_id) JOIN rentabilidad_por_orden r USING (orden_id)
    GROUP BY r.mes, r.provincia, p.categoria""").fetchall()
consultas = {n: leer(f"{n}.sql") for n in
             ("03_rentabilidad_por_orden", "04_resultado_mensual", "05_margen_por_tamano", "06_rentabilidad_por_categoria")}
datos = {"ordenes": [dict(f) for f in ordenes], "categorias": [dict(f) for f in categorias], "consultas": consultas}
(RAIZ / "datos.js").write_text("const DATOS = " + json.dumps(datos, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
con.close()
