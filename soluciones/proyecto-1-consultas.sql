-- Proyecto 1: análisis de ventas de Comercial Copihue (datos ficticios).
-- Solución de referencia. Mírala solo después de intentar cada pregunta.
-- Para correrla completa desde la carpeta de la guía:
--   docker compose exec -T db psql -U postgres -d tienda < soluciones/proyecto-1-consultas.sql
-- Regla de la empresa: venta = monto de pedidos entregados. Comparamos enero a noviembre
-- porque 2026 tiene datos solo hasta el 30 de noviembre.

-- P1. Panorama: venta, pedidos, ticket promedio y margen, enero-noviembre de cada año.
WITH base AS (
    SELECT extract(year FROM fecha) AS anio, pedido_id, monto, costo
    FROM ventas_detalle
    WHERE estado = 'Entregado'
      AND extract(month FROM fecha) <= 11
)
SELECT anio,
       round(sum(monto))                                AS venta,
       count(DISTINCT pedido_id)                        AS pedidos,
       round(sum(monto) / count(DISTINCT pedido_id))    AS ticket_promedio,
       round(100 * sum(monto - costo) / sum(monto), 1)  AS margen_pct
FROM base
GROUP BY anio
ORDER BY anio;

-- P2. Venta de cada mes de 2026 contra el mismo mes de 2025.
WITH mensual AS (
    SELECT extract(month FROM fecha) AS mes,
           sum(monto) FILTER (WHERE fecha < '2026-01-01')  AS v2025,
           sum(monto) FILTER (WHERE fecha >= '2026-01-01') AS v2026
    FROM ventas_detalle
    WHERE estado = 'Entregado'
      AND extract(month FROM fecha) <= 11
    GROUP BY mes
)
SELECT mes, round(v2025) AS venta_2025, round(v2026) AS venta_2026,
       round(100 * (v2026 / v2025 - 1), 1) AS crecimiento_pct
FROM mensual
ORDER BY mes;

-- P3. Participación del canal online en la venta de cada mes de 2026.
SELECT date_trunc('month', fecha)::date AS mes,
       round(100 * sum(monto) FILTER (WHERE canal <> 'Tienda') / sum(monto), 1) AS online_pct
FROM ventas_detalle
WHERE estado = 'Entregado'
  AND fecha >= '2026-01-01'
GROUP BY mes
ORDER BY mes;

-- P4. Ranking de sucursales en 2026 y crecimiento contra 2025 (enero-noviembre).
WITH por_sucursal AS (
    SELECT sucursal,
           sum(monto) FILTER (WHERE fecha < '2025-12-01')  AS v2025,
           sum(monto) FILTER (WHERE fecha >= '2026-01-01') AS v2026
    FROM ventas_detalle
    WHERE estado = 'Entregado'
    GROUP BY sucursal
)
SELECT rank() OVER (ORDER BY v2026 DESC) AS puesto,
       sucursal,
       round(v2026) AS venta_2026,
       round(100 * (v2026 / v2025 - 1), 1) AS crecimiento_pct
FROM por_sucursal
ORDER BY puesto;

-- P5. Cumplimiento de metas acumulado enero-noviembre de 2026.
WITH venta_mes AS (
    SELECT sucursal_id, date_trunc('month', fecha)::date AS mes, sum(monto) AS venta
    FROM ventas_detalle
    WHERE estado = 'Entregado' AND fecha >= '2026-01-01'
    GROUP BY sucursal_id, mes
)
SELECT s.nombre,
       sum(m.meta_venta) AS meta,
       round(sum(vm.venta)) AS venta,
       round(100 * sum(vm.venta) / sum(m.meta_venta), 1) AS cumplimiento_pct
FROM metas m
JOIN venta_mes vm ON vm.sucursal_id = m.sucursal_id AND vm.mes = m.mes
JOIN sucursales s ON s.sucursal_id = m.sucursal_id
GROUP BY s.nombre
ORDER BY cumplimiento_pct;

-- P6. Antofagasta: ¿cae porque llegan menos pedidos o porque cada pedido es más chico?
SELECT extract(year FROM fecha) AS anio,
       count(DISTINCT pedido_id) AS pedidos,
       round(sum(monto)) AS venta,
       round(sum(monto) / count(DISTINCT pedido_id)) AS ticket_promedio
FROM ventas_detalle
WHERE estado = 'Entregado'
  AND sucursal = 'Copihue Antofagasta'
  AND extract(month FROM fecha) BETWEEN 3 AND 11
GROUP BY anio
ORDER BY anio;

-- P7. Los 10 productos con más venta en 2026, con su margen.
SELECT producto,
       categoria,
       round(sum(monto)) AS venta,
       round(sum(monto - costo)) AS margen,
       round(100 * sum(monto - costo) / sum(monto), 1) AS margen_pct
FROM ventas_detalle
WHERE estado = 'Entregado' AND fecha >= '2026-01-01'
GROUP BY producto, categoria
ORDER BY venta DESC
LIMIT 10;

-- P8. Líneas vendidas bajo el costo: cuántas, cuánto se perdió y en qué fechas.
SELECT fecha,
       count(*) AS lineas_con_perdida,
       round(sum(costo - monto)) AS perdida
FROM ventas_detalle
WHERE estado = 'Entregado' AND monto < costo
GROUP BY fecha
ORDER BY perdida DESC
LIMIT 8;

-- P9. Estacionalidad de climatización: unidades por mes de calefacción y de ventilación.
-- Ventilación son los productos que EMPIEZAN con "Ventilador". Con '%ventilador%' también
-- entraría el Termoventilador, que es una estufa: por eso conviene mirar antes la lista
-- de productos con SELECT DISTINCT producto.
SELECT extract(month FROM fecha) AS mes,
       sum(cantidad) FILTER (WHERE producto ILIKE 'ventilador%') AS ventilacion,
       sum(cantidad) FILTER (WHERE producto NOT ILIKE 'ventilador%') AS calefaccion
FROM ventas_detalle
WHERE estado = 'Entregado' AND subcategoria = 'Climatización'
GROUP BY mes
ORDER BY mes;

-- P10. Empresas contra personas en 2026: venta, ticket y pedidos por cliente.
SELECT c.segmento,
       count(DISTINCT vd.cliente_id) AS clientes,
       round(sum(vd.monto)) AS venta,
       round(sum(vd.monto) / count(DISTINCT vd.pedido_id)) AS ticket_promedio,
       round(count(DISTINCT vd.pedido_id)::numeric / count(DISTINCT vd.cliente_id), 1) AS pedidos_por_cliente
FROM ventas_detalle vd
JOIN clientes c ON c.cliente_id = vd.cliente_id
WHERE vd.estado = 'Entregado' AND vd.fecha >= '2026-01-01'
GROUP BY c.segmento;

-- P11. Clientes que compraron en 2025 y no en 2026, y cuánto compraron en 2025.
WITH c2025 AS (
    SELECT cliente_id, sum(monto) AS venta
    FROM ventas_detalle
    WHERE estado = 'Entregado' AND fecha < '2026-01-01'
    GROUP BY cliente_id
),
c2026 AS (
    SELECT DISTINCT cliente_id
    FROM ventas_detalle
    WHERE estado = 'Entregado' AND fecha >= '2026-01-01'
)
SELECT count(*) AS clientes_perdidos,
       round(sum(venta)) AS venta_2025_de_esos_clientes
FROM c2025
WHERE cliente_id NOT IN (SELECT cliente_id FROM c2026);

-- P12. Concentración: ¿qué porcentaje de los clientes hace el 80% de la venta de 2026?
WITH gasto AS (
    SELECT cliente_id, sum(monto) AS venta
    FROM ventas_detalle
    WHERE estado = 'Entregado' AND fecha >= '2026-01-01'
    GROUP BY cliente_id
),
acumulado AS (
    SELECT row_number() OVER (ORDER BY venta DESC) AS puesto,
           sum(venta) OVER (ORDER BY venta DESC ROWS UNBOUNDED PRECEDING) / sum(venta) OVER () AS pct_acumulado,
           count(*) OVER () AS total
    FROM gasto
)
SELECT min(puesto) AS clientes_que_hacen_el_80,
       max(total) AS clientes_con_compras,
       round(100.0 * min(puesto) / max(total), 1) AS pct_de_clientes
FROM acumulado
WHERE pct_acumulado >= 0.8;

-- P13. Cancelaciones y devoluciones por canal (pedidos de 2026).
SELECT canal,
       count(*) AS pedidos,
       round(100.0 * count(*) FILTER (WHERE estado = 'Cancelado') / count(*), 1) AS cancelados_pct,
       round(100.0 * count(*) FILTER (WHERE estado = 'Devuelto') / count(*), 1) AS devueltos_pct
FROM pedidos
WHERE fecha >= '2026-01-01'
GROUP BY canal
ORDER BY canal;

-- P14. Pedidos promedio por día de la semana en tiendas físicas (2026), para planificar turnos.
WITH por_dia AS (
    SELECT fecha, count(*) AS pedidos
    FROM pedidos
    WHERE canal = 'Tienda' AND fecha >= '2026-01-01'
    GROUP BY fecha
)
SELECT extract(isodow FROM fecha) AS dia_semana,
       round(avg(pedidos), 1) AS pedidos_promedio_por_dia
FROM por_dia
GROUP BY dia_semana
ORDER BY dia_semana;
