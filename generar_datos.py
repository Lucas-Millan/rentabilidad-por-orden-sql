"""Genera los CSV de un comercio inventado que vende por internet durante 2025.

Los datos son sintéticos. Los archivos salen con problemas a propósito
(órdenes repetidas y provincias escritas de varias formas) para limpiarlos en SQL.
"""
import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

random.seed(2025)
DATOS = Path(__file__).parent / "datos"
UMBRAL_ENVIO_GRATIS = 33_000

CATEGORIAS = {  # nombre: (comisión, costo sobre precio, tasa de devolución, productos y precios)
    "Bazar": (0.14, 0.52, 0.03, [("Taza de cerámica", 7900), ("Juego de vasos", 18500), ("Tabla de madera", 21900), ("Termo de acero", 42900), ("Set de cubiertos", 36500), ("Jarra de vidrio", 15900)]),
    "Librería": (0.13, 0.55, 0.01, [("Cuaderno rayado", 5200), ("Set de marcadores", 13900), ("Agenda semanal", 16500), ("Resma A4", 9800), ("Cartuchera", 11900), ("Mochila escolar", 48900)]),
    "Juguetes": (0.15, 0.56, 0.04, [("Rompecabezas", 14900), ("Bloques de encastre", 34900), ("Muñeco de tela", 17900), ("Juego de mesa", 38500), ("Autito a fricción", 8900), ("Pelota inflable", 6900)]),
    "Decoración": (0.15, 0.48, 0.05, [("Portarretrato", 9900), ("Vela aromática", 7400), ("Cuadro mediano", 35900), ("Maceta de cemento", 12900), ("Espejo redondo", 57900), ("Almohadón", 19900)]),
    "Electrónica": (0.16, 0.69, 0.07, [("Cable USB", 6500), ("Auriculares", 34500), ("Parlante portátil", 52900), ("Cargador rápido", 18900), ("Lámpara LED", 23900), ("Teclado inalámbrico", 39900)]),
    "Indumentaria": (0.15, 0.50, 0.09, [("Remera lisa", 14500), ("Buzo", 37900), ("Gorra", 12500), ("Medias por tres", 8500), ("Campera liviana", 68900), ("Bolso de tela", 10900)]),
}
PROVINCIAS = {  # nombre: (peso, costo de envío, formas en que aparece escrita)
    "Buenos Aires": (46, 6900, ["Buenos Aires", "Bs As", "buenos aires", "Buenos Aires "]),
    "CABA": (24, 5200, ["CABA", "Capital Federal", "caba"]),
    "Córdoba": (11, 8600, ["Córdoba", "Cordoba"]),
    "Santa Fe": (9, 8300, ["Santa Fe", "santa fe"]),
    "Mendoza": (6, 9900, ["Mendoza"]),
    "Neuquén": (4, 11800, ["Neuquén", "Neuquen"]),
}
PESO_MES = [70, 66, 92, 84, 96, 98, 96, 100, 92, 104, 140, 150]


def guardar(nombre, columnas, filas):
    with open(DATOS / nombre, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(columnas)
        w.writerows(filas)


productos, info = [], []
for categoria, (comision, costo, devolucion, lista) in CATEGORIAS.items():
    for nombre, precio in lista:
        pid = len(productos) + 1
        productos.append((pid, nombre, categoria, round(precio * costo * random.uniform(0.93, 1.07))))
        info.append((pid, precio, comision, devolucion))

compradores = [(i, random.choices(list(PROVINCIAS), [p[0] for p in PROVINCIAS.values()])[0]) for i in range(1, 5201)]
frecuencia = [random.paretovariate(1.6) for _ in compradores]
popularidad = [random.uniform(0.5, 1.6) * (30_000 / p[1]) ** 0.35 for p in info]

ordenes, items, pagos, envios, devoluciones = [], [], [], [], []
item_id = pago_id = 0
for oid in range(1, 12_001):
    mes = random.choices(range(1, 13), PESO_MES)[0]
    fecha = date(2025, mes, 1) + timedelta(days=random.randrange(28 if mes == 2 else 30))
    comprador, provincia = random.choices(compradores, frecuencia)[0]
    escrita = random.choices(PROVINCIAS[provincia][2], [6] + [1] * (len(PROVINCIAS[provincia][2]) - 1))[0]
    cancelada = random.random() < 0.04
    carga = datetime(fecha.year, fecha.month, fecha.day, 23) + timedelta(days=1)
    ordenes.append((oid, comprador, fecha, escrita, "cancelada" if cancelada else "entregada", carga))
    if random.random() < 0.02:  # la misma orden, importada antes con otro estado
        ordenes.append((oid, comprador, fecha, escrita, "pendiente", carga - timedelta(days=1)))

    total = costo_total = comision_total = 0
    riesgo = 0
    elegidos = {random.choices(info, popularidad)[0] for _ in range(random.choices([1, 2, 3], [68, 23, 9])[0])}
    for pid, base, comision, devolucion in sorted(elegidos):
        item_id += 1
        cantidad = random.choices([1, 2, 3], [84, 12, 4])[0]
        inflacion = 1 + 0.015 * (mes - 1)
        precio = round(base * inflacion, -2)
        descuento = round(precio * cantidad * random.choice([0.10, 0.15, 0.25])) if random.random() < (0.45 if mes == 11 else 0.12) else 0
        neto = precio * cantidad - descuento
        costo = round(productos[pid - 1][3] * inflacion)
        items.append((item_id, oid, pid, cantidad, int(precio), descuento, costo, round(neto * comision)))
        total += neto
        costo_total += costo * cantidad
        riesgo = max(riesgo, devolucion)

    partes = [total] if random.random() > 0.08 else [round(total * 0.4), total - round(total * 0.4)]
    for monto in partes:
        pago_id += 1
        medio = random.choices(["dinero en cuenta", "débito", "crédito 1 pago", "crédito 3 cuotas", "crédito 6 cuotas"], [30, 18, 22, 20, 10])[0]
        tasa = {"crédito 3 cuotas": 0.06, "crédito 6 cuotas": 0.11}.get(medio, 0)
        pagos.append((pago_id, oid, medio, int(monto), round(monto * tasa)))

    gratis = total >= UMBRAL_ENVIO_GRATIS
    costo_envio = round(PROVINCIAS[provincia][1] * random.uniform(0.85, 1.2) * (1 + 0.015 * (mes - 1)))
    envios.append((oid, "sí" if gratis else "no", costo_envio, costo_envio if gratis else 0))
    if not cancelada and random.random() < riesgo:
        devoluciones.append((oid, int(total), round(costo_total * random.choice([1, 1, 0.5, 0]))))

random.shuffle(ordenes)
DATOS.mkdir(exist_ok=True)
guardar("productos.csv", ["producto_id", "nombre", "categoria", "costo_inicial"], productos)
guardar("ordenes.csv", ["orden_id", "comprador_id", "fecha", "provincia", "estado", "fecha_carga"], ordenes)
guardar("items.csv", ["item_id", "orden_id", "producto_id", "cantidad", "precio_unitario", "descuento", "costo_unitario", "comision"], items)
guardar("pagos.csv", ["pago_id", "orden_id", "medio", "monto", "costo_financiacion"], pagos)
guardar("envios.csv", ["orden_id", "envio_gratis", "costo_envio", "costo_vendedor"], envios)
guardar("devoluciones.csv", ["orden_id", "monto_reembolsado", "costo_recuperado"], devoluciones)
print(f"{len(ordenes)} filas de órdenes, {len(items)} ítems, {len(pagos)} pagos, {len(devoluciones)} devoluciones")
