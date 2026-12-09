"""
Proyecto 4: reporte comercial mensual automático de Comercial Copihue (datos ficticios).
Solución de referencia. Mírala después de intentar el proyecto.

Uso, con PostgreSQL encendido y el entorno virtual activo, desde la carpeta de la guía:
    python soluciones/proyecto-4-reporte.py --mes 2026-11
Sin --mes, usa el último mes completo. Genera salidas/reporte_AAAA-MM.xlsx con un resumen,
el detalle por sucursal con un gráfico, y el top 10 de productos. La conexión se lee de la
variable de entorno DB_URL; si no existe, usa la base local de práctica.
"""
import argparse
import datetime as dt
import logging
import os
from pathlib import Path

import pandas as pd
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Font, PatternFill
from sqlalchemy import create_engine, text

URL_LOCAL = "postgresql+psycopg://postgres:practica@localhost:5432/tienda"
SALIDA = Path(__file__).resolve().parent.parent / "salidas"
ROJO = PatternFill("solid", start_color="F8D7D5")
ENCABEZADO = PatternFill("solid", start_color="D9EDEA")
PORCENTAJES = {"Variación contra el mes anterior", "Porcentaje online", "Cumplimiento de la meta"}

SQL_TOTALES = text("""
    SELECT coalesce(sum(monto), 0)                                 AS venta,
           count(DISTINCT pedido_id)                               AS pedidos,
           coalesce(sum(monto) FILTER (WHERE canal <> 'Tienda'), 0) AS venta_online
    FROM ventas_detalle
    WHERE estado = 'Entregado' AND fecha >= :inicio AND fecha < :fin
""")

SQL_SUCURSALES = text("""
    WITH venta AS (
        SELECT sucursal_id, sum(monto) AS venta, count(DISTINCT pedido_id) AS pedidos
        FROM ventas_detalle
        WHERE estado = 'Entregado' AND fecha >= :inicio AND fecha < :fin
        GROUP BY sucursal_id
    )
    SELECT s.nombre               AS sucursal,
           m.meta_venta           AS meta,
           coalesce(v.venta, 0)   AS venta,
           coalesce(v.pedidos, 0) AS pedidos
    FROM metas m
    JOIN sucursales s ON s.sucursal_id = m.sucursal_id
    LEFT JOIN venta v ON v.sucursal_id = m.sucursal_id
    WHERE m.mes = :inicio
    ORDER BY s.nombre
""")

SQL_PRODUCTOS = text("""
    SELECT producto, categoria, sum(cantidad) AS unidades, sum(monto) AS venta
    FROM ventas_detalle
    WHERE estado = 'Entregado' AND fecha >= :inicio AND fecha < :fin
    GROUP BY producto, categoria
    ORDER BY venta DESC
    LIMIT 10
""")


def leer_argumentos():
    """
    Inputs: ninguno (lee la línea de comandos).
    Return: objeto con el atributo mes (texto AAAA-MM o None).
    Qué hace: define la opción --mes y su ayuda, que se ve con --help.
    """
    parser = argparse.ArgumentParser(description="Genera el reporte comercial de un mes en Excel.")
    parser.add_argument("--mes", help="Mes del reporte en formato AAAA-MM (por defecto, el último mes completo)")
    return parser.parse_args()


def rango_del_mes(texto=None, hoy=None):
    """
    Inputs: texto (str AAAA-MM o None) y hoy (date, para poder probar la función).
    Return: (inicio, fin), el primer día del mes y el primer día del mes siguiente.
    Qué hace: si no se indica mes, toma el último mes completo antes de hoy.
    """
    if texto:
        inicio = dt.datetime.strptime(texto, "%Y-%m").date()
    else:
        hoy = hoy or dt.date.today()
        inicio = (hoy.replace(day=1) - dt.timedelta(days=1)).replace(day=1)
    fin = (inicio.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
    return inicio, fin


def consultar(motor, inicio, fin):
    """
    Inputs: motor (SQLAlchemy), inicio y fin (date) del mes.
    Return: diccionario con totales del mes, del mes anterior, sucursales y productos.
    Qué hace: corre las consultas parametrizadas (la base hace los cálculos pesados),
              convierte los montos a números de Python y agrega el cumplimiento por sucursal.
    """
    inicio_anterior = (inicio - dt.timedelta(days=1)).replace(day=1)
    with motor.connect() as conexion:
        totales = conexion.execute(SQL_TOTALES, {"inicio": inicio, "fin": fin}).mappings().one()
        anterior = conexion.execute(SQL_TOTALES, {"inicio": inicio_anterior, "fin": inicio}).mappings().one()
        sucursales = pd.read_sql(SQL_SUCURSALES, conexion, params={"inicio": inicio, "fin": fin})
        productos = pd.read_sql(SQL_PRODUCTOS, conexion, params={"inicio": inicio, "fin": fin})
    sucursales[["meta", "venta"]] = sucursales[["meta", "venta"]].astype(float)
    sucursales["cumplimiento"] = sucursales["venta"] / sucursales["meta"]
    productos["venta"] = productos["venta"].astype(float)
    return {
        "venta": float(totales["venta"]),
        "pedidos": int(totales["pedidos"]),
        "venta_online": float(totales["venta_online"]),
        "venta_anterior": float(anterior["venta"]),
        "sucursales": sucursales,
        "productos": productos,
    }


def calcular_indicadores(datos):
    """
    Inputs: datos (diccionario devuelto por consultar).
    Return: lista de pares (nombre del indicador, valor) para la hoja Resumen.
    Qué hace: calcula ticket, variación, porcentaje online y cumplimiento de la meta.
    """
    venta, pedidos = datos["venta"], datos["pedidos"]
    meta = datos["sucursales"]["meta"].sum()
    anterior = datos["venta_anterior"]
    return [
        ("Venta del mes", venta),
        ("Variación contra el mes anterior", venta / anterior - 1 if anterior else None),
        ("Pedidos", pedidos),
        ("Ticket promedio", venta / pedidos),
        ("Porcentaje online", datos["venta_online"] / venta),
        ("Meta del mes", meta),
        ("Cumplimiento de la meta", venta / meta if meta else None),
        ("Sucursales bajo la meta", int((datos["sucursales"]["cumplimiento"] < 1).sum())),
    ]


def dar_formato(hoja, formatos, fila_encabezado=1):
    """
    Inputs: hoja (openpyxl), formatos (diccionario letra de columna -> formato de número)
            y fila_encabezado (int).
    Return: None.
    Qué hace: encabezado en negrita con color, anchos de columna y formato de números.
    """
    for celda in hoja[fila_encabezado]:
        celda.font = Font(bold=True)
        celda.fill = ENCABEZADO
    for letra, ancho in zip("ABCDEF", (34, 16, 16, 12, 14, 14)):
        hoja.column_dimensions[letra].width = ancho
    for letra, formato in formatos.items():
        for celda in hoja[letra][fila_encabezado:]:
            celda.number_format = formato


def escribir_excel(ruta, inicio, indicadores, sucursales, productos):
    """
    Inputs: ruta (Path) del archivo, inicio (date) del mes, indicadores, sucursales y productos.
    Return: None.
    Qué hace: escribe tres hojas con formato, pinta de rojo las sucursales bajo la meta
              y agrega un gráfico de barras con el cumplimiento de cada una.
    """
    resumen = pd.DataFrame(indicadores, columns=["Indicador", "Valor"])
    with pd.ExcelWriter(ruta, engine="openpyxl") as libro:
        resumen.to_excel(libro, sheet_name="Resumen", index=False, startrow=2)
        sucursales.to_excel(libro, sheet_name="Sucursales", index=False)
        productos.to_excel(libro, sheet_name="Top productos", index=False)

        hoja = libro.sheets["Resumen"]
        hoja["A1"] = f"Reporte comercial de {inicio:%m-%Y}"
        hoja["A1"].font = Font(bold=True, size=14)
        dar_formato(hoja, {}, fila_encabezado=3)
        for nombre, valor in hoja.iter_rows(min_row=4, max_col=2):
            valor.number_format = "0.0%" if nombre.value in PORCENTAJES else "#,##0"

        hoja = libro.sheets["Sucursales"]
        dar_formato(hoja, {"B": "#,##0", "C": "#,##0", "D": "#,##0", "E": "0.0%"})
        for fila in hoja.iter_rows(min_row=2):
            if fila[4].value is not None and fila[4].value < 1:
                for celda in fila:
                    celda.fill = ROJO
        grafico = BarChart()
        grafico.type = "bar"
        grafico.title = "Cumplimiento de la meta"
        grafico.add_data(Reference(hoja, min_col=5, min_row=1, max_row=hoja.max_row), titles_from_data=True)
        grafico.set_categories(Reference(hoja, min_col=1, min_row=2, max_row=hoja.max_row))
        grafico.legend = None
        grafico.height, grafico.width = 9, 16
        hoja.add_chart(grafico, "G2")

        dar_formato(libro.sheets["Top productos"], {"C": "#,##0", "D": "#,##0"})


def formatear(nombre, valor):
    """
    Inputs: nombre del indicador y su valor.
    Return: texto para mostrar en la terminal (porcentaje o número con puntos de miles).
    Qué hace: decide el formato según el tipo de indicador.
    """
    if valor is None:
        return "sin dato"
    if nombre in PORCENTAJES:
        return f"{valor:.1%}".replace(".", ",")
    return f"{valor:,.0f}".replace(",", ".")


def main():
    """
    Inputs: ninguno.
    Return: None.
    Qué hace: lee el mes, consulta, calcula, escribe el Excel y deja registro en un log.
    """
    SALIDA.mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.FileHandler(SALIDA / "reporte.log"), logging.StreamHandler()])
    inicio, fin = rango_del_mes(leer_argumentos().mes)
    motor = create_engine(os.environ.get("DB_URL", URL_LOCAL))
    datos = consultar(motor, inicio, fin)
    if datos["pedidos"] == 0:
        logging.warning("No hay ventas entre %s y %s; no se genera el reporte", inicio, fin)
        return
    indicadores = calcular_indicadores(datos)
    ruta = SALIDA / f"reporte_{inicio:%Y-%m}.xlsx"
    escribir_excel(ruta, inicio, indicadores, datos["sucursales"], datos["productos"])
    for nombre, valor in indicadores:
        logging.info("%-34s %s", nombre, formatear(nombre, valor))
    logging.info("Reporte guardado en %s", ruta)


if __name__ == "__main__":
    main()
