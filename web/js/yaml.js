// Lector de YAML para los exámenes guardados (el subconjunto que usan ejemplos/*.yaml):
// listas con "- ", mapas por indentación, listas y mapas entre [ ] y { }, comentarios con #,
// textos con o sin comillas, números, true/false/null. Los valores se interpretan como YAML 1.1 (pyyaml).

function sinComentario(linea) {
  let q = null;
  for (let i = 0; i < linea.length; i++) {
    const c = linea[i];
    if (q) { if (c === q) q = null; continue; }
    if (c === '"' || c === "'") q = c;
    else if (c === "#" && (i === 0 || /\s/.test(linea[i - 1]))) return linea.slice(0, i);
  }
  return linea;
}

function escalar(t) {
  t = t.trim();
  if (t === "" || t === "~" || /^(null|Null|NULL)$/.test(t)) return null;
  if (/^(true|True|TRUE|yes|Yes|YES|on|On|ON)$/.test(t)) return true;
  if (/^(false|False|FALSE|no|No|NO|off|Off|OFF)$/.test(t)) return false;
  if (t[0] === '"') return JSON.parse(t);
  if (t[0] === "'") return t.slice(1, -1).replace(/''/g, "'");
  if (/^[-+]?(0|[1-9][0-9_]*)$/.test(t)) return parseInt(t.replace(/_/g, ""), 10);
  if (/^[-+]?([0-9][0-9_]*)?\.[0-9_]*([eE][-+][0-9]+)?$/.test(t) && /\d/.test(t)) return parseFloat(t.replace(/_/g, ""));
  if (/^[-+]?\.(inf|Inf|INF)$/.test(t)) return t[0] === "-" ? -Infinity : Infinity;
  if (/^\.(nan|NaN|NAN)$/.test(t)) return NaN;
  return t;
}

// Flujo: [a, b, [c]], {k: v}
function flujo(s) {
  let i = 0;
  const blancos = () => { while (i < s.length && /\s/.test(s[i])) i++; };
  const valor = () => {
    blancos();
    if (s[i] === "[") {
      i++; const out = [];
      blancos();
      if (s[i] === "]") { i++; return out; }
      for (;;) {
        out.push(valor()); blancos();
        if (s[i] === ",") { i++; blancos(); if (s[i] === "]") { i++; return out; } continue; }
        if (s[i] === "]") { i++; return out; }
        throw new Error("YAML: falta ] en " + s);
      }
    }
    if (s[i] === "{") {
      i++; const out = {};
      blancos();
      if (s[i] === "}") { i++; return out; }
      for (;;) {
        blancos();
        const ini = i;
        let q = null;
        while (i < s.length) {
          const c = s[i];
          if (q) { if (c === q) q = null; i++; continue; }
          if (c === '"' || c === "'") { q = c; i++; continue; }
          if (c === ":" && (s[i + 1] === " " || s[i + 1] === "," || s[i + 1] === "}" || s[i + 1] === undefined)) break;
          i++;
        }
        const clave = escalar(s.slice(ini, i));
        i++;
        out[String(clave)] = valor(); blancos();
        if (s[i] === ",") { i++; continue; }
        if (s[i] === "}") { i++; return out; }
        throw new Error("YAML: falta } en " + s);
      }
    }
    // escalar hasta , ] } (respetando comillas)
    const ini = i;
    let q = null;
    while (i < s.length) {
      const c = s[i];
      if (q) { if (c === q) q = null; i++; continue; }
      if ((c === '"' || c === "'") && i === ini) { q = c; i++; continue; }
      if (c === "," || c === "]" || c === "}") break;
      i++;
    }
    return escalar(s.slice(ini, i));
  };
  const v = valor();
  return v;
}

function valorEnLinea(t) {
  t = t.trim();
  if (t[0] === "[" || t[0] === "{") return flujo(t);
  return escalar(t);
}

// Separa "clave: valor" (la clave puede ir entre comillas)
function claveValor(t) {
  let q = null;
  for (let i = 0; i < t.length; i++) {
    const c = t[i];
    if (q) { if (c === q) q = null; continue; }
    if (c === '"' || c === "'") { if (i === 0) q = c; continue; }
    if (c === ":" && (i + 1 === t.length || t[i + 1] === " ")) return [String(escalar(t.slice(0, i))), t.slice(i + 1)];
  }
  return null;
}

export function leerYaml(texto) {
  const lineas = [];
  for (const cruda of String(texto).replace(/\r/g, "").split("\n")) {
    const l = sinComentario(cruda).replace(/\s+$/, "");
    if (!l.trim() || l.trim() === "---") continue;
    lineas.push({ ind: l.length - l.trimStart().length, txt: l.trim() });
  }
  let i = 0;
  // Bloque con indentación ind: lista o mapa
  const bloque = (ind) => {
    if (i >= lineas.length) return null;
    if (lineas[i].txt.startsWith("- ") || lineas[i].txt === "-") return lista(lineas[i].ind);
    if (claveValor(lineas[i].txt)) return mapa(lineas[i].ind);
    const v = valorEnLinea(lineas[i].txt); i++; return v;
  };
  const lista = (ind) => {
    const out = [];
    while (i < lineas.length && lineas[i].ind === ind && (lineas[i].txt.startsWith("- ") || lineas[i].txt === "-")) {
      const resto = lineas[i].txt.slice(1).trim();
      if (!resto) { i++; out.push(i < lineas.length && lineas[i].ind > ind ? bloque(lineas[i].ind) : null); continue; }
      if (claveValor(resto) && resto[0] !== "{" && resto[0] !== "[") {
        // "- clave: valor" abre un mapa cuya indentación es la del texto después del guion
        const indMapa = ind + (lineas[i].txt.length - lineas[i].txt.slice(1).trimStart().length);
        lineas[i] = { ind: indMapa, txt: resto };
        out.push(mapa(indMapa));
      } else {
        out.push(valorEnLinea(resto));
        i++;
      }
    }
    return out;
  };
  const mapa = (ind) => {
    const out = {};
    while (i < lineas.length && lineas[i].ind === ind) {
      const kv = claveValor(lineas[i].txt);
      if (!kv) throw new Error("YAML: no entiendo la línea «" + lineas[i].txt + "»");
      const [k, v] = kv;
      i++;
      if (v.trim()) out[k] = valorEnLinea(v);
      else if (i < lineas.length && (lineas[i].ind > ind || (lineas[i].ind === ind && lineas[i].txt.startsWith("- ")))) out[k] = bloque(lineas[i].ind);
      else out[k] = null;
    }
    return out;
  };
  if (!lineas.length) return null;
  return bloque(lineas[0].ind);
}
