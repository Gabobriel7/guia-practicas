"""
Genera los datos ficticios de Comercial Copihue, una cadena inventada de tiendas
de hogar y construcción, para practicar SQL, Excel, Python y Power BI.

Todo es inventado: tiendas, productos, marcas, personas y empresas. Cualquier
parecido con la realidad es coincidencia.

Uso:  python generar_datos.py
Escribe en esta misma carpeta: tienda/*.csv, ventas_2026.xlsx, tienda_powerbi.xlsx,
ventas_sucias.csv y ventas_sucias.xlsx. Siempre genera lo mismo porque usa una
semilla fija. Necesita openpyxl solo para los .xlsx (pip install openpyxl).
"""
import csv
import datetime as dt
import random
import unicodedata
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
SEMILLA = 2026
INICIO = dt.date(2025, 1, 1)
FIN = dt.date(2026, 11, 30)

SUCURSALES = [
    (1, "Copihue Santiago Centro", "Santiago", "Metropolitana", "Tienda", "2015-03-02", 1.25),
    (2, "Copihue Maipú", "Maipú", "Metropolitana", "Tienda", "2017-08-14", 1.00),
    (3, "Copihue Puente Alto", "Puente Alto", "Metropolitana", "Tienda", "2019-04-01", 0.95),
    (4, "Copihue Viña del Mar", "Viña del Mar", "Valparaíso", "Tienda", "2016-11-07", 0.95),
    (5, "Copihue Concepción", "Concepción", "Biobío", "Tienda", "2018-05-21", 0.90),
    (6, "Copihue La Serena", "La Serena", "Coquimbo", "Tienda", "2020-09-01", 0.65),
    (7, "Copihue Temuco", "Temuco", "La Araucanía", "Tienda", "2021-03-15", 0.60),
    (8, "Copihue Antofagasta", "Antofagasta", "Antofagasta", "Tienda", "2019-10-10", 0.75),
    (9, "Copihue Puerto Montt", "Puerto Montt", "Los Lagos", "Tienda", "2026-03-02", 0.55),
    (10, "Copihue Online", "Santiago", "Metropolitana", "Online", "2020-06-01", 0.0),
]

CATALOGO = {
    "Herramientas": {
        "Eléctricas": ("Kaltor", [
            ("Taladro percutor 650W", 39990), ("Taladro inalámbrico 18V", 79990),
            ("Esmeril angular 115 mm 850W", 34990), ("Sierra circular 1400W", 69990),
            ("Lijadora orbital 200W", 29990), ("Atornillador inalámbrico 12V", 44990),
            ("Rotomartillo SDS 800W", 99990), ("Caladora 500W", 36990)]),
        "Manuales": ("Raulí", [
            ("Set destornilladores 6 piezas", 6990), ("Martillo carpintero 16 oz", 8990),
            ("Alicate universal 200 mm", 7490), ("Llave ajustable 250 mm", 9990),
            ("Huincha de medir 5 m", 4990), ("Nivel de aluminio 60 cm", 8490),
            ("Serrucho 50 cm", 10990), ("Juego llaves combinadas 12 piezas", 24990)]),
        "Accesorios": ("Copihue", [
            ("Set brocas metal 13 piezas", 9990), ("Disco de corte metal 115 mm", 1290),
            ("Caja de herramientas 48 cm", 15990), ("Guantes de trabajo", 2990),
            ("Lentes de seguridad", 2490)]),
    },
    "Pinturas": {
        "Interior": ("Pewen", [
            ("Pintura látex blanco 1 gal", 14990), ("Pintura látex color 1 gal", 16990),
            ("Esmalte al agua satinado 1 gal", 22990), ("Pintura látex blanco 4 gal", 49990),
            ("Pintura cielo antihongos 1 gal", 18990)]),
        "Exterior": ("Ulmo", [
            ("Pintura fachada 1 gal", 21990), ("Esmalte sintético 1/4 gal", 8990),
            ("Barniz marino 1/4 gal", 12990), ("Impermeabilizante techos 1 gal", 24990)]),
        "Accesorios de pintura": ("Copihue", [
            ("Rodillo antigota 23 cm", 5990), ("Set brochas 3 piezas", 4490),
            ("Cinta de enmascarar 48 mm", 2290), ("Bandeja para pintura", 2990),
            ("Diluyente 1 L", 4990)]),
    },
    "Gasfitería": {
        "Grifería": ("Lenga", [
            ("Monomando cocina", 39990), ("Monomando lavamanos", 29990),
            ("Llave de paso 1/2 pulgada", 5990), ("Ducha teléfono", 12990),
            ("Set de ducha con barra", 34990)]),
        "Cañerías": ("Lenga", [
            ("Tubo PVC sanitario 110 mm 3 m", 9990), ("Tubo de cobre 1/2 pulgada 3 m", 19990),
            ("Tubo PPR 20 mm 4 m", 6990), ("Codo PVC 110 mm", 1490)]),
        "Accesorios de baño y cocina": ("Copihue", [
            ("Teflón 12 mm", 590), ("Sifón lavaplatos", 4990), ("Flexible de agua 40 cm", 2990),
            ("Silicona baño transparente", 3990), ("Desatascador", 3490)]),
    },
    "Electricidad": {
        "Cables": ("Trapial", [
            ("Cable eléctrico 2,5 mm rollo 100 m", 54990), ("Cable eléctrico 1,5 mm rollo 100 m", 36990),
            ("Extensión eléctrica 10 m", 8990), ("Alargador 5 enchufes", 9990)]),
        "Enchufes y protecciones": ("Trapial", [
            ("Enchufe doble", 2490), ("Interruptor simple", 1990), ("Enchufe con USB", 8990),
            ("Automático 16A", 6990), ("Diferencial 25A", 24990)]),
        "Iluminación": ("Copihue", [
            ("Ampolleta LED 9W", 1490), ("Ampolleta LED 12W pack 3", 4990),
            ("Panel LED 60x60", 19990), ("Foco LED solar con sensor", 14990),
            ("Tira LED 5 m", 12990), ("Lámpara de escritorio LED", 16990)]),
    },
    "Jardín": {
        "Riego": ("Nalca", [
            ("Manguera 15 m", 11990), ("Manguera 25 m", 17990), ("Pistola de riego 7 funciones", 5990),
            ("Aspersor oscilante", 9990), ("Programador de riego", 29990)]),
        "Herramientas de jardín": ("Coigüe", [
            ("Pala punta huevo", 12990), ("Rastrillo metálico", 8990), ("Tijera de podar", 9990),
            ("Cortacésped eléctrico 1600W", 119990), ("Desmalezadora eléctrica 500W", 49990)]),
        "Plantas y macetas": ("Nalca", [
            ("Maceta plástica 30 cm", 4990), ("Tierra de hoja 50 L", 6990),
            ("Fertilizante universal 1 kg", 5990), ("Semillas de césped 1 kg", 8990)]),
    },
    "Hogar": {
        "Organización": ("Quillay", [
            ("Caja organizadora 40 L", 8990), ("Repisa flotante 60 cm", 12990),
            ("Zapatera 4 niveles", 19990), ("Perchero de pie", 24990)]),
        "Decoración": ("Quillay", [
            ("Cortina blackout 140x220", 19990), ("Espejo de pared 50x70", 29990),
            ("Alfombra 120x170", 34990), ("Cojín decorativo", 6990)]),
        "Baño": ("Copihue", [
            ("Cortina de baño", 7990), ("Set accesorios de baño 4 piezas", 14990),
            ("Botiquín con espejo", 29990), ("Alfombra de baño", 5990)]),
    },
    "Electrohogar": {
        "Cocina": ("Maqui", [
            ("Hervidor eléctrico 1,7 L", 14990), ("Microondas 20 L", 69990),
            ("Freidora de aire 4 L", 59990), ("Licuadora 600W", 29990),
            ("Cafetera de goteo", 24990), ("Sandwichera", 16990)]),
        "Climatización": ("Huala", [
            ("Calefactor eléctrico 2000W", 29990), ("Estufa a parafina", 89990),
            ("Ventilador de pie 40 cm", 24990), ("Ventilador de torre", 49990),
            ("Termoventilador", 19990), ("Panel calefactor", 59990)]),
        "Aseo": ("Maqui", [
            ("Aspiradora 1200W", 79990), ("Aspiradora robot", 149990),
            ("Hidrolavadora 1400W", 89990), ("Plancha a vapor", 19990)]),
    },
}

DESCONTINUADOS = [("Herramientas", "Eléctricas", "Kaltor", "Taladro percutor 500W", 29990, dt.date(2025, 6, 30)),
                  ("Electrohogar", "Climatización", "Huala", "Estufa a gas licuado", 99990, dt.date(2025, 8, 31))]
NUEVOS = [("Electrohogar", "Climatización", "Huala", "Purificador de aire HEPA", 89990),
          ("Electricidad", "Iluminación", "Copihue", "Ventilador de techo con luz LED", 69990),
          ("Gasfitería", "Grifería", "Lenga", "Termo eléctrico 80 L", 159990)]

MARGEN_CATEGORIA = {"Herramientas": 0.62, "Pinturas": 0.58, "Gasfitería": 0.55, "Electricidad": 0.52,
                    "Jardín": 0.57, "Hogar": 0.50, "Electrohogar": 0.74}
PESO_CATEGORIA = {"Herramientas": 1.1, "Pinturas": 1.0, "Gasfitería": 1.0, "Electricidad": 1.25,
                  "Jardín": 0.8, "Hogar": 0.9, "Electrohogar": 0.75}

TEMPORADA = {
    "Jardín": [1.3, 1.1, 0.8, 0.6, 0.5, 0.4, 0.4, 0.6, 1.1, 1.4, 1.5, 1.4],
    "Pinturas": [1.0, 1.0, 1.0, 0.9, 0.8, 0.7, 0.7, 0.8, 1.1, 1.2, 1.2, 1.1],
    "Cocina": [0.9, 0.9, 0.9, 0.9, 1.0, 1.1, 1.0, 1.0, 1.0, 1.0, 1.2, 1.9],
    "Decoración": [0.9, 0.9, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.1, 1.5],
    "calor": [0.15, 0.15, 0.4, 1.0, 2.3, 2.9, 2.9, 2.0, 0.8, 0.3, 0.15, 0.15],
    "frio": [2.6, 2.3, 1.0, 0.3, 0.1, 0.1, 0.1, 0.1, 0.4, 1.0, 1.9, 2.7],
}
MES_GENERAL = [0.88, 0.84, 0.95, 0.95, 1.0, 1.05, 1.0, 0.97, 1.03, 1.06, 1.08, 1.15]
DIA_TIENDA = [0.82, 0.86, 0.90, 0.95, 1.08, 1.38, 1.00]
DIA_ONLINE = [1.10, 1.05, 1.00, 1.00, 0.95, 0.90, 1.00]
DIAS_CERRADO = {(1, 1), (5, 1), (9, 18), (9, 19), (12, 25)}
CYBER = {dt.date(2025, 6, 2), dt.date(2025, 6, 3), dt.date(2025, 6, 4),
         dt.date(2026, 6, 1), dt.date(2026, 6, 2), dt.date(2026, 6, 3)}
BLACK = {dt.date(2025, 11, 28), dt.date(2025, 11, 29), dt.date(2025, 11, 30),
         dt.date(2026, 11, 27), dt.date(2026, 11, 28), dt.date(2026, 11, 29)}

NOMBRES = ["Camila", "Valentina", "Javiera", "Catalina", "Fernanda", "Constanza", "Francisca", "Daniela",
           "Antonia", "Sofía", "Isidora", "Martina", "Paula", "Carolina", "Andrea", "Claudia", "Patricia",
           "Marcela", "Gabriela", "Lorena", "Ximena", "Rocío", "Josefa", "Florencia", "Macarena",
           "Matías", "Sebastián", "Benjamín", "Vicente", "Martín", "Diego", "Nicolás", "Felipe", "Tomás",
           "Joaquín", "Cristóbal", "Ignacio", "Gonzalo", "Rodrigo", "Andrés", "Pablo", "Jorge", "Luis",
           "Carlos", "Francisco", "Mauricio", "Cristian", "Álvaro", "Eduardo", "Héctor"]
APELLIDOS = ["González", "Muñoz", "Rojas", "Díaz", "Pérez", "Soto", "Contreras", "Silva", "Martínez",
             "Sepúlveda", "Morales", "Rodríguez", "López", "Fuentes", "Hernández", "Torres", "Araya",
             "Flores", "Espinoza", "Valenzuela", "Castillo", "Tapia", "Reyes", "Gutiérrez", "Castro",
             "Pizarro", "Álvarez", "Vásquez", "Sánchez", "Fernández", "Ramírez", "Carrasco", "Gómez",
             "Cortés", "Herrera", "Núñez", "Jara", "Vergara", "Rivera", "Figueroa", "Riquelme", "García",
             "Miranda", "Bravo", "Vera", "Molina", "Vega", "Campos", "Sandoval", "Orellana"]
EMPRESA_TIPO = ["Constructora", "Inmobiliaria", "Servicios", "Comercial", "Mantención", "Remodelaciones"]
EMPRESA_NOMBRE = ["Altamira", "Las Acacias", "Puerto Nuevo", "Cordillera Azul", "Los Aromos", "Bahía Clara",
                  "Monte Verde", "Río Claro", "Los Canelos", "Piedra Roja", "Valle Hermoso", "Cerro Alto",
                  "Las Bandurrias", "El Mirador", "Lomas del Sur", "Brisa Marina"]
COMUNAS = {
    "Metropolitana": ["Santiago", "Maipú", "Puente Alto", "La Florida", "Ñuñoa", "Providencia",
                      "Las Condes", "Pudahuel", "Quilicura", "San Bernardo", "Peñalolén", "Estación Central"],
    "Valparaíso": ["Viña del Mar", "Valparaíso", "Quilpué", "Villa Alemana", "Concón"],
    "Biobío": ["Concepción", "Talcahuano", "Chiguayante", "San Pedro de la Paz", "Hualpén"],
    "Coquimbo": ["La Serena", "Coquimbo", "Ovalle"],
    "La Araucanía": ["Temuco", "Padre Las Casas", "Villarrica"],
    "Antofagasta": ["Antofagasta", "Calama"],
    "Los Lagos": ["Puerto Montt", "Puerto Varas", "Osorno"],
    "Maule": ["Talca", "Curicó"],
    "O'Higgins": ["Rancagua", "San Fernando"],
    "Ñuble": ["Chillán"],
    "Atacama": ["Copiapó"],
    "Magallanes": ["Punta Arenas"],
}
REGION_SUCURSAL = {s[0]: s[3] for s in SUCURSALES}
NOMBRE_MES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre",
              "octubre", "noviembre", "diciembre"]
NOMBRE_DIA = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


def sin_tildes(texto):
    """
    Inputs: texto (str).
    Return: el mismo texto sin tildes ni diéresis (la ñ pasa a n).
    Qué hace: descompone cada letra en letra + tilde y descarta las tildes.
    """
    normal = unicodedata.normalize("NFD", texto)
    return "".join(c for c in normal if unicodedata.category(c) != "Mn")


def redondear_precio(valor):
    """
    Inputs: valor (número), un precio calculado.
    Return: precio entero que termina en 990, o redondeado a la decena si es menor a 1000.
    Qué hace: imita los precios de vitrina chilenos ($14.990 en vez de $14.347).
    """
    if valor < 1000:
        return int(round(valor, -1))
    return int(round(valor / 1000)) * 1000 - 10


def poisson(rng, media):
    """
    Inputs: rng (random.Random), media (float) de la distribución.
    Return: un entero al azar con distribución de Poisson.
    Qué hace: algoritmo de Knuth; sirve para simular cuántos pedidos llegan en un día.
    """
    limite, k, p = pow(2.718281828459045, -media), 0, 1.0
    while True:
        p *= rng.random()
        if p <= limite:
            return k
        k += 1


def crear_productos(rng):
    """
    Inputs: rng (random.Random).
    Return: lista de diccionarios, uno por producto, con sus datos y campos internos
            (_peso, _desde, _hasta) que solo usa la simulación.
    Qué hace: arma el catálogo con SKU, marca, costo y precio, más los productos
              descontinuados (se vendieron solo en 2025) y los nuevos (aún sin ventas).
    """
    filas = []

    def agregar(cat, sub, marca, nombre, precio, activo=True, desde=INICIO, hasta=FIN):
        """
        Inputs: datos de un producto y el periodo en que se puede vender (desde, hasta).
        Return: None.
        Qué hace: calcula SKU y costo, y agrega el producto a la lista filas.
        """
        n = sum(1 for f in filas if f["categoria"] == cat and f["subcategoria"] == sub) + 1
        sku = f"{sin_tildes(cat)[:3].upper()}-{sin_tildes(sub)[:3].upper()}-{n:03d}"
        costo = int(round(precio * MARGEN_CATEGORIA[cat] * rng.uniform(0.92, 1.08), -1))
        filas.append({"producto_id": len(filas) + 1, "sku": sku, "nombre": nombre, "categoria": cat,
                      "subcategoria": sub, "marca": marca, "costo_unitario": costo, "precio_lista": precio,
                      "activo": activo, "_peso": rng.lognormvariate(0, 0.7) * PESO_CATEGORIA[cat],
                      "_desde": desde, "_hasta": hasta})
    for cat, subs in CATALOGO.items():
        for sub, (marca, productos) in subs.items():
            for nombre, precio in productos:
                agregar(cat, sub, marca, nombre, precio)
    for cat, sub, marca, nombre, precio, hasta in DESCONTINUADOS:
        agregar(cat, sub, marca, nombre, precio, activo=False, hasta=hasta)
    for cat, sub, marca, nombre, precio in NUEVOS:
        agregar(cat, sub, marca, nombre, precio, desde=dt.date(2026, 12, 1))
    return filas


def temporada(producto, mes):
    """
    Inputs: producto (dict), mes (1 a 12).
    Return: multiplicador de demanda de ese producto en ese mes.
    Qué hace: los calefactores se venden en invierno, los ventiladores en verano,
              el jardín en primavera, etc.
    """
    if producto["subcategoria"] == "Climatización":
        clave = "frio" if "Ventilador" in producto["nombre"] or "Purificador" in producto["nombre"] else "calor"
        return TEMPORADA[clave][mes - 1]
    for clave in (producto["categoria"], producto["subcategoria"]):
        if clave in TEMPORADA:
            return TEMPORADA[clave][mes - 1]
    return 1.0


def crear_clientes(rng):
    """
    Inputs: rng (random.Random).
    Return: lista de clientes con datos públicos y campos internos (_tienda, _peso, _online).
    Qué hace: inventa 3200 clientes repartidos cerca de las tiendas, más clientes que
              solo compran online en regiones sin tienda. Algunos nunca compran.
    """
    clientes = []
    tiendas = [s for s in SUCURSALES if s[4] == "Tienda"]
    pesos_tienda = [s[6] for s in tiendas]
    for i in range(1, 3201):
        empresa = rng.random() < 0.08
        if rng.random() < 0.12:
            region = rng.choice(["Maule", "O'Higgins", "Ñuble", "Atacama", "Magallanes", "Metropolitana",
                                 "Valparaíso", "Biobío"])
            tienda = None
        else:
            s = rng.choices(tiendas, weights=pesos_tienda)[0]
            region, tienda = s[3], s[0]
        comuna = rng.choice(COMUNAS[region])
        if tienda == 9:
            fecha = INICIO + dt.timedelta(days=rng.randint(420, 690))
        elif rng.random() < 0.65:
            fecha = dt.date(2019, 1, 1) + dt.timedelta(days=rng.randint(0, 2191))
        else:
            fecha = INICIO + dt.timedelta(days=rng.randint(0, 688))
        if empresa:
            nombre = f"{rng.choice(EMPRESA_TIPO)} {rng.choice(EMPRESA_NOMBRE)} {rng.choice(['SpA', 'Ltda.'])}"
        else:
            nombre = f"{rng.choice(NOMBRES)} {rng.choice(APELLIDOS)} {rng.choice(APELLIDOS)}"
        sin_dato = rng.random() < 0.03
        peso = 0.0 if rng.random() < 0.05 else rng.lognormvariate(0, 0.9) * (3.5 if empresa else 1.0)
        clientes.append({"cliente_id": i, "nombre": nombre, "segmento": "Empresa" if empresa else "Persona",
                         "comuna": None if sin_dato else comuna, "region": None if sin_dato else region,
                         "fecha_registro": fecha, "_tienda": tienda, "_peso": peso,
                         "_online": 3.0 if tienda is None else rng.choice([0.2, 0.5, 1.0, 1.5])})
    return clientes


def crear_vendedores(rng):
    """
    Inputs: rng (random.Random).
    Return: lista de vendedores con jefe_id (para practicar autojoins) y un peso interno de desempeño.
    Qué hace: un gerente comercial, un jefe por tienda y 3 o 4 vendedores por tienda.
    """
    usados, filas = set(), []

    def nombre_unico():
        """
        Inputs: ninguno.
        Return: un nombre de persona que todavía no se ha usado.
        Qué hace: evita que dos vendedores se llamen igual.
        """
        while True:
            n = f"{rng.choice(NOMBRES)} {rng.choice(APELLIDOS)}"
            if n not in usados:
                usados.add(n)
                return n
    filas.append({"vendedor_id": 1, "nombre": nombre_unico(), "sucursal_id": None, "cargo": "Gerente comercial",
                  "jefe_id": None, "fecha_ingreso": dt.date(2014, 9, 1), "_peso": 0})
    for s in SUCURSALES:
        if s[4] != "Tienda":
            continue
        apertura = dt.date.fromisoformat(s[5])
        base = max(apertura - dt.timedelta(days=45), dt.date(2015, 1, 5))
        jefe_id = len(filas) + 1
        filas.append({"vendedor_id": jefe_id, "nombre": nombre_unico(), "sucursal_id": s[0], "cargo": "Jefe de tienda",
                      "jefe_id": 1, "fecha_ingreso": base, "_peso": 0.35})
        for _ in range(4 if s[0] == 1 else 3):
            if s[0] == 9:
                ingreso = base + dt.timedelta(days=rng.randint(0, 20))
            else:
                ingreso = min(base + dt.timedelta(days=rng.randint(0, 900)), dt.date(2024, 12, 1))
            filas.append({"vendedor_id": len(filas) + 1, "nombre": nombre_unico(), "sucursal_id": s[0],
                          "cargo": "Vendedor", "jefe_id": jefe_id, "fecha_ingreso": ingreso,
                          "_peso": rng.lognormvariate(0, 0.45)})
    return filas


def precio_en_fecha(producto, fecha):
    """
    Inputs: producto (dict), fecha (date) de la venta.
    Return: precio unitario de vitrina en esa fecha.
    Qué hace: en 2026 rige el precio de lista; en 2025 era cerca de 4,5% más bajo.
    """
    if fecha.year >= 2026:
        return producto["precio_lista"]
    return redondear_precio(producto["precio_lista"] / 1.045)


def pedidos_del_dia(sucursal, fecha, rng):
    """
    Inputs: sucursal (tupla de SUCURSALES), fecha (date), rng (random.Random).
    Return: cuántos pedidos recibe esa sucursal ese día.
    Qué hace: combina tamaño de la tienda, mes, día de la semana, eventos de descuento,
              crecimiento del canal online y los casos especiales de Antofagasta y Puerto Montt.
    """
    sid, tipo = sucursal[0], sucursal[4]
    apertura = dt.date.fromisoformat(sucursal[5])
    if fecha < apertura:
        return 0
    mes, dia = fecha.month, fecha.weekday()
    if tipo == "Online":
        avance = (fecha - INICIO).days / (FIN - INICIO).days
        media = 5.2 * (1 + 0.75 * avance) * MES_GENERAL[mes - 1] * DIA_ONLINE[dia]
        if (mes, fecha.day) in DIAS_CERRADO:
            media *= 0.6
        if fecha in CYBER:
            media *= 3.3
        if fecha in BLACK:
            media *= 2.5
    else:
        if (mes, fecha.day) in DIAS_CERRADO:
            return 0
        media = sucursal[6] * 3.4 * MES_GENERAL[mes - 1] * DIA_TIENDA[dia]
        if fecha.year == 2026:
            media *= 1.03
        if sid == 8 and fecha >= dt.date(2026, 3, 1):
            media *= 0.76
        if sid == 9:
            media *= min(1.0, 0.35 + 0.65 * (fecha - apertura).days / 180)
        if fecha in BLACK:
            media *= 1.35
    if mes == 12 and 14 <= fecha.day <= 24:
        media *= 1.25 + 0.04 * (fecha.day - 14)
    return poisson(rng, media)


def elegir(rng, items, pesos_acum):
    """
    Inputs: rng, items (lista), pesos_acum (lista de pesos acumulados del mismo largo).
    Return: un elemento de items elegido al azar según los pesos.
    Qué hace: atajo para rng.choices con pesos acumulados ya calculados (más rápido).
    """
    return rng.choices(items, cum_weights=pesos_acum, k=1)[0]


def acumular(pesos):
    """
    Inputs: pesos (lista de números).
    Return: lista de sumas acumuladas.
    Qué hace: prepara los pesos para usarlos muchas veces con random.choices.
    """
    total, salida = 0.0, []
    for p in pesos:
        total += p
        salida.append(total)
    return salida


def generar_ventas(rng, productos, clientes, vendedores):
    """
    Inputs: rng, productos, clientes y vendedores (listas creadas antes).
    Return: (pedidos, detalle), dos listas de diccionarios.
    Qué hace: recorre cada día entre INICIO y FIN, decide cuántos pedidos tiene cada
              sucursal y arma cada pedido: cliente, vendedor, canal, medio de pago,
              estado y sus líneas con producto, cantidad, precio y descuento.
    """
    pedidos, detalle = [], []
    por_tienda = {}
    for c in clientes:
        por_tienda.setdefault(c["_tienda"], []).append(c)
    pool_tienda = {t: (lst, acumular([c["_peso"] for c in lst])) for t, lst in por_tienda.items() if t}
    pool_online = (clientes, acumular([c["_peso"] * c["_online"] for c in clientes]))
    pool_todos = (clientes, acumular([c["_peso"] for c in clientes]))
    staff = {}
    for v in vendedores:
        if v["sucursal_id"]:
            staff.setdefault(v["sucursal_id"], []).append(v)
    pesos_mes = {}
    for mes in range(1, 13):
        pesos_mes[mes] = [p["_peso"] * temporada(p, mes) for p in productos]

    fecha = INICIO
    while fecha <= FIN:
        vigentes = [i for i, p in enumerate(productos) if p["_desde"] <= fecha <= p["_hasta"]]
        acum = acumular([pesos_mes[fecha.month][i] for i in vigentes])
        for s in SUCURSALES:
            for _ in range(pedidos_del_dia(s, fecha, rng)):
                online = s[4] == "Online"
                lista, pesos = pool_online if online else (pool_todos if rng.random() < 0.05 else pool_tienda[s[0]])
                cliente = None
                for _intento in range(40):
                    candidato = elegir(rng, lista, pesos)
                    if candidato["fecha_registro"] <= fecha:
                        cliente = candidato
                        break
                if cliente is None:
                    continue
                empresa = cliente["segmento"] == "Empresa"
                if online:
                    canal = "App" if rng.random() < 0.30 + 0.20 * (fecha.year - 2025) else "Web"
                    vendedor = None
                    pago = rng.choices(["Crédito", "Débito", "Transferencia"], weights=[55, 35, 10])[0]
                else:
                    canal = "Tienda"
                    equipo = [v for v in staff[s[0]] if v["fecha_ingreso"] <= fecha]
                    vendedor = rng.choices(equipo, weights=[v["_peso"] for v in equipo])[0]["vendedor_id"]
                    pago = rng.choices(["Débito", "Crédito", "Efectivo", "Transferencia"],
                                       weights=[30, 30, 5, 35] if empresa else [46, 35, 15, 4])[0]
                n_lineas = rng.choices([1, 2, 3, 4, 5, 6], weights=[45, 25, 15, 8, 5, 2])[0] + (1 if empresa else 0)
                elegidos = []
                while len(elegidos) < n_lineas:
                    i = elegir(rng, vigentes, acum)
                    if i not in elegidos:
                        elegidos.append(i)
                pedido_id = len(pedidos) + 1
                tiene_electro = False
                for linea, i in enumerate(elegidos, start=1):
                    p = productos[i]
                    precio = precio_en_fecha(p, fecha)
                    if precio <= 3000:
                        cantidad = min(12, 1 + int(rng.expovariate(0.5)))
                    elif precio <= 15000:
                        cantidad = rng.choices([1, 2, 3], weights=[70, 20, 10])[0]
                    else:
                        cantidad = 1 if rng.random() < 0.95 else 2
                    if empresa and precio <= 30000:
                        cantidad *= rng.choice([1, 2, 3, 5])
                    descuento = rng.choices([0, 0.05, 0.10, 0.15], weights=[75, 10, 10, 5])[0]
                    if empresa:
                        descuento = max(descuento, 0.05)
                    if online and fecha in CYBER and rng.random() < 0.6:
                        descuento = rng.choice([0.20, 0.25, 0.30])
                    if fecha in BLACK and rng.random() < 0.5:
                        descuento = rng.choice([0.15, 0.20, 0.25])
                    tiene_electro = tiene_electro or p["categoria"] == "Electrohogar"
                    detalle.append({"pedido_id": pedido_id, "linea": linea, "producto_id": p["producto_id"],
                                    "cantidad": cantidad, "precio_unitario": precio, "descuento": descuento})
                r = rng.random()
                cancelar = 0.06 if online else 0.03
                devolver = 0.025 + (0.035 if tiene_electro else 0)
                estado = "Cancelado" if r < cancelar else ("Devuelto" if r < cancelar + devolver else "Entregado")
                pedidos.append({"pedido_id": pedido_id, "fecha": fecha, "cliente_id": cliente["cliente_id"],
                                "sucursal_id": s[0], "vendedor_id": vendedor, "canal": canal, "medio_pago": pago,
                                "estado": estado})
        fecha += dt.timedelta(days=1)
    return pedidos, detalle


def crear_metas(pedidos, detalle):
    """
    Inputs: pedidos y detalle generados.
    Return: lista de metas mensuales de venta para 2026 por sucursal.
    Qué hace: toma la venta entregada de 2025 del mismo mes y le suma 8% (tiendas)
              o 25% (online). Puerto Montt, que no existía en 2025, tiene metas fijas.
    """
    estado = {p["pedido_id"]: p for p in pedidos}
    venta = {}
    for d in detalle:
        p = estado[d["pedido_id"]]
        if p["estado"] != "Entregado" or p["fecha"].year != 2025:
            continue
        clave = (p["sucursal_id"], p["fecha"].month)
        venta[clave] = venta.get(clave, 0) + d["cantidad"] * d["precio_unitario"] * (1 - d["descuento"])
    fijas_pm = {3: 6_500_000, 4: 7_000_000, 5: 8_000_000, 6: 9_000_000, 7: 9_500_000, 8: 10_000_000,
                9: 10_500_000, 10: 11_000_000, 11: 11_500_000, 12: 14_000_000}
    metas = []
    for s in SUCURSALES:
        for mes in range(1, 13):
            if s[0] == 9:
                if mes not in fijas_pm:
                    continue
                meta = fijas_pm[mes]
            else:
                meta = round(venta.get((s[0], mes), 0) * (1.25 if s[4] == "Online" else 1.08), -5)
            metas.append({"sucursal_id": s[0], "mes": dt.date(2026, mes, 1), "meta_venta": int(meta)})
    return metas


def crear_calendario():
    """
    Inputs: ninguno.
    Return: lista con una fila por día de 2025 y 2026.
    Qué hace: arma la tabla calendario que necesita Power BI para comparar periodos.
    """
    filas, dia = [], dt.date(2025, 1, 1)
    while dia <= dt.date(2026, 12, 31):
        filas.append({"fecha": dia, "anio": dia.year, "mes": dia.month, "nombre_mes": NOMBRE_MES[dia.month - 1],
                      "trimestre": f"T{(dia.month - 1) // 3 + 1}", "anio_mes": f"{dia.year}-{dia.month:02d}",
                      "dia_semana_num": dia.isoweekday(), "dia_semana": NOMBRE_DIA[dia.weekday()],
                      "semana_iso": dia.isocalendar()[1], "es_fin_de_semana": dia.weekday() >= 5})
        dia += dt.timedelta(days=1)
    return filas


def publicas(filas):
    """
    Inputs: filas (lista de diccionarios).
    Return: las mismas filas sin los campos internos que empiezan con "_".
    Qué hace: limpia lo que solo sirvió para simular antes de guardar.
    """
    return [{k: v for k, v in f.items() if not k.startswith("_")} for f in filas]


def escribir_csv(nombre, filas):
    """
    Inputs: nombre (str) del archivo dentro de tienda/, filas (lista de diccionarios).
    Return: None.
    Qué hace: guarda un CSV en UTF-8, separado por comas y con encabezado. Los vacíos
              (None) quedan como celda vacía y los booleanos como true/false.
    """
    ruta = CARPETA / "tienda" / nombre
    ruta.parent.mkdir(exist_ok=True)
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=list(filas[0].keys()), lineterminator="\n")
        escritor.writeheader()
        for fila in filas:
            escritor.writerow({k: ("" if v is None else str(v).lower() if isinstance(v, bool) else v)
                               for k, v in fila.items()})


def tabla_excel(hoja, nombre, columnas, filas, formatos):
    """
    Inputs: hoja de openpyxl, nombre de la tabla, columnas (lista), filas (listas de valores)
            y formatos (dict columna -> formato de número).
    Return: None.
    Qué hace: escribe los datos y los convierte en una Tabla de Excel con nombre,
              que es lo que leen bien BUSCARX, las tablas dinámicas y Power BI.
    """
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.table import Table, TableStyleInfo
    hoja.append(columnas)
    for fila in filas:
        hoja.append(fila)
    for j, col in enumerate(columnas, start=1):
        letra = get_column_letter(j)
        hoja.column_dimensions[letra].width = max(12, min(40, len(col) + 4))
        if col in formatos:
            for celda in hoja[letra][1:]:
                celda.number_format = formatos[col]
    ref = f"A1:{get_column_letter(len(columnas))}{len(filas) + 1}"
    tabla = Table(displayName=nombre, ref=ref)
    tabla.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    hoja.add_table(tabla)
    hoja.freeze_panes = "A2"


def crear_excels(productos, sucursales, clientes, vendedores, pedidos, detalle, metas, calendario):
    """
    Inputs: todas las tablas ya generadas (versión pública).
    Return: None.
    Qué hace: escribe ventas_2026.xlsx (práctica de Excel) y tienda_powerbi.xlsx
              (modelo completo para subir a Power BI en la web).
    """
    from openpyxl import Workbook
    fmt = {"fecha": "dd-mm-yyyy", "mes": "mmm-yyyy", "precio_unitario": "#,##0", "costo_unitario": "#,##0",
           "precio_lista": "#,##0", "meta_venta": "#,##0", "descuento": "0%", "fecha_registro": "dd-mm-yyyy",
           "fecha_apertura": "dd-mm-yyyy", "fecha_ingreso": "dd-mm-yyyy"}
    ped = {p["pedido_id"]: p for p in pedidos}
    col_prod = ["producto_id", "sku", "nombre", "categoria", "subcategoria", "marca", "costo_unitario", "precio_lista", "activo"]
    col_suc = ["sucursal_id", "nombre", "ciudad", "region", "tipo", "fecha_apertura"]

    libro = Workbook()
    hoja = libro.active
    hoja.title = "Ventas"
    col_v = ["pedido_id", "linea", "fecha", "sucursal_id", "canal", "estado", "producto_id", "cantidad",
             "precio_unitario", "descuento"]
    filas = []
    for d in detalle:
        p = ped[d["pedido_id"]]
        if p["fecha"].year == 2026:
            filas.append([d["pedido_id"], d["linea"], p["fecha"], p["sucursal_id"], p["canal"], p["estado"],
                          d["producto_id"], d["cantidad"], d["precio_unitario"], d["descuento"]])
    tabla_excel(hoja, "Ventas", col_v, filas, fmt)
    tabla_excel(libro.create_sheet("Productos"), "Productos", col_prod, [[r[c] for c in col_prod] for r in productos], fmt)
    tabla_excel(libro.create_sheet("Sucursales"), "Sucursales", col_suc, [[r[c] for c in col_suc] for r in sucursales], fmt)
    tabla_excel(libro.create_sheet("Metas"), "Metas", ["sucursal_id", "mes", "meta_venta"],
                [[m["sucursal_id"], m["mes"], m["meta_venta"]] for m in metas], fmt)
    libro.save(CARPETA / "ventas_2026.xlsx")

    libro = Workbook()
    hoja = libro.active
    hoja.title = "Ventas"
    col_f = ["pedido_id", "linea", "fecha", "cliente_id", "sucursal_id", "vendedor_id", "canal", "medio_pago",
             "estado", "producto_id", "cantidad", "precio_unitario", "descuento"]
    filas = []
    for d in detalle:
        p = ped[d["pedido_id"]]
        filas.append([d["pedido_id"], d["linea"], p["fecha"], p["cliente_id"], p["sucursal_id"], p["vendedor_id"],
                      p["canal"], p["medio_pago"], p["estado"], d["producto_id"], d["cantidad"],
                      d["precio_unitario"], d["descuento"]])
    tabla_excel(hoja, "Ventas", col_f, filas, fmt)
    tabla_excel(libro.create_sheet("Productos"), "Productos", col_prod, [[r[c] for c in col_prod] for r in productos], fmt)
    tabla_excel(libro.create_sheet("Sucursales"), "Sucursales", col_suc, [[r[c] for c in col_suc] for r in sucursales], fmt)
    col_cli = ["cliente_id", "nombre", "segmento", "comuna", "region", "fecha_registro"]
    tabla_excel(libro.create_sheet("Clientes"), "Clientes", col_cli, [[r[c] for c in col_cli] for r in clientes], fmt)
    col_ven = ["vendedor_id", "nombre", "sucursal_id", "cargo", "jefe_id", "fecha_ingreso"]
    tabla_excel(libro.create_sheet("Vendedores"), "Vendedores", col_ven, [[r[c] for c in col_ven] for r in vendedores], fmt)
    col_cal = list(calendario[0].keys())
    fmt_cal = {k: v for k, v in fmt.items() if k != "mes"}
    tabla_excel(libro.create_sheet("Calendario"), "Calendario", col_cal, [[r[c] for c in col_cal] for r in calendario], fmt_cal)
    tabla_excel(libro.create_sheet("Metas"), "Metas", ["sucursal_id", "mes", "meta_venta"],
                [[m["sucursal_id"], m["mes"], m["meta_venta"]] for m in metas], fmt)
    libro.save(CARPETA / "tienda_powerbi.xlsx")


def ensuciar(rng, pedidos, detalle, productos, vendedores):
    """
    Inputs: rng y las tablas generadas.
    Return: (encabezado, filas) de una exportación "sucia" de las ventas en tienda
            del último trimestre de 2025.
    Qué hace: imita lo que entrega un sistema antiguo: fechas en tres formatos,
              nombres de sucursal escritos de varias formas, precios con $ y puntos,
              descuentos como "10%" o "0,1", espacios de más, celdas vacías,
              cantidades negativas o con un error de tipeo, y filas duplicadas.
    """
    ped = {p["pedido_id"]: p for p in pedidos}
    prod = {p["producto_id"]: p for p in productos}
    vend = {v["vendedor_id"]: v["nombre"] for v in vendedores}
    ciudad = {s[0]: s[2] for s in SUCURSALES}
    encabezado = ["Fecha", "N° Pedido", "Sucursal", "Producto", "Categoria", "Cantidad", "Precio Unitario",
                  "Descuento", "Vendedor"]
    filas = []
    for d in detalle:
        p = ped[d["pedido_id"]]
        if p["canal"] != "Tienda" or p["estado"] == "Cancelado" or not (dt.date(2025, 10, 1) <= p["fecha"] <= dt.date(2025, 12, 31)):
            continue
        f = p["fecha"]
        r = rng.random()
        fecha = f.isoformat() if r < 0.7 else (f.strftime("%d/%m/%Y") if r < 0.9 else f"{f.day}-{f.month}-{f.year}")
        suc = ciudad[p["sucursal_id"]]
        r = rng.random()
        if r < 0.10:
            suc = suc.upper()
        elif r < 0.17:
            suc = f" {suc.lower()} "
        elif r < 0.22:
            suc = sin_tildes(suc)
        elif r < 0.25:
            suc = suc + "  "
        producto = prod[d["producto_id"]]["nombre"]
        r = rng.random()
        if r < 0.08:
            producto += "  "
        elif r < 0.11:
            producto = producto.replace(" ", "  ", 1)
        categoria = "" if rng.random() < 0.08 else prod[d["producto_id"]]["categoria"]
        cantidad = d["cantidad"]
        r = rng.random()
        if r < 0.004:
            cantidad = str(cantidad * 100)
        elif r < 0.014:
            cantidad = str(-cantidad)
        elif r < 0.029:
            cantidad = ""
        else:
            cantidad = str(cantidad)
        precio = d["precio_unitario"]
        miles = f"{precio:,}".replace(",", ".")
        r = rng.random()
        precio = f"${miles}" if r < 0.6 else (str(d["precio_unitario"]) if r < 0.9 else miles)
        desc = d["descuento"]
        r = rng.random()
        if desc == 0:
            desc = "" if r < 0.5 else "0%"
        elif r < 0.5:
            desc = f"{round(desc * 100)}%"
        elif r < 0.8:
            desc = str(desc).replace(".", ",")
        else:
            desc = str(desc)
        vendedor = "" if rng.random() < 0.02 else vend[p["vendedor_id"]]
        filas.append([fecha, str(p["pedido_id"]), suc, producto, categoria, cantidad, precio, desc, vendedor])
    duplicadas = rng.sample(range(len(filas)), k=round(len(filas) * 0.015))
    for i in sorted(duplicadas, reverse=True):
        filas.insert(i + 1, list(filas[i]))
    return encabezado, filas


def guardar_sucios(encabezado, filas, productos):
    """
    Inputs: encabezado (lista), filas (listas de texto) y productos (versión pública).
    Return: None.
    Qué hace: guarda ventas_sucias.csv como lo exporta un Excel en Chile (separado
              por punto y coma, UTF-8 con BOM) y una copia en .xlsx con todo como texto,
              más una hoja con el maestro de productos para completar categorías.
    """
    with open(CARPETA / "ventas_sucias.csv", "w", newline="", encoding="utf-8-sig") as f:
        escritor = csv.writer(f, delimiter=";", lineterminator="\n")
        escritor.writerow(encabezado)
        escritor.writerows(filas)
    from openpyxl import Workbook
    libro = Workbook()
    hoja = libro.active
    hoja.title = "Exportacion"
    hoja.append(encabezado)
    for fila in filas:
        hoja.append(fila)
    columnas = ["producto_id", "nombre", "categoria", "subcategoria"]
    tabla_excel(libro.create_sheet("Productos"), "Productos", columnas,
                [[p[c] for c in columnas] for p in productos], {})
    libro.save(CARPETA / "ventas_sucias.xlsx")


def main():
    """
    Inputs: ninguno.
    Return: None.
    Qué hace: genera todas las tablas en orden y las guarda en CSV y Excel.
    """
    rng = random.Random(SEMILLA)
    productos = crear_productos(rng)
    clientes = crear_clientes(rng)
    vendedores = crear_vendedores(rng)
    pedidos, detalle = generar_ventas(rng, productos, clientes, vendedores)
    metas = crear_metas(pedidos, detalle)
    calendario = crear_calendario()
    sucursales = [{"sucursal_id": s[0], "nombre": s[1], "ciudad": s[2], "region": s[3], "tipo": s[4],
                   "fecha_apertura": dt.date.fromisoformat(s[5])} for s in SUCURSALES]
    tablas = {"sucursales.csv": sucursales, "productos.csv": publicas(productos), "clientes.csv": publicas(clientes),
              "vendedores.csv": publicas(vendedores), "pedidos.csv": pedidos, "detalle_pedido.csv": detalle,
              "metas.csv": metas, "calendario.csv": calendario}
    for nombre, filas in tablas.items():
        escribir_csv(nombre, filas)
    crear_excels(publicas(productos), sucursales, publicas(clientes), publicas(vendedores), pedidos, detalle, metas, calendario)
    guardar_sucios(*ensuciar(rng, pedidos, detalle, productos, vendedores), publicas(productos))
    print(f"Listo: {len(pedidos)} pedidos, {len(detalle)} líneas, {len(clientes)} clientes, {len(productos)} productos.")


if __name__ == "__main__":
    main()
