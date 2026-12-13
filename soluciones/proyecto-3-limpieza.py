"""
Proyecto 3: limpieza de la exportación "sucia" de ventas de Comercial Copihue (datos ficticios).
Solución de referencia. Mírala después de intentar el proyecto: hay muchas formas correctas.
Es el mismo script de la guía paso a paso, con las rutas de la carpeta de la guía.

Uso, desde la carpeta de la guía y con el entorno virtual activo:
    python soluciones/proyecto-3-limpieza.py
Escribe salidas/ventas_limpias.csv, salidas/devoluciones.csv y salidas/apartadas.csv,
muestra el informe de calidad y cuadra con PostgreSQL si la base está encendida.
"""
import os
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError

RAIZ = Path(__file__).resolve().parent.parent
ENTRADA = RAIZ / "datos" / "ventas_sucias.csv"
PRODUCTOS = RAIZ / "datos" / "tienda" / "productos.csv"
SUCURSALES = RAIZ / "datos" / "tienda" / "sucursales.csv"
SALIDA = RAIZ / "salidas"
CANTIDAD_MAXIMA = 60
URL_BASE = os.environ.get("DB_URL", "postgresql+psycopg://postgres:practica@localhost:5432/tienda")
SQL_VERDAD = text("""
    SELECT count(*)
    FROM ventas_detalle
    WHERE canal = 'Tienda' AND estado <> 'Cancelado'
      AND fecha BETWEEN '2025-10-01' AND '2025-12-31'
""")


def normalizar(texto):
    """
    Inputs: texto (str).
    Return: el texto en minúsculas, sin tildes y sin espacios de más.
    Qué hace: deja comparables "  VIÑA DEL MAR", "Vina del Mar" y "viña del mar".
    """
    sin_tildes = "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")
    return " ".join(sin_tildes.lower().split())


def leer(ruta):
    """
    Inputs: ruta (Path) del CSV exportado.
    Return: DataFrame con todo como texto y columnas con nombres simples.
    Qué hace: lee el archivo como lo deja Excel en Chile (punto y coma, UTF-8 con BOM)
              sin dejar que pandas adivine tipos, para no perder información al leer.
    """
    datos = pd.read_csv(ruta, sep=";", encoding="utf-8-sig", dtype=str, keep_default_na=False)
    datos.columns = ["fecha", "pedido_id", "sucursal", "producto", "categoria", "cantidad",
                     "precio_unitario", "descuento", "vendedor"]
    return datos


def convertir_fechas(columna):
    """
    Inputs: columna (Series de texto) con fechas en tres formatos.
    Return: Series de fechas; NaT donde ningún formato funcionó.
    Qué hace: prueba cada formato por separado y se queda con el primero que funciona.
    """
    iso = pd.to_datetime(columna, format="%Y-%m-%d", errors="coerce")
    barras = pd.to_datetime(columna, format="%d/%m/%Y", errors="coerce")
    guiones = pd.to_datetime(columna, format="%d-%m-%Y", errors="coerce")
    return iso.fillna(barras).fillna(guiones)


def convertir_descuento(texto):
    """
    Inputs: texto (str) como "10%", "0,1", "0.1" o vacío.
    Return: el descuento como proporción (0.1).
    Qué hace: entiende los cuatro formatos que aparecen en la exportación.
    """
    texto = texto.strip()
    if texto == "":
        return 0.0
    if texto.endswith("%"):
        return float(texto[:-1]) / 100
    return float(texto.replace(",", "."))


def limpiar(datos, productos, sucursales):
    """
    Inputs: datos (DataFrame de leer), productos y sucursales (DataFrames de los maestros).
    Return: (limpias, devoluciones, apartadas, reporte); reporte es un diccionario con los conteos.
    Qué hace: aplica las reglas de limpieza en orden, clasifica cada fila con un motivo
              y cuenta cada problema, porque el informe de calidad es parte del entregable.
    """
    reporte = {"filas_leidas": len(datos)}
    reporte["duplicadas"] = int(datos.duplicated().sum())
    datos = datos.drop_duplicates().copy()

    datos["fecha"] = convertir_fechas(datos["fecha"])
    reporte["fechas_invalidas"] = int(datos["fecha"].isna().sum())

    canonicas = {normalizar(c): c for c in sucursales["ciudad"]}
    datos["sucursal"] = datos["sucursal"].map(lambda s: canonicas.get(normalizar(s), "REVISAR"))
    reporte["sucursales_sin_reconocer"] = int((datos["sucursal"] == "REVISAR").sum())

    datos["producto"] = datos["producto"].str.split().str.join(" ")
    categoria_por_nombre = dict(zip(productos["nombre"], productos["categoria"]))
    vacias = datos["categoria"] == ""
    reporte["categorias_completadas"] = int(vacias.sum())
    datos.loc[vacias, "categoria"] = datos.loc[vacias, "producto"].map(categoria_por_nombre)

    datos["precio_unitario"] = datos["precio_unitario"].str.replace("$", "").str.replace(".", "").astype(int)
    datos["descuento"] = datos["descuento"].map(convertir_descuento)
    datos["vendedor"] = datos["vendedor"].replace("", "Sin registro")
    datos["pedido_id"] = datos["pedido_id"].astype(int)
    datos["cantidad"] = pd.to_numeric(datos["cantidad"], errors="coerce")

    condiciones = [
        datos["cantidad"].isna(),
        datos["cantidad"] < 0,
        ~datos["cantidad"].between(1, CANTIDAD_MAXIMA),
    ]
    datos["motivo"] = np.select(condiciones, ["sin cantidad", "devolución", "cantidad atípica"], default="OK")
    conteo = datos["motivo"].value_counts()
    reporte["cantidad_vacia"] = int(conteo.get("sin cantidad", 0))
    reporte["cantidad_negativa"] = int(conteo.get("devolución", 0))
    reporte["cantidad_atipica"] = int(conteo.get("cantidad atípica", 0))

    devoluciones = datos[datos["motivo"] == "devolución"].drop(columns="motivo")
    devoluciones["cantidad"] = devoluciones["cantidad"].abs().astype(int)
    apartadas = datos[datos["motivo"].isin(["sin cantidad", "cantidad atípica"])].copy()
    limpias = datos[datos["motivo"] == "OK"].drop(columns="motivo")
    limpias["cantidad"] = limpias["cantidad"].astype(int)
    limpias["monto"] = limpias["cantidad"] * limpias["precio_unitario"] * (1 - limpias["descuento"])
    reporte["filas_limpias"] = len(limpias)
    reporte["venta_limpia"] = round(limpias["monto"].sum())
    return limpias, devoluciones, apartadas, reporte


def validar(limpias):
    """
    Inputs: limpias (DataFrame con las filas que siguen).
    Return: None; si algo que debería ser cierto no lo es, se detiene con un AssertionError.
    Qué hace: comprueba que la limpieza dejó lo que promete antes de guardar nada.
    """
    assert limpias["fecha"].notna().all(), "Quedaron fechas sin convertir"
    assert (limpias["sucursal"] != "REVISAR").all(), "Hay sucursales sin reconocer"
    assert limpias["categoria"].notna().all(), "Hay categorías sin completar"
    assert limpias["cantidad"].between(1, CANTIDAD_MAXIMA).all(), "Hay cantidades fuera de rango"
    assert limpias["fecha"].between("2025-10-01", "2025-12-31").all(), "Hay fechas fuera del trimestre"


def contar_en_la_base():
    """
    Inputs: ninguno (usa URL_BASE).
    Return: cantidad de líneas de venta en tienda, no canceladas, del cuarto trimestre de 2025.
    Qué hace: consulta la fuente confiable contra la que se cuadra el archivo.
    """
    with create_engine(URL_BASE).connect() as conexion:
        return conexion.execute(SQL_VERDAD).scalar_one()


def main():
    """
    Inputs: ninguno.
    Return: None.
    Qué hace: lee, limpia, valida, guarda los tres archivos, muestra el informe y cuadra.
    """
    productos = pd.read_csv(PRODUCTOS)
    sucursales = pd.read_csv(SUCURSALES)
    limpias, devoluciones, apartadas, reporte = limpiar(leer(ENTRADA), productos, sucursales)
    validar(limpias)
    SALIDA.mkdir(exist_ok=True)
    limpias.to_csv(SALIDA / "ventas_limpias.csv", index=False)
    devoluciones.to_csv(SALIDA / "devoluciones.csv", index=False)
    apartadas.to_csv(SALIDA / "apartadas.csv", index=False)
    for clave, valor in reporte.items():
        print(f"{clave:28} {valor:>12,}".replace(",", "."))

    separadas = len(devoluciones) + len(apartadas)
    try:
        en_la_base = contar_en_la_base()
    except OperationalError:
        print("\nNo se pudo conectar a PostgreSQL; enciende la base para cuadrar (docker compose up -d).")
        return
    resultado = "cuadra" if len(limpias) + separadas == en_la_base else "NO CUADRA"
    print(f"\nCuadratura: {len(limpias)} limpias + {separadas} separadas = {len(limpias) + separadas}."
          f" La base tiene {en_la_base}: {resultado}.")


if __name__ == "__main__":
    main()
