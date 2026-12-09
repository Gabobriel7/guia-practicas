"""
Rellena los resultados de los ejercicios ejecutando el código de verdad, para que lo
que muestra la guía sea exactamente lo que vas a ver cuando lo hagas tú.

Qué busca en cada página .html:
  <pre><code class="language-sql" data-ejecutar>...</code></pre>
      Corre la consulta en el PostgreSQL de compose.yaml y pone la tabla de resultado
      justo debajo. Opciones: data-ejecutar="filas=20" (mostrar más filas),
      "error" (se espera un error y se muestra), "psql" (lo corre con psql, sirve para \\d).
  <pre><code class="language-python" data-ejecutar>...</code></pre>
      Corre el código e inserta lo que imprime. Los bloques de una página comparten
      variables, como en un notebook. Opciones: "oculto" (no muestra salida),
      "error" (se espera un error), "grafico=nombre.png" (guarda la figura en assets/img/).
  <span data-valor="clave"></span>
      Escribe un valor calculado en herramientas/valores.py.
  <!--preparar-sql: SENTENCIAS -->
      SQL que se corre antes de los bloques de esa página y no se muestra.

Uso, desde la raíz del repositorio, con el contenedor encendido y el entorno virtual activo:
  python herramientas/rellenar.py                    todas las páginas
  python herramientas/rellenar.py sql/2-*.html       solo algunas
"""
import ast
import contextlib
import datetime as dt
import decimal
import html
import io
import os
import re
import subprocess
import sys
import traceback
import warnings
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BLOQUE = re.compile(
    r'(<pre(?: [^>]*)?><code class="language-(sql|python)" data-ejecutar(?:="([^"]*)")?>)(.*?)(</code></pre>)'
    r'(\s*<!--resultado-->.*?<!--/resultado-->)?', re.S)
VALOR = re.compile(r'(<span data-valor="([\w.-]+)"[^>]*>)(.*?)(</span>)', re.S)
PREPARAR = re.compile(r"<!--preparar-sql:(.*?)-->", re.S)
CONEXION = "host=localhost port=5432 dbname=tienda user=postgres password=practica"
FILAS_POR_DEFECTO = 10


def opciones(texto):
    """
    Inputs: texto (str) del atributo data-ejecutar, por ejemplo "filas=20 error".
    Return: diccionario con las opciones, por ejemplo {"filas": "20", "error": True}.
    Qué hace: separa por espacios; lo que tiene = queda como clave y valor.
    """
    salida = {}
    for parte in (texto or "").split():
        clave, _, valor = parte.partition("=")
        salida[clave] = valor if valor else True
    return salida


def celda(valor):
    """
    Inputs: valor devuelto por PostgreSQL (int, Decimal, date, str, None, ...).
    Return: (texto_html, es_numero).
    Qué hace: lo muestra como lo verías en psql: NULL visible, fechas ISO, booleanos true/false.
    """
    if valor is None:
        return '<span class="nulo">NULL</span>', False
    if isinstance(valor, bool):
        return ("true" if valor else "false"), False
    if isinstance(valor, float) and valor.is_integer():
        return str(int(valor)), True
    if isinstance(valor, (int, float, decimal.Decimal)):
        return html.escape(str(valor)), True
    if isinstance(valor, dt.timedelta):
        return f"{valor.days} days", True
    if isinstance(valor, (dt.date, dt.datetime)):
        return valor.isoformat(), False
    return html.escape(str(valor)), False


def tabla_html(columnas, filas, maximo):
    """
    Inputs: columnas (lista de nombres), filas (lista de tuplas), maximo (int) de filas a mostrar.
    Return: str con el bloque HTML del resultado.
    Qué hace: arma la tabla y avisa cuántas filas hay en total si se muestran menos.
    """
    partes = ['<div class="resultado"><p class="titulo-resultado">Resultado</p><div class="tabla"><table><thead><tr>']
    tipos = []
    for i, _ in enumerate(columnas):
        tipos.append(any(celda(f[i])[1] for f in filas[:maximo]))
    for nombre, es_num in zip(columnas, tipos):
        partes.append(f'<th{" class=num" if es_num else ""}>{html.escape(nombre)}</th>')
    partes.append("</tr></thead><tbody>")
    for fila in filas[:maximo]:
        partes.append("<tr>")
        for valor, es_num in zip(fila, tipos):
            texto, _ = celda(valor)
            partes.append(f'<td{" class=num" if es_num else ""}>{texto}</td>')
        partes.append("</tr>")
    partes.append("</tbody></table></div>")
    total = len(filas)
    if total > maximo:
        partes.append(f'<p class="pie-resultado">Se muestran {maximo} de {total} filas.</p>')
    else:
        partes.append(f'<p class="pie-resultado">{total} fila{"s" if total != 1 else ""}.</p>')
    partes.append("</div>")
    return "".join(partes)


def ejecutar_sql(conexion, codigo, ops):
    """
    Inputs: conexion (psycopg), codigo (str) con una o más sentencias, ops (dict de opciones).
    Return: str con el HTML del resultado del último paso que devolvió algo.
    Qué hace: corre el bloque completo; si devuelve filas arma la tabla, si no muestra el
              mensaje de estado (por ejemplo INSERT 0 3), y si se esperaba un error lo muestra.
    """
    import psycopg
    if ops.get("psql"):
        r = subprocess.run(["docker", "compose", "exec", "-T", "db", "psql", "-U", "postgres", "-d", "tienda"],
                           input=codigo, capture_output=True, text=True, cwd=RAIZ)
        texto = (r.stdout + r.stderr).strip()
        return f'<pre class="salida"><code class="nohighlight">{html.escape(texto)}</code></pre>'
    maximo = int(ops.get("filas", FILAS_POR_DEFECTO)) if ops.get("filas") != "todas" else 10_000
    cur = conexion.cursor()
    try:
        cur.execute(codigo)
    except psycopg.Error as e:
        if not ops.get("error"):
            raise
        mensaje = f"ERROR:  {e.diag.message_primary}"
        if e.diag.message_detail:
            mensaje += f"\nDETAIL:  {e.diag.message_detail}"
        if e.diag.message_hint:
            mensaje += f"\nHINT:  {e.diag.message_hint}"
        return ('<div class="resultado"><p class="titulo-resultado">Lo que responde PostgreSQL</p>'
                f'<pre class="salida"><code class="nohighlight">{html.escape(mensaje)}</code></pre></div>')
    if ops.get("error"):
        raise RuntimeError("Se esperaba un error y la consulta funcionó")
    ultimo = None
    while True:
        if cur.description:
            ultimo = ("tabla", [c.name for c in cur.description], cur.fetchall())
        else:
            ultimo = ("estado", cur.statusmessage, None)
        if not cur.nextset():
            break
    if ultimo[0] == "tabla":
        return tabla_html(ultimo[1], ultimo[2], maximo)
    return ('<div class="resultado"><p class="titulo-resultado">Lo que responde PostgreSQL</p>'
            f'<pre class="salida"><code class="nohighlight">{html.escape(ultimo[1] or "")}</code></pre></div>')


def ejecutar_python(codigo, espacio, ops, nombre_pagina):
    """
    Inputs: codigo (str), espacio (dict de variables compartido por la página),
            ops (dict de opciones), nombre_pagina (str) para los mensajes.
    Return: str con el HTML de la salida (vacío si no imprime nada).
    Qué hace: corre el código como un notebook: si la última línea es una expresión,
              muestra su valor. Puede guardar el gráfico generado.
    """
    import matplotlib.pyplot as plt
    arbol = ast.parse(codigo)
    ultimo = None
    if arbol.body and isinstance(arbol.body[-1], ast.Expr):
        ultimo = ast.Expression(arbol.body.pop().value)
    salida = io.StringIO()
    with contextlib.redirect_stdout(salida), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            exec(compile(arbol, nombre_pagina, "exec"), espacio)
            if ultimo is not None:
                valor = eval(compile(ultimo, nombre_pagina, "eval"), espacio)
                if valor is not None:
                    print(repr(valor))
        except Exception as e:
            if not ops.get("error"):
                raise
            print(f"{type(e).__name__}: {e}")
    texto = salida.getvalue().rstrip()
    partes = []
    if "grafico" in ops:
        destino = RAIZ / "assets" / "img" / ops["grafico"]
        destino.parent.mkdir(parents=True, exist_ok=True)
        figura = plt.gcf()
        titulo = figura.axes[0].get_title() if figura.axes else ""
        figura.savefig(destino, dpi=110, bbox_inches="tight", facecolor="white")
        plt.close("all")
        alt = html.escape(f"Gráfico: {titulo}" if titulo else "Gráfico generado por el código de arriba")
        from PIL import Image
        with Image.open(destino) as imagen:
            ancho, alto = imagen.size
        partes.append(f'<figure><img src="../assets/img/{ops["grafico"]}" alt="{alt}" width="{ancho}" height="{alto}"></figure>')
    if texto and not ops.get("oculto"):
        partes.insert(0, f'<pre class="salida"><code class="nohighlight">{html.escape(texto)}</code></pre>')
    return "".join(partes)


def procesar(ruta, conexion, valores):
    """
    Inputs: ruta (Path) de la página, conexion (psycopg o None), valores (dict).
    Return: (cantidad de bloques ejecutados, lista de errores).
    Qué hace: recorre los bloques de la página en orden, los ejecuta y reescribe el
              archivo solo si algo cambió.
    """
    import matplotlib
    import pandas as pd
    original = ruta.read_text(encoding="utf-8")
    errores, contador = [], 0
    if conexion is not None:
        for preparar in PREPARAR.findall(original):
            conexion.execute(preparar)
    espacio = {"__name__": "__main__"}
    matplotlib.rcParams.update({"figure.figsize": (7.5, 3.8), "font.size": 10, "axes.spines.top": False,
                                "axes.spines.right": False})
    pd.set_option("display.width", 100)
    pd.set_option("display.max_columns", 12)

    def reemplazo(m):
        nonlocal contador
        inicio, lenguaje, crudo_ops, codigo_html, fin = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
        codigo = html.unescape(codigo_html)
        ops = opciones(crudo_ops)
        try:
            if lenguaje == "sql":
                resultado = ejecutar_sql(conexion, codigo, ops)
            else:
                resultado = ejecutar_python(codigo, espacio, ops, ruta.name)
            contador += 1
        except Exception:
            errores.append(f"{ruta.relative_to(RAIZ)}: bloque {lenguaje}\n{codigo.strip()[:300]}\n{traceback.format_exc(limit=2)}")
            return m.group(0)
        return f"{inicio}{codigo_html}{fin}\n<!--resultado-->{resultado}<!--/resultado-->"

    directorio = os.getcwd()
    os.chdir(RAIZ)
    try:
        nuevo = BLOQUE.sub(reemplazo, original)
    finally:
        os.chdir(directorio)

    def poner_valor(m):
        clave = m.group(2)
        if clave not in valores:
            errores.append(f"{ruta.relative_to(RAIZ)}: falta el valor '{clave}' en valores.py")
            return m.group(0)
        return f"{m.group(1)}{valores[clave]}{m.group(4)}"

    nuevo = VALOR.sub(poner_valor, nuevo)
    if nuevo != original:
        ruta.write_text(nuevo, encoding="utf-8")
    return contador, errores


def main():
    """
    Inputs: rutas opcionales en la línea de comandos.
    Return: None (termina con código 1 si hubo errores).
    Qué hace: decide qué páginas procesar, abre la conexión y muestra un resumen.
    """
    import matplotlib
    matplotlib.use("Agg")
    sys.path.insert(0, str(RAIZ / "herramientas"))
    import valores as modulo_valores
    rutas = [RAIZ / a for a in sys.argv[1:]] or sorted(p for p in RAIZ.rglob("*.html") if "herramientas" not in p.parts)
    conexion = None
    if any('class="language-sql" data-ejecutar' in r.read_text(encoding="utf-8") for r in rutas):
        import psycopg
        conexion = psycopg.connect(CONEXION, autocommit=True)
    valores = modulo_valores.calcular()
    todos = []
    for ruta in rutas:
        n, errores = procesar(ruta, conexion, valores)
        todos += errores
        print(f"{ruta.relative_to(RAIZ)}: {n} bloques" + (f", {len(errores)} errores" if errores else ""))
    for e in todos:
        print("\n" + e)
    sys.exit(1 if todos else 0)


if __name__ == "__main__":
    main()
