/* App del celular: elige tema y cálculo, arma el formulario y muestra lo que va en la hoja.
 * Los cálculos los hace web/js/ (el paquete estad traducido a JavaScript, verificado contra toda la suite
 * de pytest con web/pruebas.html).
 */
import * as E from "./js/estad.js";

const RAIZ = new URL("../", location.href).href;   // carpeta del repo (estad/, docs/, ejemplos/, web/)
const $ = s => document.querySelector(s);
const vista = $("#vista");

// Campos que son listas o tablas: se cargan en un área de texto y cada renglón cuenta como separador.
const TABLAS = new Set(["tabla", "X"]);                       // renglón → «;» (una fila por renglón)
// Campos de un solo número: teclado numérico (inputmode="decimal"). El del iPhone no tiene «−»: los que pueden ser
// negativos llevan un botón ± al costado. «a» y «b» (apareadas) son listas aunque vayan en un renglón.
const NO_NUMERICOS = new Set(["a", "b"]);
const PUEDEN_SER_NEGATIVOS = new Set(["delta0", "beta10", "x0", "mu0", "mu1", "xbar", "x1", "x2"]);
const LISTAS = new Set(["marcas", "frec1", "frec2", "frecuencias", "limites", "extremos", "datos", "x", "y",
  "valores", "observadas", "probabilidades", "etiquetas", "nombres", "params"]);

let CATALOGO = [];
let EXAMENES = [];
let PLANTEO = null;                               // árbol del asistente (planteo.json, de estad/planteo.py)

// ---------- memoria (lo cargado en cada cálculo; los datos se comparten como en la interfaz de escritorio) ----------
function leerLS(k, def) { try { return JSON.parse(localStorage.getItem(k)) ?? def; } catch { return def; } }
function guardarLS(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* modo privado */ } }
let memoria = leerLS("estad-memoria", {});      // {"tema|interno": {param: texto}}
let datosComunes = leerLS("estad-datos", {});    // {param: texto} solo para los parámetros «dato»
let ultimo = leerLS("estad-ultimo", {});         // {"tema|interno": json del último resultado}

// ---------- cálculos (web/js/, traducción a JavaScript del paquete estad) ----------

function ponerEstado(texto, clase, pct) {
  $("#estado-texto").textContent = texto;
  $("#estado-py").className = "estado " + clase;
  $("#progreso-barra").style.width = (pct ?? 0) + "%";
  $("#progreso").style.display = clase === "cargando" ? "" : "none";
}

// Devuelve una promesa y deja pasar un cuadro antes de calcular, así se ve «Calculando…» en los cálculos largos.
function llamar(fn, ...args) {
  return new Promise(res => requestAnimationFrame(() => setTimeout(() => {
    if (fn === "resolver") res(E.resolver(...args));
    else if (fn === "resolver_examen") res(E.resolverExamen(...args));
    else if (fn === "resolver_yaml") res(E.resolverYaml(...args));
  }, 0)));
}

// ---------- utilidades ----------
function el(tag, attrs = {}, ...hijos) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === undefined || v === null || v === false) continue;
    if (k === "class") e.className = v;
    else if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else if (k === "html") e.innerHTML = v;
    else e.setAttribute(k, v === true ? "" : v);
  }
  for (const h of hijos.flat()) if (h !== null && h !== undefined && h !== false) e.append(h.nodeType ? h : String(h));
  return e;
}
const ROMANOS = ["I", "II", "III", "IV", "V", "VI", "VII"];
function numeroTema(i, nombre) { const m = nombre.match(/^Temas? ([IVX/]+)/); return m ? m[1].replace("/VIII", "–VIII") : ROMANOS[i]; }
function nombreTema(nombre) { return nombre.replace(/^Temas? [IVX/]+ – /, ""); }

// ---------- navegación (hash, así el gesto de volver del iPhone funciona en Safari) ----------
function ir(hash) { if (location.hash !== hash) location.hash = hash; else render(); }
window.addEventListener("hashchange", () => { if (!$("#guia").hidden) cerrarGuia(); render(); });
$("#btn-atras").addEventListener("click", () => {
  const h = location.hash;
  if (h.startsWith("#calc/")) ir("#tema/" + h.split("/")[1]);
  else if (h === "#planteo" && planteoPila.length) { planteoPila.pop(); render(); }
  else ir("#inicio");
});
$("#btn-examenes").addEventListener("click", () => ir("#examenes"));

function render() {
  const partes = (location.hash || "#inicio").slice(1).split("/").map(decodeURIComponent);
  window.scrollTo(0, 0);
  if (!CATALOGO.length) return;
  if (partes[0] === "tema") return verTema(+partes[1]);
  if (partes[0] === "calc") return verCalculo(+partes[1], partes.slice(2).join("/"));
  if (partes[0] === "examenes") return verExamenes();
  if (partes[0] === "diagnostico") return verDiagnostico();
  if (partes[0] === "planteo") return verPlanteo();
  return verInicio();
}

function cabecera(titulo, atras) {
  $("#titulo").textContent = titulo;
  $("#btn-atras").hidden = !atras;
  document.title = titulo === "Estadística Aplicada" ? titulo : titulo + " · Estadística";
}

// ---------- pantallas ----------
function verInicio() {
  cabecera("Estadística Aplicada", false);
  vista.replaceChildren(
    el("ul", { class: "lista" }, el("li", {}, el("button", { class: "item destacado", onclick: () => { planteoPila = []; ir("#planteo"); } },
      el("span", { class: "num" }, "🧭"),
      el("span", { class: "txt" }, el("div", { class: "t1" }, "Asistente de planteo"),
        el("div", { class: "t2" }, "¿No sabés qué tema o qué caso es? Te pregunto por el enunciado y te lo digo")),
      el("span", { class: "flecha" }, "›")))),
    el("div", { class: "seccion" }, "Elegí el tema"),
    el("ul", { class: "lista" }, CATALOGO.map((t, i) => el("li", {},
      el("button", { class: "item", onclick: () => ir("#tema/" + i) },
        el("span", { class: "num" }, numeroTema(i, t.nombre)),
        el("span", { class: "txt" }, el("div", { class: "t1" }, nombreTema(t.nombre)),
          el("div", { class: "t2" }, t.calculos.length + " cálculos")),
        el("span", { class: "flecha" }, "›"))))),
    el("div", { class: "seccion" }, "Más"),
    el("ul", { class: "lista" },
      el("li", {}, el("button", { class: "item", onclick: () => ir("#examenes") },
        el("span", { class: "num" }, "📁"),
        el("span", { class: "txt" }, el("div", { class: "t1" }, "Exámenes guardados"),
          el("div", { class: "t2" }, "Parciales resueltos (ejemplos/*.yaml) y pegar un YAML")),
        el("span", { class: "flecha" }, "›"))),
      el("li", {}, el("button", { class: "item", onclick: () => ir("#diagnostico") },
        el("span", { class: "num" }, "✓"),
        el("span", { class: "txt" }, el("div", { class: "t1" }, "Verificar cálculos en este celular"),
          el("div", { class: "t2" }, "Compara Z, t, χ², F, binomial y Poisson con la compu")),
        el("span", { class: "flecha" }, "›"))),
      el("li", {}, el("button", { class: "item", onclick: abrirGuia },
        el("span", { class: "num" }, "?"),
        el("span", { class: "txt" }, el("div", { class: "t1" }, "Guía de uso"),
          el("div", { class: "t2" }, "Qué función usar según lo que te pregunten")),
        el("span", { class: "flecha" }, "›")))),
  );
}

function verTema(i) {
  const t = CATALOGO[i];
  if (!t) return ir("#inicio");
  cabecera(t.nombre, true);
  vista.replaceChildren(
    el("div", { class: "seccion" }, "Elegí el cálculo"),
    el("ul", { class: "lista" }, t.calculos.map(c => el("li", {},
      el("button", { class: "item", onclick: () => ir(`#calc/${i}/${encodeURIComponent(c.interno)}`) },
        el("span", { class: "txt" }, el("div", { class: "t1" }, c.nombre),
          el("div", { class: "t2" }, c.interno.replace("simple → ", "Simple."))),
        el("span", { class: "flecha" }, "›"))))));
}

function claveCalc(i, interno) { return i + "|" + interno; }

function valorInicial(i, c, p) {
  const propios = memoria[claveCalc(i, c.interno)];
  if (propios && p.nombre in propios) return propios[p.nombre];
  if (p.dato && datosComunes[p.nombre]) return datosComunes[p.nombre];
  return p.defecto;
}

function verCalculo(i, interno) {
  const t = CATALOGO[i];
  const c = t && t.calculos.find(x => x.interno === interno);
  if (!c) return ir("#inicio");
  cabecera(c.nombre, true);
  const clave = claveCalc(i, interno);
  const campos = {};

  const form = el("form", { onsubmit: ev => { ev.preventDefault(); resolver(); } });
  for (const p of c.params) {
    const id = "f-" + p.nombre;
    const inicial = valorInicial(i, c, p);
    let entrada;
    if (p.opciones.length) {
      const ops = p.opciones.includes(inicial) || inicial === "" ? p.opciones : [inicial, ...p.opciones];
      entrada = el("select", { id }, (ops.includes("") ? ops : ["", ...ops]).map(o =>
        el("option", { value: o, selected: o === inicial }, o === "" ? "— (vacío / por defecto)" : o)));
    } else if (TABLAS.has(p.nombre) || LISTAS.has(p.nombre)) {
      entrada = el("textarea", { id, rows: TABLAS.has(p.nombre) ? 4 : 2, autocapitalize: "off", autocorrect: "off", spellcheck: "false",
        placeholder: TABLAS.has(p.nombre) ? "una fila por renglón: 10 22\n20 12" : "valores separados por espacio" });
      entrada.value = TABLAS.has(p.nombre) ? inicial.split(/\s*;\s*/).join("\n") : inicial;
    } else {
      entrada = el("input", { id, type: "text", value: inicial, autocapitalize: "off", autocorrect: "off", spellcheck: "false",
        autocomplete: "off", enterkeyhint: "next" });
      if (!NO_NUMERICOS.has(p.nombre)) entrada.setAttribute("inputmode", "decimal");
    }
    entrada.addEventListener("change", guardar);
    campos[p.nombre] = entrada;
    let control = entrada;
    if (PUEDEN_SER_NEGATIVOS.has(p.nombre) && entrada.tagName === "INPUT") {
      const signo = el("button", { type: "button", class: "signo", "aria-label": "Cambiar el signo", onclick: () => {
        const v = entrada.value.trim();
        entrada.value = v.startsWith("-") || v.startsWith("−") ? v.slice(1) : "-" + v;
        guardar();
        entrada.focus();
      } }, "±");
      control = el("div", { class: "con-signo" }, entrada, signo);
    }
    form.append(el("div", { class: "campo" },
      el("label", { for: id }, el("span", {}, p.simbolo, p.obligatorio ? el("span", { class: "ob" }, " *") : ""),
        el("span", { class: "clave" }, p.nombre)),
      control,
      p.ayuda ? el("div", { class: "ayuda" }, p.ayuda) : null));
  }

  function textos() {
    const out = {};
    for (const p of c.params) {
      let v = campos[p.nombre].value.trim();
      if (TABLAS.has(p.nombre)) v = v.split(/\s*\n\s*/).filter(Boolean).join("; ");
      else if (LISTAS.has(p.nombre)) v = v.replace(/\s*\n\s*/g, " ");
      out[p.nombre] = v;
    }
    return out;
  }
  function guardar() {
    const tx = textos();
    memoria[clave] = tx;
    for (const p of c.params) if (p.dato && tx[p.nombre]) datosComunes[p.nombre] = tx[p.nombre];
    guardarLS("estad-memoria", memoria);
    guardarLS("estad-datos", datosComunes);
  }

  const salida = el("div", { id: "salida" });
  const btn = el("button", { class: "boton principal", type: "button", onclick: resolver }, "Resolver");

  async function resolver() {
    guardar();
    for (const e of document.activeElement ? [document.activeElement] : []) e.blur();
    salida.replaceChildren(el("div", { class: "aviso" }, el("span", { class: "girando" }), "Calculando…"));
    const r = await llamar("resolver", i, interno, textos());
    ultimo[clave] = r;
    guardarLS("estad-ultimo", ultimo);
    mostrar(r, salida);
    salida.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  vista.replaceChildren(
    c.doc ? el("details", { class: "doc" }, el("summary", {}, "Qué hace este cálculo"),
      el("div", { class: "doc-texto", html: markdown(c.doc).html })) : "",
    el("div", { class: "fila-botones" },
      el("button", { class: "boton chico", type: "button", onclick: () => abrirGuia(interno.split("→ ").pop()) }, "Ver en la guía"),
      el("button", { class: "boton chico", type: "button", onclick: () => {
        delete memoria[clave]; delete ultimo[clave];
        for (const p of c.params) if (p.dato) delete datosComunes[p.nombre];
        guardarLS("estad-memoria", memoria); guardarLS("estad-datos", datosComunes); guardarLS("estad-ultimo", ultimo);
        render();
      } }, "Limpiar campos")),
    form, salida,
    el("div", { class: "acciones" }, btn));
  if (ultimo[clave]) mostrar(ultimo[clave], salida);
}

// ---------- la hoja ----------
function mostrar(r, destino) {
  if (!r.ok) {
    destino.replaceChildren(el("div", { class: "error-caja" }, "No se pudo resolver: " + r.error));
    return;
  }
  const textoPlano = r.resultados.map(x => x.texto).join("\n\n");
  const copiar = el("button", { class: "boton chico", type: "button", onclick: async ev => {
    try { await navigator.clipboard.writeText(textoPlano); ev.target.textContent = "Copiado ✓"; }
    catch { ev.target.textContent = "No se pudo copiar"; }
    setTimeout(() => { ev.target.textContent = "Copiar todo"; }, 1500);
  } }, "Copiar todo");
  destino.replaceChildren(...r.resultados.map(hoja), el("div", { class: "fila-botones" }, copiar));
}

function hoja(res) {
  const h = el("section", { class: "hoja" },
    res.aviso ? el("div", { class: "caja rechaza" }, "⚠ " + res.aviso) : null,
    el("h2", {}, res.titulo));
  res.hipotesis.forEach((x, k) => h.append(el("div", { class: "hip" }, x,
    k === 0 && res.riesgo ? el("span", { class: "riesgo" }, res.riesgo) : null)));
  for (const tab of res.tablas) {
    if (tab.titulo) h.append(el("div", { class: "tabla-tit" }, tab.titulo));
    h.append(el("div", { class: "tabla-cont" }, el("table", { class: "t" },
      el("thead", {}, el("tr", {}, tab.columnas.map(c => el("th", {}, c)))),
      el("tbody", {}, tab.filas.map(f => el("tr", { class: String(f[0]) === "Total" ? "total" : null },
        f.map(c => el("td", {}, c))))))));
  }
  for (const [nombre, texto] of [["Valor crítico", res.critico], ["CR", res.cr], ["RD", res.rd]]) {
    if (texto) h.append(el("div", { class: "linea" }, el("span", { class: "etq" }, nombre + ": "), texto));
  }
  if (res.pasos.length) {
    h.append(el("div", { class: "sub" }, "Desarrollo"),
      el("ol", {}, res.pasos.map(p => el("li", { class: p.startsWith("H0") ? "h0" : null }, p))));
  }
  if (res.conclusion) {
    const [primera, ...resto] = res.conclusion.split("\n");
    h.append(el("div", { class: "caja " + res.tipo }, primera));
    if (resto.length) h.append(el("div", { class: "caja estima" }, resto.join("\n")));
  } else if (res.decision) {
    h.append(el("div", { class: "caja " + res.tipo }, res.decision));
  }
  if (res.valores.length) {
    h.append(el("div", { class: "sub" }, "Valores calculados"),
      el("div", { class: "valores" }, res.valores.flatMap(([k, v]) => [el("span", { class: "k" }, k), el("span", {}, v)])));
  }
  return h;
}

// ---------- asistente de planteo (planteo.json) ----------
let planteoPila = [];   // opciones elegidas, en orden: [{nodo, k}]

function verPlanteo() {
  cabecera("Asistente de planteo", true);
  const poner = (...xs) => vista.replaceChildren(...xs.filter(Boolean));
  if (!PLANTEO) { vista.replaceChildren(el("div", { class: "error-caja" }, "No se pudo cargar el asistente.")); return; }
  const N = PLANTEO.nodos;
  let actual = PLANTEO.inicio, fin = null;
  for (const paso of planteoPila) {
    const op = N[paso.nodo].opciones[paso.k];
    if (op.fin) fin = op.fin; else actual = op.ir;
  }
  const volverA = j => { planteoPila = planteoPila.slice(0, j); render(); };
  const camino = planteoPila.length ? el("ol", { class: "camino" }, planteoPila.map((p, j) =>
    el("li", {}, el("button", { type: "button", onclick: () => volverA(j), title: "Cambiar esta respuesta" },
      el("span", { class: "q" }, N[p.nodo].pregunta), el("span", { class: "r" }, N[p.nodo].opciones[p.k].texto))))) : null;
  const botones = el("div", { class: "fila-botones" },
    planteoPila.length ? el("button", { class: "boton chico", type: "button", onclick: () => volverA(planteoPila.length - 1) }, "‹ Cambiar la última respuesta") : null,
    planteoPila.length ? el("button", { class: "boton chico", type: "button", onclick: () => volverA(0) }, "Empezar de nuevo") : null);

  if (!fin) {
    const n = N[actual];
    poner(
      planteoPila.length ? null : el("div", { class: "doc" }, "Contestá unas preguntas cortas sobre el enunciado. Al final te digo qué tema y qué cálculo usar, cómo queda H0, qué caso cargar y por qué. Tocá una respuesta anterior para cambiarla."),
      camino,
      el("h2", { class: "pregunta" }, n.pregunta),
      n.ayuda ? el("div", { class: "ayuda-pregunta" }, n.ayuda) : null,
      el("ul", { class: "lista" }, n.opciones.map((op, k) => el("li", {},
        el("button", { class: "item", onclick: () => { planteoPila.push({ nodo: actual, k }); render(); } },
          el("span", { class: "txt" }, el("div", { class: "t1 normal" }, op.texto)),
          el("span", { class: "flecha" }, "›"))))),
      botones);
    return;
  }

  const i = PLANTEO.modulos.indexOf(fin.modulo);
  const tema = CATALOGO[i], calc = tema && tema.calculos.find(c => c.interno === fin.interno);
  const porques = planteoPila.map(p => N[p.nodo].opciones[p.k].porque).filter(Boolean);
  const cargar = Object.entries(fin.cargar);
  const abrir = el("button", { class: "boton principal", type: "button", onclick: () => {
    const clave = claveCalc(i, fin.interno);
    memoria[clave] = { ...(memoria[clave] || {}), ...fin.cargar };
    delete ultimo[clave];
    guardarLS("estad-memoria", memoria); guardarLS("estad-ultimo", ultimo);
    ir(`#calc/${i}/${encodeURIComponent(fin.interno)}`);
  } }, cargar.length ? "Abrir el cálculo con esto cargado" : "Abrir el cálculo");
  poner(
    camino,
    el("section", { class: "hoja" },
      el("div", { class: "sub" }, tema.nombre),
      el("h2", {}, calc ? calc.nombre : fin.interno),
      fin.planteo.length ? el("div", {}, fin.planteo.map((x, k) => el("div", { class: k === 0 && x.startsWith("H0") ? "hip" : "linea" }, x))) : null,
      porques.length ? el("div", { class: "sub" }, "Por qué") : null,
      porques.length ? el("ol", {}, porques.map(x => el("li", {}, x))) : null,
      cargar.length ? el("div", { class: "sub" }, "Se carga solo en el formulario") : null,
      cargar.length ? el("div", { class: "valores" }, cargar.flatMap(([k, v]) => [el("span", { class: "k" }, k), el("span", {}, v === "" ? "(vacío)" : v)])) : null,
      fin.consejos.length ? el("div", { class: "sub" }, "Ojo") : null,
      fin.consejos.length ? el("ul", {}, fin.consejos.map(x => el("li", { html: enLinea(x) }))) : null),
    el("div", { class: "acciones" }, abrir),
    botones);
}

// ---------- diagnóstico ----------
async function verDiagnostico() {
  cabecera("Verificar cálculos", true);
  const salida = el("div", {}, el("div", { class: "aviso" }, el("span", { class: "girando" }), "Comparando…"));
  vista.replaceChildren(
    el("div", { class: "doc" }, "Calcula en este celular unos 600 valores (fractiles Z, t, χ², F; binomial y Poisson " +
      "acumuladas; Gamma; beta) y los compara con los que da scipy en la compu. Para probar todo el resolvedor " +
      "(los mismos casos que la suite de pytest), abrí «Pruebas completas»."),
    salida,
    el("div", { class: "fila-botones" }, el("a", { class: "boton chico", href: "pruebas.html" }, "Pruebas completas")));
  let esperados;
  try { esperados = await (await fetch("diagnostico.json")).json(); }
  catch { salida.replaceChildren(el("div", { class: "error-caja" }, "No se pudo leer diagnostico.json")); return; }
  await new Promise(ok => setTimeout(ok, 30));
  const r = E.diagnostico(esperados);
  const resumen = r.distintos.length === 0
    ? el("div", { class: "caja norechaza" }, `✓ Los ${r.total} valores dan igual que scipy en la compu.`)
    : el("div", { class: "caja rechaza" },
        `⚠ ${r.distintos.length} de ${r.total} valores dan distinto en este celular: mandale una captura a Claude.`);
  const lista = r.distintos.length ? el("section", { class: "hoja" },
    el("div", { class: "sub" }, "Valores distintos (celular · compu)"),
    el("div", { class: "valores" }, r.distintos.flatMap(([e, a, b]) => [el("span", { class: "k" }, e), el("span", {}, a + " · " + b)]))) : null;
  salida.replaceChildren(resumen, ...(lista ? [lista] : []));
}

// ---------- exámenes guardados ----------
function verExamenes() {
  cabecera("Exámenes guardados", true);
  const cont = [];
  for (const ex of EXAMENES) {
    cont.push(el("div", { class: "seccion" }, ex.archivo.replace(/\.ya?ml$/, "").replace(/_/g, " ")));
    if (ex.descripcion) cont.push(el("div", { class: "archivo-desc" }, ex.descripcion));
    for (const p of ex.problemas) {
      const salida = el("div");
      const ver = el("button", { class: "boton chico", type: "button", onclick: async () => {
        salida.replaceChildren(el("div", { class: "aviso" }, el("span", { class: "girando" }), "Calculando…"));
        mostrar(await llamar("resolver_examen", p.problema), salida);
      } }, "Ver resolución");
      const cargas = p.cargas.map(cg => el("button", { class: "boton chico", type: "button", onclick: () => {
        memoria[claveCalc(cg.tema, cg.interno)] = cg.textos;
        guardarLS("estad-memoria", memoria);
        delete ultimo[claveCalc(cg.tema, cg.interno)];
        ir(`#calc/${cg.tema}/${encodeURIComponent(cg.interno)}`);
      } }, p.cargas.length > 1 ? "Cargar " + cg.interno.replace("simple → ", "") : "Cargar en el formulario"));
      cont.push(el("div", { class: "problema" }, el("div", { class: "t1" }, p.titulo),
        el("div", { class: "fila-botones" }, ver, cargas), salida));
    }
  }
  const area = el("textarea", { placeholder: "- titulo: \"Mi ejercicio\"\n  tema: media\n  funcion: ensayo\n  datos: {mu0: 500, caso: I, alpha: 0.05, n: 16, xbar: 510, S: 20}",
    autocapitalize: "off", autocorrect: "off", spellcheck: "false" });
  area.value = leerLS("estad-yaml", "");
  const salidaYaml = el("div");
  const archivo = el("input", { type: "file", accept: ".yaml,.yml,.txt,text/plain", hidden: true, onchange: async ev => {
    const f = ev.target.files[0]; if (f) { area.value = await f.text(); guardarLS("estad-yaml", area.value); }
  } });
  cont.push(
    el("div", { class: "seccion" }, "Resolver un YAML propio"),
    el("div", { class: "pegar" }, area),
    el("div", { class: "fila-botones" },
      el("button", { class: "boton chico", type: "button", onclick: async () => {
        guardarLS("estad-yaml", area.value);
        salidaYaml.replaceChildren(el("div", { class: "aviso" }, el("span", { class: "girando" }), "Calculando…"));
        mostrar(await llamar("resolver_yaml", area.value), salidaYaml);
      } }, "Resolver YAML"),
      el("button", { class: "boton chico", type: "button", onclick: () => archivo.click() }, "Abrir archivo…"), archivo),
    salidaYaml);
  vista.replaceChildren(...cont);
}

// ---------- guía de uso (docs/GUIA_DE_USO.md) ----------
let guiaCargada = false;
function escapar(s) { return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
function enLinea(s) {
  const codigos = [];
  s = s.replace(/`([^`]+)`/g, (_, c) => { codigos.push(c); return "\u0000" + (codigos.length - 1) + "\u0000"; });
  s = escapar(s)
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/(^|[^\w*])\*(?!\s)(.+?)\*(?!\w)/g, "$1<em>$2</em>")
    .replace(/\[([^\]]+)\]\(([^)]+)\)/g, (_, t, u) => `<a href="${u.startsWith("#") ? u : "#"}">${t}</a>`);
  return s.replace(/\u0000(\d+)\u0000/g, (_, k) => "<code>" + escapar(codigos[+k]) + "</code>");
}
function slug(t) { return "g-" + t.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^\w]+/g, "-").replace(/^-|-$/g, ""); }
function markdown(md) {
  const L = md.replace(/\r/g, "").split("\n");
  let html = "", i = 0;
  const indice = [];
  const esTabla = l => /^\s*\|.*\|\s*$/.test(l);
  const esLista = l => /^(\s*)([-*]|\d+\.)\s+/.test(l);
  while (i < L.length) {
    const l = L[i];
    if (/^```/.test(l)) {
      const buf = []; i++;
      while (i < L.length && !/^```/.test(L[i])) buf.push(L[i++]);
      i++; html += "<pre><code>" + escapar(buf.join("\n")) + "</code></pre>"; continue;
    }
    const h = l.match(/^(#{1,4})\s+(.*)$/);
    if (h) {
      const n = h[1].length, id = slug(h[2]);
      if (n === 2 || n === 3) indice.push({ n, id, texto: h[2] });
      html += `<h${n} id="${id}">${enLinea(h[2])}</h${n}>`; i++; continue;
    }
    if (/^\s*(---|\*\*\*)\s*$/.test(l)) { html += "<hr>"; i++; continue; }
    if (/^>\s?/.test(l)) {
      const buf = [];
      while (i < L.length && /^>\s?/.test(L[i])) buf.push(L[i++].replace(/^>\s?/, ""));
      html += "<blockquote>" + markdown(buf.join("\n")).html + "</blockquote>"; continue;
    }
    if (esTabla(l) && i + 1 < L.length && /^\s*\|[\s:|-]+\|\s*$/.test(L[i + 1])) {
      const celdas = x => x.trim().replace(/^\||\|$/g, "").split("|").map(c => c.trim());
      html += "<table><thead><tr>" + celdas(l).map(c => "<th>" + enLinea(c) + "</th>").join("") + "</tr></thead><tbody>";
      i += 2;
      while (i < L.length && esTabla(L[i])) html += "<tr>" + celdas(L[i++]).map(c => "<td>" + enLinea(c) + "</td>").join("") + "</tr>";
      html += "</tbody></table>"; continue;
    }
    if (esLista(l)) {
      // listas anidadas por sangría
      const pila = [];
      while (i < L.length && (esLista(L[i]) || (/^\s{2,}\S/.test(L[i]) && pila.length))) {
        const m = L[i].match(/^(\s*)([-*]|\d+\.)\s+(.*)$/);
        if (!m) { html += " " + enLinea(L[i].trim()); i++; continue; }
        const nivel = m[1].length, tipo = /\d/.test(m[2]) ? "ol" : "ul";
        while (pila.length && nivel < pila[pila.length - 1].nivel) html += "</li></" + pila.pop().tipo + ">";
        if (!pila.length || nivel > pila[pila.length - 1].nivel) { html += "<" + tipo + ">"; pila.push({ nivel, tipo }); }
        else html += "</li>";
        html += "<li>" + enLinea(m[3]); i++;
      }
      while (pila.length) html += "</li></" + pila.pop().tipo + ">";
      continue;
    }
    if (!l.trim()) { i++; continue; }
    const buf = [];
    while (i < L.length && L[i].trim() && !/^(#{1,4}\s|```|>|\s*\|)/.test(L[i]) && !esLista(L[i]) && !/^\s*---\s*$/.test(L[i])) buf.push(L[i++]);
    html += "<p>" + enLinea(buf.join(" ")) + "</p>";
  }
  return { html, indice };
}

async function cargarGuia() {
  if (guiaCargada) return;
  let md;
  try { md = await (await fetch(RAIZ + "docs/GUIA_DE_USO.md")).text(); }
  catch { $("#guia-texto").textContent = "No se pudo cargar la guía (abrí la app una vez con conexión)."; return; }
  const { html, indice } = markdown(md);
  $("#guia-texto").innerHTML = html;
  $("#guia-indice").replaceChildren(...indice.map(x => el("a", { href: "#", class: "n" + x.n, onclick: ev => {
    ev.preventDefault(); $("#guia-indice").hidden = true; document.getElementById(x.id).scrollIntoView();
  } }, x.texto)));
  $("#guia-texto").addEventListener("click", ev => {
    const a = ev.target.closest("a"); if (!a) return;
    ev.preventDefault();
    const destino = a.getAttribute("href").startsWith("#") && document.getElementById(slug(decodeURIComponent(a.getAttribute("href").slice(1))));
    if (destino) destino.scrollIntoView();
  });
  guiaCargada = true;
}

let marcas = [], marcaActual = -1;
function buscarEnGuia(q) {
  const raiz = $("#guia-texto");
  raiz.querySelectorAll("mark").forEach(m => m.replaceWith(...m.childNodes));
  raiz.normalize();
  marcas = []; marcaActual = -1;
  q = q.trim();
  if (!q) { $("#guia-cuenta").textContent = ""; return; }
  const sinAcentos = s => s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
  const nq = sinAcentos(q);
  const nodos = [];
  const tw = document.createTreeWalker(raiz, NodeFilter.SHOW_TEXT);
  while (tw.nextNode()) nodos.push(tw.currentNode);
  for (const n of nodos) {
    const original = n.nodeValue;
    // solo letras sin marcas combinantes en la consulta: la comparación es por posición en el texto normalizado
    const norm = sinAcentos(original);
    if (norm.length !== original.length || !norm.includes(nq)) {
      if (!original.toLowerCase().includes(q.toLowerCase())) continue;
    }
    const base = norm.length === original.length ? norm : original.toLowerCase();
    const buscado = norm.length === original.length ? nq : q.toLowerCase();
    const frag = document.createDocumentFragment();
    let desde = 0, k;
    while ((k = base.indexOf(buscado, desde)) !== -1) {
      frag.append(original.slice(desde, k));
      const m = el("mark", {}, original.slice(k, k + buscado.length));
      marcas.push(m); frag.append(m);
      desde = k + buscado.length;
    }
    frag.append(original.slice(desde));
    n.replaceWith(frag);
  }
  irAMarca(0);
}
function irAMarca(k) {
  if (!marcas.length) { $("#guia-cuenta").textContent = "0"; return; }
  if (marcaActual >= 0) marcas[marcaActual].classList.remove("actual");
  marcaActual = (k + marcas.length) % marcas.length;
  marcas[marcaActual].classList.add("actual");
  marcas[marcaActual].scrollIntoView({ block: "center" });
  $("#guia-cuenta").textContent = `${marcaActual + 1}/${marcas.length}`;
}

async function abrirGuia(buscar) {
  $("#guia").hidden = false;
  document.body.style.overflow = "hidden";
  await cargarGuia();
  if (typeof buscar === "string" && buscar) { $("#guia-q").value = buscar; buscarEnGuia(buscar); }
}
function cerrarGuia() { $("#guia").hidden = true; document.body.style.overflow = ""; }
$("#btn-guia").addEventListener("click", () => abrirGuia());
$("#guia-cerrar").addEventListener("click", cerrarGuia);
$("#guia-indice-btn").addEventListener("click", () => { $("#guia-indice").hidden = !$("#guia-indice").hidden; });
let temporizador;
$("#guia-q").addEventListener("input", ev => { clearTimeout(temporizador); temporizador = setTimeout(() => buscarEnGuia(ev.target.value), 250); });
$("#guia-q").addEventListener("keydown", ev => { if (ev.key === "Enter") { ev.preventDefault(); irAMarca(marcaActual + (ev.shiftKey ? -1 : 1)); } });
$("#guia-sig").addEventListener("click", () => irAMarca(marcaActual + 1));
$("#guia-ant").addEventListener("click", () => irAMarca(marcaActual - 1));
// Con teclado (iPad o compu), Shift+M abre la guía como en la interfaz de escritorio; Esc la cierra.
document.addEventListener("keydown", ev => {
  const escribiendo = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName);
  if (ev.key === "M" && ev.shiftKey && !escribiendo) { ev.preventDefault(); abrirGuia(); }
  if (ev.key === "Escape" && !$("#guia").hidden) cerrarGuia();
});

// ---------- arranque ----------
async function arrancar() {
  if ("serviceWorker" in navigator && location.protocol !== "file:") {
    navigator.serviceWorker.register("sw.js").catch(() => {});
  }
  let firmas;
  try {
    [CATALOGO, EXAMENES, firmas, PLANTEO] = await Promise.all(["catalogo.json", "examenes.json", "firmas.json", "planteo.json"].map(a => fetch(a).then(r => r.json())));
    E.iniciar(firmas, CATALOGO);
    ponerEstado("Listo · funciona sin conexión ✓", "listo");
  } catch {
    vista.replaceChildren(el("div", { class: "error-caja" }, "No se pudo cargar la app. Abrila una vez con conexión."));
    return;
  }
  render();
  cargarGuia();      // la guía también queda lista de antemano
}
arrancar();
