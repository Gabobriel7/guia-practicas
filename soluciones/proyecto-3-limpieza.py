"""
Proyecto 3: limpieza de la exportación "sucia" de ventas de Comercial Copihue (datos ficticios).
Solución de referencia. Mírala después de intentar el proyecto: hay muchas formas correctas.

Uso, desde la carpeta de la guía y con el entorno virtual activo:
    python soluciones/proyecto-3-limpieza.py
Escribe salidas/ventas_limpias.csv y salidas/devoluciones.csv, y muestra un reporte de calidad.
"""
import unicodedata
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
ENTRADA = RAIZ / "datos" / "ventas_sucias.csv"
PRODUCTOS = RAIZ / "datos" / "tienda" / "productos.csv"
SUCURSALES = RAIZ / "datos" / "tienda" / "sucursales.csv"
SALIDA = RAIZ / "salidas"
CANTIDAD_MAXIMA = 60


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
    Return: Series de fechas (datetime); NaT si alguna no se pudo leer.
    Qué hace: prueba cada formato por separado y se queda con el primero que funciona.
              Es más seguro que dejar que pandas adivine si 01/10 es enero o octubre.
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
    Inputs: datos (DataFrame leído con leer), productos y sucursales (DataFrames de la tienda).
    Return: (limpias, devoluciones, reporte) donde reporte es un diccionario con los conteos.
    Qué hace: aplica las reglas de limpieza en orden y cuenta cada problema encontrado,
              porque un informe de calidad es parte del entregable.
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
    reporte["cantidad_vacia"] = int(datos["cantidad"].isna().sum())
    reporte["cantidad_negativa"] = int((datos["cantidad"] < 0).sum())
    reporte["cantidad_atipica"] = int((datos["cantidad"] > CANTIDAD_MAXIMA).sum())

    devoluciones = datos[datos["cantidad"] < 0].copy()
    devoluciones["cantidad"] = devoluciones["cantidad"].abs()
    limpias = datos[datos["cantidad"].between(1, CANTIDAD_MAXIMA)].copy()
    limpias["cantidad"] = limpias["cantidad"].astype(int)
    limpias["monto"] = limpias["cantidad"] * limpias["precio_unitario"] * (1 - limpias["descuento"])
    reporte["filas_limpias"] = len(limpias)
    reporte["venta_limpia"] = round(limpias["monto"].sum())
    return limpias, devoluciones, reporte


def main():
    """
    Inputs: ninguno.
    Return: None.
    Qué hace: lee, limpia, guarda los resultados y muestra el reporte de calidad.
    """
    productos = pd.read_csv(PRODUCTOS)
    sucursales = pd.read_csv(SUCURSALES)
    limpias, devoluciones, reporte = limpiar(leer(ENTRADA), productos, sucursales)
    SALIDA.mkdir(exist_ok=True)
    limpias.to_csv(SALIDA / "ventas_limpias.csv", index=False)
    devoluciones.to_csv(SALIDA / "devoluciones.csv", index=False)
    for clave, valor in reporte.items():
        print(f"{clave:28} {valor:>12,}".replace(",", "."))
    print("\nVenta por sucursal (octubre a diciembre de 2025):")
    resumen = limpias.groupby("sucursal")["monto"].sum().sort_values(ascending=False).round()
    print(resumen.map(lambda x: f"${x:,.0f}".replace(",", ".")).to_string())


if __name__ == "__main__":
    main()
