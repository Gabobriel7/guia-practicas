"""
Calcula con pandas los "resultados esperados" de los ejercicios que no se pueden ejecutar
desde aquí (Excel y Power BI). La guía los muestra para que compares tu respuesta.
rellenar.py los escribe donde la página tenga <span data-valor="clave"></span>.
"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
TIENDA = RAIZ / "datos" / "tienda"


def pesos(valor):
    """
    Inputs: valor (número).
    Return: texto con formato chileno, por ejemplo $1.234.567.
    Qué hace: redondea al peso como PostgreSQL y Excel (,5 hacia arriba; round() de Python
              redondea al par y daría un peso de diferencia) y usa punto como separador de miles.
    """
    from decimal import ROUND_HALF_UP, Decimal
    entero_redondeado = int(Decimal(repr(float(valor))).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    return "$" + f"{entero_redondeado:,}".replace(",", ".")


def porcentaje(valor, decimales=1):
    """
    Inputs: valor (proporción, 0.153 = 15,3%), decimales (int).
    Return: texto como 15,3%.
    Qué hace: multiplica por 100 y usa coma decimal.
    """
    return f"{valor * 100:.{decimales}f}%".replace(".", ",")


def entero(valor):
    """
    Inputs: valor (número).
    Return: texto con separador de miles, por ejemplo 21.968.
    Qué hace: formato chileno para cantidades.
    """
    return f"{round(valor):,}".replace(",", ".")


def cargar():
    """
    Inputs: ninguno.
    Return: DataFrame con una fila por producto vendido y columnas de pedido, producto y sucursal.
    Qué hace: une los CSV de la tienda y calcula monto (venta neta) y costo de cada línea.
    """
    pedidos = pd.read_csv(TIENDA / "pedidos.csv", parse_dates=["fecha"])
    detalle = pd.read_csv(TIENDA / "detalle_pedido.csv")
    productos = pd.read_csv(TIENDA / "productos.csv")
    sucursales = pd.read_csv(TIENDA / "sucursales.csv")
    v = (detalle.merge(pedidos, on="pedido_id")
         .merge(productos[["producto_id", "nombre", "categoria", "subcategoria", "costo_unitario"]], on="producto_id")
         .merge(sucursales[["sucursal_id", "region"]].rename(columns={"region": "region_sucursal"}), on="sucursal_id"))
    v["monto"] = v["cantidad"] * v["precio_unitario"] * (1 - v["descuento"])
    v["costo"] = v["cantidad"] * v["costo_unitario"]
    return v


def calcular():
    """
    Inputs: ninguno.
    Return: diccionario clave -> texto ya formateado.
    Qué hace: calcula todos los valores que piden las páginas de Excel y Power BI.
    """
    v = cargar()
    e = v[v["estado"] == "Entregado"]
    v26 = v[v["fecha"].dt.year == 2026]
    e26 = e[e["fecha"].dt.year == 2026]
    productos = pd.read_csv(TIENDA / "productos.csv")
    metas = pd.read_csv(TIENDA / "metas.csv", parse_dates=["mes"])
    valores = {
        "venta_2025": pesos(e.loc[e["fecha"].dt.year == 2025, "monto"].sum()),
        "venta_2026": pesos(e26["monto"].sum()),
        "pedidos_total": entero(v["pedido_id"].nunique()),
        "lineas_total": entero(len(v)),
    }
    valores.update(valores_excel(v26, e26, productos, metas))
    valores.update(valores_proyecto2(e26, metas))
    valores.update(valores_sucios(productos))
    valores.update(valores_powerbi(v, e, metas))
    return valores


def valores_powerbi(v, e, metas):
    """
    Inputs: todas las líneas (v), las entregadas (e) y las metas.
    Return: diccionario con lo que deben mostrar las medidas DAX de las páginas de Power BI.
    Qué hace: replica cada medida con pandas, incluida la comparación con el año anterior
              hasta la última fecha con ventas (30 de noviembre).
    """
    anio = e["fecha"].dt.year
    e25, e26 = e[anio == 2025], e[anio == 2026]
    e25_comparable = e25[e25["fecha"].dt.month <= 11]
    metas_con_ventas = metas[(metas["mes"].dt.year == 2026) & (metas["mes"].dt.month <= 11)]
    venta26, venta25 = e26["monto"].sum(), e25["monto"].sum()
    online26 = e26.loc[e26["canal"] != "Tienda", "monto"].sum()
    antofa = e[e["sucursal_id"] == 8]
    antofa26 = antofa.loc[antofa["fecha"].dt.year == 2026, "monto"].sum()
    antofa25 = antofa.loc[(antofa["fecha"].dt.year == 2025) & (antofa["fecha"].dt.month <= 11), "monto"].sum()
    margen = lambda df: (df["monto"].sum() - df["costo"].sum()) / df["monto"].sum()
    herr26 = e26.loc[e26["categoria"] == "Herramientas", "monto"].sum()
    nov26 = e26.loc[e26["fecha"].dt.month == 11, "monto"].sum()
    nov25 = e25.loc[e25["fecha"].dt.month == 11, "monto"].sum()
    crecimiento = (e26.groupby("sucursal_id")["monto"].sum()
                   .sub(e25_comparable.groupby("sucursal_id")["monto"].sum(), fill_value=0))
    return {
        "pbi_pedidos_2025": entero(e25["pedido_id"].nunique()),
        "pbi_pedidos_total": entero(e["pedido_id"].nunique()),
        "pbi_margen_total": porcentaje(margen(e)),
        "pbi_herr_venta_2026": pesos(herr26),
        "pbi_cumpl_herr_enganoso": porcentaje(herr26 / metas_con_ventas["meta_venta"].sum()),
        "pbi_electro_margen_2026": porcentaje(margen(e26[e26["categoria"] == "Electrohogar"])),
        "pbi_nov_venta": pesos(nov26),
        "pbi_nov_aa": pesos(nov25),
        "pbi_nov_meta": pesos(metas.loc[metas["mes"] == "2026-11-01", "meta_venta"].sum()),
        "pbi_crec_pesos": pesos(crecimiento.sum()),
        "pbi_aporte_online": porcentaje(crecimiento[10] / crecimiento.sum()),
        "pbi_aporte_pmontt": porcentaje(crecimiento[9] / crecimiento.sum()),
        "pbi_venta_total": pesos(e["monto"].sum()),
        "pbi_lineas": entero(len(v)),
        "pbi_venta_2026": pesos(venta26),
        "pbi_venta_2025": pesos(venta25),
        "pbi_venta_aa_comparable": pesos(e25_comparable["monto"].sum()),
        "pbi_crec_comparable": porcentaje(venta26 / e25_comparable["monto"].sum() - 1),
        "pbi_crec_enganoso": porcentaje(venta26 / venta25 - 1),
        "pbi_pedidos_2026": entero(e26["pedido_id"].nunique()),
        "pbi_ticket_2026": pesos(venta26 / e26["pedido_id"].nunique()),
        "pbi_margen_2026": porcentaje(margen(e26)),
        "pbi_margen_2025": porcentaje(margen(e25)),
        "pbi_online_2026": porcentaje(online26 / venta26),
        "pbi_clientes_2026": entero(e26["cliente_id"].nunique()),
        "pbi_meta_2026": pesos(metas_con_ventas["meta_venta"].sum()),
        "pbi_cumpl_2026": porcentaje(venta26 / metas_con_ventas["meta_venta"].sum()),
        "pbi_antofa_crec": porcentaje(antofa26 / antofa25 - 1),
        "pbi_herramientas_pct": porcentaje(e26.loc[e26["categoria"] == "Herramientas", "monto"].sum() / venta26),
        "pbi_cancelados_lineas": entero((v["estado"] == "Cancelado").sum()),
    }


def indicadores_mes(e26, metas, mes):
    """
    Inputs: líneas entregadas de 2026 (e26), metas y el número del mes (2 a 11).
    Return: diccionario con los nueve indicadores de la hoja Resumen del Proyecto 2, ya formateados.
    Qué hace: replica el reporte para otro mes, para comprobar que se actualiza al cambiar B1.
    """
    actual = e26[e26["fecha"].dt.month == mes]
    anterior = e26[e26["fecha"].dt.month == mes - 1]
    metas_mes = metas[(metas["mes"].dt.year == 2026) & (metas["mes"].dt.month == mes)]
    venta, venta_anterior = actual["monto"].sum(), anterior["monto"].sum()
    pedidos = actual["pedido_id"].nunique()
    meta = metas_mes["meta_venta"].sum()
    por_sucursal = actual.groupby("sucursal_id")["monto"].sum()
    bajo_meta = sum(por_sucursal.get(s, 0) < m for s, m in metas_mes[["sucursal_id", "meta_venta"]].itertuples(index=False))
    return {
        "venta": pesos(venta),
        "anterior": pesos(venta_anterior),
        "var": porcentaje(venta / venta_anterior - 1),
        "pedidos": entero(pedidos),
        "ticket": pesos(venta / pedidos),
        "online": porcentaje(actual.loc[actual["canal"] != "Tienda", "monto"].sum() / venta),
        "meta": pesos(meta),
        "cumpl": porcentaje(venta / meta),
        "bajo_meta": entero(bajo_meta),
    }


def valores_proyecto2(e26, metas):
    """
    Inputs: líneas entregadas de 2026 (e26) y metas.
    Return: diccionario con los valores de control de la guía paso a paso del Proyecto 2.
    Qué hace: octubre completo (para probar el cambio de mes), las líneas de noviembre (para
              detectar si se contaron líneas en vez de pedidos), el top de productos, la
              categoría Herramientas y el cumplimiento de las sucursales extremas en noviembre.
    """
    valores = {f"p2_oct_{clave}": valor for clave, valor in indicadores_mes(e26, metas, 10).items()}
    nov = e26[e26["fecha"].dt.month == 11]
    por_producto = nov.groupby("nombre")["monto"].sum().sort_values(ascending=False)
    por_categoria = nov.groupby("categoria")["monto"].sum()
    metas_nov = metas[metas["mes"] == "2026-11-01"].set_index("sucursal_id")["meta_venta"]
    cumplimiento = nov.groupby("sucursal_id")["monto"].sum().reindex(metas_nov.index, fill_value=0) / metas_nov
    valores.update({
        "p2_lineas_nov": entero(len(nov)),
        "p2_nov_top1": f"{por_producto.index[0]}, con {pesos(por_producto.iloc[0])}",
        "p2_nov_herr": pesos(por_categoria["Herramientas"]),
        "p2_nov_herr_pct": porcentaje(por_categoria["Herramientas"] / por_categoria.sum()),
        "p2_nov_cumpl_pmontt": porcentaje(cumplimiento[9]),
        "p2_nov_cumpl_temuco": porcentaje(cumplimiento[7]),
    })
    return valores


def valores_excel(v26, e26, productos, metas):
    """
    Inputs: líneas de 2026 (todas y entregadas), productos y metas.
    Return: diccionario con los resultados esperados de las páginas de Excel y del Proyecto 2.
    Qué hace: reproduce con pandas lo que el estudiante calcula con fórmulas y tablas dinámicas.
    """
    margen = 1 - productos["costo_unitario"] / productos["precio_lista"]
    mes = lambda df, m: df[df["fecha"].dt.month == m]
    nov, octu = mes(e26, 11), mes(e26, 10)
    conce_oct = mes(e26[e26["sucursal_id"] == 5], 10)["monto"].sum()
    meta_conce_oct = metas[(metas["sucursal_id"] == 5) & (metas["mes"] == "2026-10-01")]["meta_venta"].sum()
    meta_nov = metas[metas["mes"] == "2026-11-01"]["meta_venta"].sum()
    por_cat = e26.groupby("categoria")["monto"].sum()
    matriz = e26.groupby(["region_sucursal", "categoria"])["monto"].sum()
    region_max, cat_max = matriz.idxmax()
    por_producto = e26.groupby("nombre")["monto"].sum().sort_values(ascending=False)
    venta_mes = e26.groupby(e26["fecha"].dt.month)["monto"].sum()
    meta_mes = metas[metas["mes"].dt.month <= 11].groupby(metas["mes"].dt.month)["meta_venta"].sum()
    devueltas = (v26["estado"] == "Devuelto").sum()
    return {
        "ex_max_region_cat": f"{region_max} en {cat_max}, con {pesos(matriz.max())}",
        "ex_top1_producto": f"{por_producto.index[0]}, con {pesos(por_producto.iloc[0])}",
        "ex_meses_bajo_meta": entero((venta_mes < meta_mes).sum()),
        "ex_lineas_devueltas": entero(devueltas),
        "ex_pct_devueltas": porcentaje(devueltas / len(v26)),
        "ex_total_todas": pesos(v26["monto"].sum()),
        "ex_lineas_2026": entero(len(v26)),
        "ex_lineas_electro": entero((v26["categoria"] == "Electrohogar").sum()),
        "ex_metro_marzo": pesos(mes(e26[e26["region_sucursal"] == "Metropolitana"], 3)["monto"].sum()),
        "ex_valpo_oct": pesos(mes(e26[e26["region_sucursal"] == "Valparaíso"], 10)["monto"].sum()),
        "ex_conce_oct": pesos(conce_oct),
        "ex_conce_oct_pct": porcentaje(conce_oct / meta_conce_oct),
        "ex_margen_bajo_30": entero((margen < 0.30).sum()),
        "ex_desc_alto": entero((v26["descuento"] > 0.10).sum()),
        "ex_nov_web": pesos(nov[nov["canal"] == "Web"]["monto"].sum()),
        "ex_pct_herramientas": porcentaje(por_cat["Herramientas"] / por_cat.sum()),
        "p2_venta_nov": pesos(nov["monto"].sum()),
        "p2_venta_oct": pesos(octu["monto"].sum()),
        "p2_var_mes": porcentaje(nov["monto"].sum() / octu["monto"].sum() - 1),
        "p2_pedidos_nov": entero(nov["pedido_id"].nunique()),
        "p2_ticket_nov": pesos(nov["monto"].sum() / nov["pedido_id"].nunique()),
        "p2_online_nov": porcentaje(nov[nov["canal"] != "Tienda"]["monto"].sum() / nov["monto"].sum()),
        "p2_meta_nov": pesos(meta_nov),
        "p2_cumpl_nov": porcentaje(nov["monto"].sum() / meta_nov),
        "p2_bajo_meta_nov": entero(sum(
            nov[nov["sucursal_id"] == s]["monto"].sum() < m
            for s, m in metas[metas["mes"] == "2026-11-01"][["sucursal_id", "meta_venta"]].itertuples(index=False))),
    }


def valores_sucios(productos):
    """
    Inputs: productos (DataFrame), para completar categorías.
    Return: diccionario con los conteos del archivo ventas_sucias.csv.
    Qué hace: usa la solución de referencia del Proyecto 3, así la página de limpieza en
              Excel y el proyecto en pandas muestran exactamente los mismos números.
    """
    import importlib.util
    ruta = RAIZ / "soluciones" / "proyecto-3-limpieza.py"
    spec = importlib.util.spec_from_file_location("limpieza", ruta)
    limpieza = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(limpieza)
    crudo = limpieza.leer(limpieza.ENTRADA)
    sucursales = pd.read_csv(TIENDA / "sucursales.csv")
    limpias, devoluciones, revisar, rep = limpieza.limpiar(crudo, productos, sucursales)
    v = cargar()
    verdad = v[(v["canal"] == "Tienda") & (v["estado"] != "Cancelado")
               & v["fecha"].between("2025-10-01", "2025-12-31")]
    apartadas = rep["cantidad_vacia"] + rep["cantidad_negativa"] + rep["cantidad_atipica"]
    return {
        "su_filas": entero(rep["filas_leidas"]),
        "su_duplicadas": entero(rep["duplicadas"]),
        "su_sin_duplicados": entero(rep["filas_leidas"] - rep["duplicadas"]),
        "su_variantes_sucursal": entero(crudo["sucursal"].nunique()),
        "su_cantidad_vacia": entero(rep["cantidad_vacia"]),
        "su_negativas": entero(rep["cantidad_negativa"]),
        "su_atipicas": entero(rep["cantidad_atipica"]),
        "su_categoria_vacia": entero(rep["categorias_completadas"]),
        "su_apartadas": entero(apartadas),
        "su_filas_limpias": entero(rep["filas_limpias"]),
        "su_venta_limpia": pesos(rep["venta_limpia"]),
        "su_verdad_lineas": entero(len(verdad)),
        "su_verdad_venta": pesos(verdad["monto"].sum()),
        "su_devoluciones": entero(len(devoluciones)),
        "su_revisar": entero(len(revisar)),
        "su_santiago": pesos(limpias.loc[limpias["sucursal"] == "Santiago", "monto"].sum()),
    }
