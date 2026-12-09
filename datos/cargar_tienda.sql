-- Crea las tablas de Comercial Copihue (datos ficticios) y carga los CSV.
-- Uso, desde la carpeta del repositorio y con el contenedor encendido:
--   docker compose exec db psql -U postgres -d tienda -f /datos/cargar_tienda.sql
-- Puedes correrlo de nuevo cuando quieras: borra todo y lo vuelve a crear.
-- Ojo: también borra las vistas que hayas creado sobre estas tablas (por ejemplo, en el
-- esquema practica), porque dependen de ellas. Tus tablas propias de practica no se tocan.

\set ON_ERROR_STOP on

DROP VIEW IF EXISTS ventas_detalle CASCADE;
DROP TABLE IF EXISTS detalle_pedido, pedidos, metas, vendedores, clientes, productos, sucursales, calendario CASCADE;

CREATE TABLE sucursales (
    sucursal_id     integer PRIMARY KEY,
    nombre          text    NOT NULL,
    ciudad          text    NOT NULL,
    region          text    NOT NULL,
    tipo            text    NOT NULL CHECK (tipo IN ('Tienda', 'Online')),
    fecha_apertura  date    NOT NULL
);

CREATE TABLE productos (
    producto_id     integer PRIMARY KEY,
    sku             text    NOT NULL UNIQUE,
    nombre          text    NOT NULL,
    categoria       text    NOT NULL,
    subcategoria    text    NOT NULL,
    marca           text    NOT NULL,
    costo_unitario  integer NOT NULL CHECK (costo_unitario > 0),
    precio_lista    integer NOT NULL CHECK (precio_lista > 0),
    activo          boolean NOT NULL DEFAULT true
);

CREATE TABLE clientes (
    cliente_id      integer PRIMARY KEY,
    nombre          text    NOT NULL,
    segmento        text    NOT NULL CHECK (segmento IN ('Persona', 'Empresa')),
    comuna          text,
    region          text,
    fecha_registro  date    NOT NULL
);

CREATE TABLE vendedores (
    vendedor_id     integer PRIMARY KEY,
    nombre          text    NOT NULL,
    sucursal_id     integer REFERENCES sucursales (sucursal_id),
    cargo           text    NOT NULL,
    jefe_id         integer REFERENCES vendedores (vendedor_id),
    fecha_ingreso   date    NOT NULL
);

CREATE TABLE pedidos (
    pedido_id       integer PRIMARY KEY,
    fecha           date    NOT NULL,
    cliente_id      integer NOT NULL REFERENCES clientes (cliente_id),
    sucursal_id     integer NOT NULL REFERENCES sucursales (sucursal_id),
    vendedor_id     integer REFERENCES vendedores (vendedor_id),
    canal           text    NOT NULL CHECK (canal IN ('Tienda', 'Web', 'App')),
    medio_pago      text    NOT NULL,
    estado          text    NOT NULL CHECK (estado IN ('Entregado', 'Cancelado', 'Devuelto'))
);

CREATE TABLE detalle_pedido (
    pedido_id       integer      NOT NULL REFERENCES pedidos (pedido_id),
    linea           integer      NOT NULL,
    producto_id     integer      NOT NULL REFERENCES productos (producto_id),
    cantidad        integer      NOT NULL CHECK (cantidad > 0),
    precio_unitario integer      NOT NULL CHECK (precio_unitario > 0),
    descuento       numeric(3,2) NOT NULL DEFAULT 0 CHECK (descuento >= 0 AND descuento < 1),
    PRIMARY KEY (pedido_id, linea)
);

CREATE TABLE metas (
    sucursal_id     integer NOT NULL REFERENCES sucursales (sucursal_id),
    mes             date    NOT NULL,
    meta_venta      bigint  NOT NULL,
    PRIMARY KEY (sucursal_id, mes)
);

CREATE TABLE calendario (
    fecha            date PRIMARY KEY,
    anio             integer NOT NULL,
    mes              integer NOT NULL,
    nombre_mes       text    NOT NULL,
    trimestre        text    NOT NULL,
    anio_mes         text    NOT NULL,
    dia_semana_num   integer NOT NULL,
    dia_semana       text    NOT NULL,
    semana_iso       integer NOT NULL,
    es_fin_de_semana boolean NOT NULL
);

\copy sucursales FROM '/datos/tienda/sucursales.csv' WITH (FORMAT csv, HEADER true)
\copy productos FROM '/datos/tienda/productos.csv' WITH (FORMAT csv, HEADER true)
\copy clientes FROM '/datos/tienda/clientes.csv' WITH (FORMAT csv, HEADER true)
\copy vendedores FROM '/datos/tienda/vendedores.csv' WITH (FORMAT csv, HEADER true)
\copy pedidos FROM '/datos/tienda/pedidos.csv' WITH (FORMAT csv, HEADER true)
\copy detalle_pedido FROM '/datos/tienda/detalle_pedido.csv' WITH (FORMAT csv, HEADER true)
\copy metas FROM '/datos/tienda/metas.csv' WITH (FORMAT csv, HEADER true)
\copy calendario FROM '/datos/tienda/calendario.csv' WITH (FORMAT csv, HEADER true)

-- Vista con una fila por producto vendido y todo lo necesario para analizar.
-- Sirve para practicar SELECT y GROUP BY antes de aprender JOIN.
CREATE VIEW ventas_detalle AS
SELECT d.pedido_id,
       d.linea,
       p.fecha,
       p.canal,
       p.medio_pago,
       p.estado,
       p.cliente_id,
       p.vendedor_id,
       s.sucursal_id,
       s.nombre        AS sucursal,
       s.region,
       pr.producto_id,
       pr.nombre       AS producto,
       pr.categoria,
       pr.subcategoria,
       d.cantidad,
       d.precio_unitario,
       d.descuento,
       d.cantidad * d.precio_unitario * (1 - d.descuento) AS monto,
       d.cantidad * pr.costo_unitario                      AS costo
FROM detalle_pedido d
JOIN pedidos    p  ON p.pedido_id   = d.pedido_id
JOIN sucursales s  ON s.sucursal_id = p.sucursal_id
JOIN productos  pr ON pr.producto_id = d.producto_id;

ANALYZE;

SELECT 'sucursales' AS tabla, count(*) AS filas FROM sucursales
UNION ALL SELECT 'productos', count(*) FROM productos
UNION ALL SELECT 'clientes', count(*) FROM clientes
UNION ALL SELECT 'vendedores', count(*) FROM vendedores
UNION ALL SELECT 'pedidos', count(*) FROM pedidos
UNION ALL SELECT 'detalle_pedido', count(*) FROM detalle_pedido
UNION ALL SELECT 'metas', count(*) FROM metas
UNION ALL SELECT 'calendario', count(*) FROM calendario;
