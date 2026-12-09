/* Orden de la guía. El menú, el progreso y los enlaces anterior/siguiente salen de esta lista.
   Para agregar una página: créala copiando otra y agrega aquí su ruta y su título. */
window.GUIA = [
  { modulo: "Empezar", paginas: [
    ["inicio/investigacion.html", "Qué piden las prácticas"],
    ["inicio/plan.html", "Plan de estudio"],
    ["inicio/preparar-equipo.html", "Preparar tu computador"],
    ["inicio/git-y-github.html", "Git y GitHub para tu portafolio"]
  ] },
  { modulo: "SQL y PostgreSQL", paginas: [
    ["sql/1-bases-de-datos.html", "Repaso: bases de datos relacionales"],
    ["sql/2-primeras-consultas.html", "Primeras consultas"],
    ["sql/3-agrupar.html", "Agrupar y resumir"],
    ["sql/4-joins.html", "Unir tablas con JOIN"],
    ["sql/5-subconsultas-y-ventanas.html", "Subconsultas, CTE y ventanas"],
    ["sql/6-crear-y-modificar.html", "Crear tablas y modificar datos"],
    ["proyectos/1-sql-ventas.html", "Proyecto 1: análisis de ventas en SQL"]
  ] },
  { modulo: "Excel", paginas: [
    ["excel/1-formulas.html", "Lo esencial y las fórmulas"],
    ["excel/2-tablas-dinamicas.html", "Tablas dinámicas y gráficos"],
    ["excel/3-limpiar-datos.html", "Limpiar datos y Power Query"],
    ["proyectos/2-excel-reporte.html", "Proyecto 2: reporte mensual en Excel"]
  ] },
  { modulo: "Python para datos", paginas: [
    ["python/1-entorno-y-repaso.html", "Entorno y repaso de Python"],
    ["python/2-pandas.html", "pandas paso a paso"],
    ["python/3-estadistica-y-graficos.html", "Estadística y gráficos"],
    ["proyectos/3-limpieza-pandas.html", "Proyecto 3: limpiar datos sucios"],
    ["proyectos/4-reporte-automatico.html", "Proyecto 4: reporte automático"]
  ] },
  { modulo: "Power BI", paginas: [
    ["power-bi/1-empezar.html", "Qué es y cómo usarlo desde Linux"],
    ["power-bi/2-modelo.html", "Power Query y modelo estrella"],
    ["power-bi/3-dax.html", "DAX: las medidas que piden"],
    ["power-bi/4-informe.html", "Diseñar y publicar el informe"],
    ["proyectos/5-power-bi-dashboard.html", "Proyecto 5: dashboard comercial"]
  ] },
  { modulo: "Complementos", paginas: [
    ["complementos/ia.html", "Usar IA con criterio"],
    ["complementos/nube.html", "La nube y BigQuery"],
    ["complementos/apis.html", "APIs y JSON"],
    ["proyectos/6-api-fastapi.html", "Proyecto 6: tu propia API"],
    ["complementos/soporte-y-redes.html", "Soporte TI y redes"],
    ["complementos/otros-temas.html", "Otros temas que aparecen"]
  ] },
  { modulo: "Cierre", paginas: [
    ["proyectos/7-proyecto-final.html", "Proyecto 7: proyecto final"],
    ["postular/cv-y-portafolio.html", "CV, LinkedIn y GitHub"],
    ["postular/entrevistas.html", "Entrevistas y dónde buscar"],
    ["recursos.html", "Recursos"]
  ] }
];
