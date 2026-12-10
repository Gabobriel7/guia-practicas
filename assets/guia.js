/* Comportamiento común de todas las páginas: menú, tema claro/oscuro, índice de la página,
   botón para copiar código, progreso guardado en este navegador y enlaces anterior/siguiente. */
(function () {
  "use strict";

  var raiz = document.documentElement.getAttribute("data-raiz") || ".";
  var CLAVE_HECHO = "guia-practicas:hecho";
  var CLAVE_TEMA = "guia-practicas:tema";
  var CLAVE_CHECKS = "guia-practicas:checks";
  var NOMBRES_LENGUAJE = { sql: "SQL", python: "Python", bash: "Terminal", yaml: "YAML", json: "JSON",
    ini: "Configuración", plaintext: "Texto", javascript: "JavaScript", xml: "HTML" };

  function leer(clave, porDefecto) {
    try {
      var valor = localStorage.getItem(clave);
      return valor === null ? porDefecto : JSON.parse(valor);
    } catch (e) {
      return porDefecto;
    }
  }

  function guardar(clave, valor) {
    try { localStorage.setItem(clave, JSON.stringify(valor)); } catch (e) { /* sin almacenamiento: no pasa nada */ }
  }

  function rutaActual() {
    var ruta = decodeURIComponent(location.pathname);
    var partes = ruta.split("/").filter(Boolean);
    var archivo = ruta.slice(-1) === "/" ? "index.html" : partes.pop();
    var profundidad = raiz === "." ? 0 : raiz.split("/").length;
    return partes.slice(partes.length - profundidad).concat([archivo]).join("/");
  }

  function todasLasPaginas() {
    var lista = [];
    (window.GUIA || []).forEach(function (m) {
      m.paginas.forEach(function (p) { lista.push({ ruta: p[0], titulo: p[1], modulo: m.modulo }); });
    });
    return lista;
  }

  function escapar(texto) {
    return String(texto).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  function construirMenu(actual, hecho) {
    var nav = document.getElementById("menu");
    if (!nav || !window.GUIA) return;
    var html = '<ul><li><a class="inicio-enlace" href="' + raiz + '/index.html"' +
      (actual === "index.html" ? ' aria-current="page"' : "") + ">Portada</a></li></ul>";
    window.GUIA.forEach(function (m) {
      html += "<h2>" + escapar(m.modulo) + "</h2><ul>";
      m.paginas.forEach(function (p) {
        html += '<li><a href="' + raiz + "/" + p[0] + '"' + (p[0] === actual ? ' aria-current="page"' : "") + ">" +
          "<span>" + escapar(p[1]) + "</span>" + (hecho[p[0]] ? '<span class="hecho" title="Terminada">✓</span>' : "") + "</a></li>";
      });
      html += "</ul>";
    });
    nav.innerHTML = html;
  }

  function centrarMenu() {
    var nav = document.getElementById("menu");
    var actual = nav && nav.querySelector('[aria-current="page"]');
    if (!actual) return;
    nav.scrollTop = Math.max(0, actual.offsetTop - nav.clientHeight / 2);
  }

  function prepararBotonMenu() {
    var boton = document.querySelector(".menu-boton");
    var nav = document.getElementById("menu");
    if (!boton || !nav) return;
    var velo = document.createElement("div");
    velo.className = "velo";
    velo.hidden = true;
    document.body.appendChild(velo);
    function abrir(si) {
      nav.classList.toggle("abierto", si);
      velo.hidden = !si;
      boton.setAttribute("aria-expanded", si ? "true" : "false");
      if (si) centrarMenu();
    }
    boton.addEventListener("click", function () { abrir(!nav.classList.contains("abierto")); });
    velo.addEventListener("click", function () { abrir(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") abrir(false); });
    nav.addEventListener("click", function (e) { if (e.target.closest("a")) abrir(false); });
  }

  function prepararTema() {
    var boton = document.querySelector(".tema-boton");
    if (!boton) return;
    boton.addEventListener("click", function () {
      var actual = document.documentElement.getAttribute("data-theme");
      if (!actual) actual = window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
      var nuevo = actual === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", nuevo);
      guardar(CLAVE_TEMA, nuevo);
    });
  }

  function construirIndicePagina() {
    var destino = document.querySelector(".indice-pagina");
    var titulos = document.querySelectorAll("main h2[id]");
    if (!destino || titulos.length < 3) return;
    var html = "<details><summary>En esta página</summary><ol>";
    titulos.forEach(function (h) { html += '<li><a href="#' + h.id + '">' + escapar(h.textContent) + "</a></li>"; });
    destino.innerHTML = html + "</ol></details>";
  }

  function prepararCodigo() {
    document.querySelectorAll("pre > code").forEach(function (code) {
      var pre = code.parentElement;
      if (pre.classList.contains("salida")) return;
      var m = /language-([\w-]+)/.exec(code.className);
      if (m && !pre.hasAttribute("data-lenguaje")) pre.setAttribute("data-lenguaje", NOMBRES_LENGUAJE[m[1]] || m[1]);
      if (window.hljs && m && m[1] !== "plaintext") {
        try { window.hljs.highlightElement(code); } catch (e) { /* sin resaltado */ }
      }
      var boton = document.createElement("button");
      boton.type = "button";
      boton.className = "copiar";
      boton.textContent = "Copiar";
      boton.addEventListener("click", function () {
        var texto = code.textContent;
        var listo = function () { boton.textContent = "Copiado"; setTimeout(function () { boton.textContent = "Copiar"; }, 1500); };
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(texto).then(listo, function () { seleccionar(code); });
        } else {
          seleccionar(code);
        }
      });
      pre.appendChild(boton);
    });
  }

  function seleccionar(elemento) {
    var rango = document.createRange();
    rango.selectNodeContents(elemento);
    var sel = window.getSelection();
    sel.removeAllRanges();
    sel.addRange(rango);
  }

  function prepararMarcar(actual, hecho) {
    var boton = document.querySelector(".marcar");
    if (!boton) return;
    function pintar() {
      var si = !!hecho[actual];
      boton.setAttribute("aria-pressed", si ? "true" : "false");
      boton.textContent = si ? "Terminada ✓ (toca para desmarcar)" : "Marcar como terminada";
    }
    boton.addEventListener("click", function () {
      if (hecho[actual]) delete hecho[actual]; else hecho[actual] = true;
      guardar(CLAVE_HECHO, hecho);
      pintar();
      construirMenu(actual, hecho);
    });
    pintar();
  }

  function construirAnteriorSiguiente(actual) {
    var destino = document.querySelector(".anterior-siguiente");
    if (!destino) return;
    var lista = todasLasPaginas();
    var i = -1;
    lista.forEach(function (p, j) { if (p.ruta === actual) i = j; });
    var html = "";
    if (i > 0) {
      html += '<a class="ant" href="' + raiz + "/" + lista[i - 1].ruta + '"><span>Anterior</span>' + escapar(lista[i - 1].titulo) + "</a>";
    }
    var sig = i === -1 && actual === "index.html" ? lista[0] : lista[i + 1];
    if (sig) html += '<a class="sig" href="' + raiz + "/" + sig.ruta + '"><span>Siguiente</span>' + escapar(sig.titulo) + "</a>";
    destino.innerHTML = html;
  }

  function pintarProgreso(hecho) {
    var lista = todasLasPaginas();
    document.querySelectorAll("[data-progreso]").forEach(function (el) {
      var modulo = el.getAttribute("data-progreso");
      var paginas = lista.filter(function (p) { return modulo === "todo" || p.modulo === modulo; });
      var listas = paginas.filter(function (p) { return hecho[p.ruta]; }).length;
      var barra = el.querySelector(".progreso span");
      var texto = el.querySelector(".progreso-texto");
      if (barra) barra.style.width = (paginas.length ? Math.round(100 * listas / paginas.length) : 0) + "%";
      if (texto) texto.textContent = listas + " de " + paginas.length + " páginas terminadas";
    });
  }

  function prepararChecks() {
    var marcados = leer(CLAVE_CHECKS, {});
    document.querySelectorAll("input[type=checkbox][data-check]").forEach(function (caja) {
      var id = caja.getAttribute("data-check");
      caja.checked = !!marcados[id];
      caja.addEventListener("change", function () {
        if (caja.checked) marcados[id] = true; else delete marcados[id];
        guardar(CLAVE_CHECKS, marcados);
      });
    });
  }

  var actual = rutaActual();
  var hecho = leer(CLAVE_HECHO, {});
  construirMenu(actual, hecho);
  centrarMenu();
  prepararBotonMenu();
  prepararTema();
  construirIndicePagina();
  prepararCodigo();
  prepararMarcar(actual, hecho);
  construirAnteriorSiguiente(actual);
  pintarProgreso(hecho);
  prepararChecks();
})();
