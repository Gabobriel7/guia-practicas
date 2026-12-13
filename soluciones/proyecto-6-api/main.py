"""
Proyecto 6: API de solo lectura para los datos de Comercial Copihue (datos ficticios).
Solución de referencia.

Uso, con PostgreSQL encendido y el entorno virtual activo, desde esta carpeta:
    pip install "fastapi[standard]" "psycopg[binary]"
    fastapi dev main.py
Después abre http://127.0.0.1:8000/docs para probar cada ruta desde el navegador.
La conexión se lee de la variable de entorno DB_DSN; si no existe, usa la base local.
"""
import datetime as dt
import os

import psycopg
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
from psycopg.rows import dict_row
from pydantic import BaseModel

DSN = os.environ.get("DB_DSN", "host=localhost port=5432 dbname=tienda user=postgres password=practica")

app = FastAPI(
    title="API de Comercial Copihue",
    description="Consulta productos y ventas de una tienda ficticia. Proyecto de práctica.",
    version="1.0.0",
)


class Producto(BaseModel):
    """Un producto del catálogo, como lo devuelve la API."""
    producto_id: int
    sku: str
    nombre: str
    categoria: str
    precio_lista: int
    activo: bool


class ResumenVentas(BaseModel):
    """Indicadores de venta entregada en un rango de fechas."""
    desde: dt.date
    hasta: dt.date
    venta: float
    pedidos: int
    ticket_promedio: float | None


def consultar(sql, parametros=None):
    """
    Inputs: sql (str) con marcadores %(nombre)s y parametros (dict o None).
    Return: lista de diccionarios, uno por fila.
    Qué hace: abre una conexión, ejecuta la consulta con parámetros (nunca pegando
              valores en el texto) y la cierra. Para muchas consultas por segundo se
              usaría un pool de conexiones, pero para aprender así es más claro.
    """
    with psycopg.connect(DSN, row_factory=dict_row) as conexion:
        return conexion.execute(sql, parametros or {}).fetchall()


@app.exception_handler(psycopg.OperationalError)
def base_no_disponible(request, error):
    """
    Inputs: request (la petición que falló) y error (el psycopg.OperationalError).
    Return: respuesta JSON con código 503.
    Qué hace: si la base no responde, avisa con 503 (servicio no disponible) en vez
              de un 500 genérico, que no le dice nada a quien usa la API.
    """
    return JSONResponse(status_code=503, content={"detail": "La base de datos no está disponible"})


@app.get("/salud")
def salud():
    """
    Inputs: ninguno.
    Return: {"estado": "ok"} si la base responde.
    Qué hace: ruta para comprobar que la API y la base están funcionando.
    """
    consultar("SELECT 1")
    return {"estado": "ok"}


@app.get("/productos", response_model=list[Producto])
def listar_productos(categoria: str | None = None, limite: int = Query(20, ge=1, le=100)):
    """
    Inputs: categoria (opcional) para filtrar y limite (1 a 100) de resultados.
    Return: lista de productos ordenados por nombre.
    Qué hace: el filtro opcional se arma con un parámetro, así el valor nunca se
              interpreta como SQL.
    """
    return consultar(
        """
        SELECT producto_id, sku, nombre, categoria, precio_lista, activo
        FROM productos
        WHERE %(categoria)s::text IS NULL OR categoria = %(categoria)s
        ORDER BY nombre
        LIMIT %(limite)s
        """,
        {"categoria": categoria, "limite": limite},
    )


@app.get("/productos/{producto_id}", response_model=Producto)
def obtener_producto(producto_id: int):
    """
    Inputs: producto_id (int) desde la ruta.
    Return: el producto, o un error 404 si no existe.
    Qué hace: responde con el código HTTP correcto cuando no hay resultado.
    """
    filas = consultar(
        "SELECT producto_id, sku, nombre, categoria, precio_lista, activo FROM productos WHERE producto_id = %(id)s",
        {"id": producto_id},
    )
    if not filas:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return filas[0]


@app.get("/ventas/resumen", response_model=ResumenVentas)
def resumen_ventas(desde: dt.date, hasta: dt.date):
    """
    Inputs: desde y hasta (fechas AAAA-MM-DD), ambas incluidas.
    Return: venta, pedidos y ticket promedio de los pedidos entregados en ese rango.
    Qué hace: valida que el rango tenga sentido antes de consultar.
    """
    if hasta < desde:
        raise HTTPException(status_code=400, detail="'hasta' no puede ser anterior a 'desde'")
    fila = consultar(
        """
        SELECT coalesce(sum(monto), 0)::float  AS venta,
               count(DISTINCT pedido_id)       AS pedidos
        FROM ventas_detalle
        WHERE estado = 'Entregado' AND fecha BETWEEN %(desde)s AND %(hasta)s
        """,
        {"desde": desde, "hasta": hasta},
    )[0]
    ticket = fila["venta"] / fila["pedidos"] if fila["pedidos"] else None
    return {"desde": desde, "hasta": hasta, "venta": fila["venta"], "pedidos": fila["pedidos"], "ticket_promedio": ticket}
