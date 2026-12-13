# Guía para prácticas de informática

Guía de estudio para prepararse, durante el verano, para postular a una práctica de
informática en Chile: SQL, Excel, Python, Power BI, Git y siete proyectos de portafolio.
Se basa en el análisis de 179 avisos reales de práctica publicados a fines de 2026 y de 77 avisos
del portal de prácticas de la USM.

**Léela aquí:** https://gabobriel7.github.io/guia-practicas/

## Qué hay en este repositorio

```
guia-practicas/
├── index.html               portada de la guía
├── inicio/                  investigación, plan de estudio, preparar el computador, Git
├── sql/                     6 páginas de SQL con PostgreSQL
├── excel/                   3 páginas de Excel
├── python/                  3 páginas de Python y pandas
├── power-bi/                4 páginas de Power BI
├── complementos/            IA, nube, APIs, soporte y redes, otros temas
├── proyectos/               los 7 proyectos, cada uno con su guía paso a paso
├── postular/                CV, LinkedIn, GitHub y entrevistas
├── recursos.html
├── assets/                  estilo, comportamiento y gráficos de la guía
├── datos/                   datos ficticios de práctica (ver datos/README.md)
├── soluciones/              soluciones de referencia de los proyectos 1, 3, 4 y 6
├── herramientas/            scripts que ejecutan los ejemplos y rellenan sus resultados
├── investigacion/           resumen de la investigación de avisos
└── compose.yaml             PostgreSQL 18 con Docker
```

## Usar los datos en tu computador

```bash
git clone https://github.com/Gabobriel7/guia-practicas.git
cd guia-practicas
docker compose up -d
docker compose exec db psql -U postgres -d tienda -f /datos/cargar_tienda.sql
```

La base queda en `localhost:5432`, base `tienda`, usuario `postgres`, clave `practica`
(solo accesible desde tu propio computador). Los pasos completos están en
[Preparar tu computador](https://gabobriel7.github.io/guia-practicas/inicio/preparar-equipo.html).

## Cómo se verifican los resultados

Cada consulta SQL y cada bloque de Python de la guía se ejecuta con
`herramientas/rellenar.py`, que pega el resultado real debajo del código. Los valores
esperados de Excel y Power BI se calculan con pandas en `herramientas/valores.py`.
Para regenerar todo, con PostgreSQL encendido y un entorno virtual con
`pip install -r requirements.txt`:

```bash
python herramientas/rellenar.py
```

## Datos

Todos los datos de práctica son ficticios: tiendas, productos, marcas, personas y
empresas son inventados, y cualquier parecido con la realidad es coincidencia. Se
generan con `datos/generar_datos.py` (semilla fija). La investigación de avisos se hizo
el 4 de diciembre de 2026 y se amplió el 12 de diciembre con el portal de prácticas de la
USM. El texto de los avisos no se publica, solo cifras agregadas: los avisos del portal son
de acceso para estudiantes y quedan en `investigacion/portal-usm/`, que está en `.gitignore`.
