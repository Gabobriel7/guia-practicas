# Datos de práctica: Comercial Copihue

Cadena **ficticia** de tiendas de hogar y construcción, con 9 tiendas físicas y venta online.
Ventas de enero de 2025 a noviembre de 2026. Todo es inventado; cualquier parecido con la
realidad es coincidencia.

## Archivos

| Archivo | Para qué |
|---|---|
| `tienda/*.csv` | Las 8 tablas, para PostgreSQL y pandas |
| `cargar_tienda.sql` | Crea las tablas y la vista `ventas_detalle`, y carga los CSV |
| `ventas_2026.xlsx` | Ventas de 2026 con productos, sucursales y metas, para el módulo de Excel |
| `tienda_powerbi.xlsx` | Las 7 tablas del modelo, para subir a Power BI |
| `ventas_sucias.csv` / `.xlsx` | Exportación con errores a propósito, para practicar limpieza |
| `generar_datos.py` | El script que genera todo lo anterior (semilla fija) |

## Tablas

| Tabla | Filas | Contenido |
|---|---:|---|
| `sucursales` | 10 | 9 tiendas y la tienda online |
| `productos` | 111 | Catálogo con costo y precio de lista; 3 nuevos sin ventas y 2 descontinuados |
| `clientes` | 3.200 | Personas y empresas; 77 sin comuna |
| `vendedores` | 38 | Gerente, jefes de tienda y vendedores (`jefe_id` apunta a otro vendedor) |
| `pedidos` | 21.968 | Fecha, cliente, sucursal, vendedor (vacío en online), canal, medio de pago, estado |
| `detalle_pedido` | 51.223 | Producto, cantidad, precio de ese día y descuento de cada línea |
| `metas` | 118 | Meta mensual de venta por sucursal en 2026 |
| `calendario` | 730 | Un día por fila de 2025 y 2026 |

Regla de negocio de la guía: **venta = cantidad × precio_unitario × (1 − descuento)** de los
pedidos con estado `Entregado`.

## Regenerar

```bash
pip install openpyxl
python datos/generar_datos.py
```
