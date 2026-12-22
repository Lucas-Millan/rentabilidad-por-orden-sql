-- Tablas tal como llegan de los CSV. ordenes_crudas acepta repetidos: se limpian en el paso 2.
CREATE TABLE productos (
    producto_id   INTEGER PRIMARY KEY,
    nombre        TEXT NOT NULL,
    categoria     TEXT NOT NULL,
    costo_inicial INTEGER NOT NULL
);

CREATE TABLE ordenes_crudas (
    orden_id     INTEGER NOT NULL,
    comprador_id INTEGER NOT NULL,
    fecha        TEXT NOT NULL,
    provincia    TEXT,
    estado       TEXT NOT NULL,
    fecha_carga  TEXT NOT NULL
);

CREATE TABLE items (
    item_id         INTEGER PRIMARY KEY,
    orden_id        INTEGER NOT NULL,
    producto_id     INTEGER NOT NULL REFERENCES productos (producto_id),
    cantidad        INTEGER NOT NULL CHECK (cantidad > 0),
    precio_unitario INTEGER NOT NULL,
    descuento       INTEGER NOT NULL,
    costo_unitario  INTEGER NOT NULL,
    comision        INTEGER NOT NULL
);

CREATE TABLE pagos (
    pago_id            INTEGER PRIMARY KEY,
    orden_id           INTEGER NOT NULL,
    medio              TEXT NOT NULL,
    monto              INTEGER NOT NULL,
    costo_financiacion INTEGER NOT NULL
);

CREATE TABLE envios (
    orden_id       INTEGER PRIMARY KEY,
    envio_gratis   TEXT NOT NULL,
    costo_envio    INTEGER NOT NULL,
    costo_vendedor INTEGER NOT NULL
);

CREATE TABLE devoluciones (
    orden_id          INTEGER PRIMARY KEY,
    monto_reembolsado INTEGER NOT NULL,
    costo_recuperado  INTEGER NOT NULL
);

CREATE INDEX idx_items_orden ON items (orden_id);
CREATE INDEX idx_pagos_orden ON pagos (orden_id);
