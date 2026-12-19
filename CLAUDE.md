# Contexto para Claude Code — resolvedor de Estadística Aplicada

Paquete Python (`estad/`) que resuelve los ejercicios de la materia Estadística Aplicada, cátedra del Ing. Sergio Dopazo. Usa el apunte del profesor y la Guía de Problemas 2026.

Fechas: el 2do parcial (Temas IV–VIII) es el 30/11 a las 18:45 y el recuperatorio el 07/12.

## Regla de oro

**No salirse del material teórico del profesor.** Algunas convenciones suyas difieren del estándar de la materia. Cuando un resultado no coincide con la guía, primero se sospecha de redondeos o fórmulas alternativas del apunte. Nunca se "corrige" con la teoría estándar sin preguntarle al usuario, que tiene apuntes en papel para consultar.

## Convenciones del profesor (implementadas — no cambiar sin consultar)

### Ensayos de hipótesis

- Método del valor crítico "a priori". No se usa valor p ni estadístico pivotal, salvo en Chi² y regresión.
- Elección de H0:
  - criterio optimista para control o recepción;
  - criterio pesimista para inversión;
  - "a la luz de los datos" significa unilateral en la dirección que muestran los datos.
- caso I: H0 con ≤ (cola derecha); caso II: H0 con ≥; caso III: bilateral.

### Tamaños de muestra

- n siempre se redondea hacia arriba.
- Población finita: primero se redondea n∞ hacia arriba.
- Ecuación de García con 3 variantes de "a". En la variante Poisson los Z van invertidos (apunte p. 46). Después n = ν + 1, redondeado hacia arriba.
- Aproximación Normal para p: n = (Z/e)²·p̂(1−p̂) + 1.

### Comparación de dos poblaciones

- Welch: ν se redondea hacia abajo.
- Prueba F previa antes de comparar medias: α = 10 %, con el S mayor en el numerador.
- Comparación porcentual: δ* = μ1 − h·μ2.
- Cuando se pide solo el máximo o solo el mínimo, el intervalo es de un solo límite, cuantil (1−α). Cuando se pide un intervalo, es bilateral con (1−α/2).

### Bernoulli

- Estimación y ensayos con la binomial exacta (Fb/Gb).

### Chi²

- Fe ≥ 5: si no se cumple, se amalgaman clases. En los ajustes continuos se agregan las clases de las colas con Fo = 0 (apunte, VI-14).
- n ≥ 60.
- ν = k − 1 − p.

### Regresión

- Existencia: |tc| > t(1−α; n−2) y además |r| ≥ 0,7.
- r² mínimos: 0,4 / 0,6 / 0,8 / 0,9.
- Múltiple: DET > 0,1; Cp/p < 5; R² parcial = 1 − (1−R²)/(1−rᵢ²).

Más detalle en `docs/convenciones.md`.

## Estructura

- `estad/core.py`: distribuciones (Z, T, C, F, Fb/Gb, Fp/Gp), redondeos, García y `Resultado`, que guarda valores, decisión y pasos redactados como en la guía.
- Un módulo por tema:
  - `media` (I)
  - `varianza` (II)
  - `bernoulli` (III)
  - `comp_varianzas` (IV)
  - `comp_medias` (V)
  - `chi2` (VI)
  - `regresion` (VII y VIII)
- `estad/__main__.py`: menú interactivo (`python -m estad`) y `python -m estad resolver archivo.yaml`. Cada función nueva se agrega al dict `TEMAS`. El menú pide los parámetros leyendo la firma de la función, así que no uses `**kwargs` en funciones públicas.
- `estad/gui.py`: interfaz gráfica en tkinter (`python -m estad gui`). Arma el formulario con la firma de cada función, igual que el menú; las opciones de los desplegables y las ayudas están en `OPCIONES` y `AYUDA` (las que dependen del cálculo, en `OPCIONES_FUNCION` y `AYUDA_FUNCION`; usar `meta.ayuda(fn, param)`). Shift+M abre `docs/GUIA_DE_USO.md` en una ventana (Markdown simple pintado en un `tk.Text`); si se agregan funciones u opciones, actualizar también esa guía.
- `estad/meta.py`: nombres, símbolos, `OPCIONES`, `AYUDA` y la lectura y ejecución de un cálculo (`leer`, `resolver`). Lo usan `gui.py` y la app del celular; no importa tkinter.
- `estad/planteo.py`: asistente de planteo. Es un árbol de preguntas sobre el enunciado que lleva a tema, cálculo, H0, caso y criterio. Arranca por lo que pide el enunciado (`_por_pregunta`: estimar, máximo o mínimo, ensayo, n, β, plan, α*, Chi², regresión) con caminos redundantes a propósito; el arranque viejo por el tipo de datos quedó en el nodo `datos` («No sé: guiame por cómo son los datos»), con el porqué de cada respuesta y los campos a precargar. Hay una sola fuente: `web/generar.py` lo escribe en `web/planteo.json`, que la app solo recorre (no hay lógica para traducir a JS). También lo usan `python -m estad planteo`, la opción `a` del menú y el botón de `gui.py`. `tests/test_planteo.py` verifica que cada resultado abra un cálculo existente con campos válidos y que los casos sigan las convenciones. Si se agrega o cambia un cálculo, revisar el árbol.
- `estad/explicaciones.py`: texto de «Qué hace este cálculo» (Markdown simple) para la app, la interfaz y el menú; si una función no está, se usa su docstring. Los Temas I–III ya tienen explicación y su resolución arranca con «Datos:», explica la distribución y la cola, muestra cada fórmula con los números y termina con «Se interpreta:»; mantener ese estilo al tocar o agregar cálculos.
- `web/`: app del celular (PWA en GitHub Pages, desde la raíz de `main`). Los cálculos están **traducidos a JavaScript** en `web/js/` (`core.js`, un archivo por tema, `estad.js` como puente y `yaml.js`): mismas fórmulas, convenciones y textos que Python. **Todo cambio en un módulo de Python se replica en su `.js`.** Después correr `python web/generar.py` (catálogo, firmas, exámenes y diagnóstico; `tests/test_web.py` lo verifica), `python web/grabar_casos.py` (graba cada llamada de la suite de pytest en `web/js/casos.json`; tarda cerca de una hora; si solo cambió el texto o el cálculo de funciones ya grabadas, alcanza con `python web/actualizar_casos.py media varianza …`, que rehace esos módulos y los exámenes en segundos) y abrir `web/pruebas.html`, que exige el mismo texto, valores (1e‑9), decisión y errores en los 2.637 casos. Si cambia la lista de archivos de la app, subir `VERSION` en `web/sw.js`; en cada cambio de `app.js` o `estilos.css`, subir el `?v=` en `web/index.html`. En el formulario, los campos de un solo número abren el teclado numérico (`inputmode="decimal"`, salvo `NO_NUMERICOS`) y los que pueden ser negativos (`PUEDEN_SER_NEGATIVOS`) llevan un botón ±, porque el teclado decimal del iPhone no tiene «−». Los colores imitan la app Probability Distributions (fondo #f4f4f4, títulos rojos, botones «píldora» grises, resultado en salmón #ffa3a3) y la app es siempre clara (`color-scheme: light`), también con el celular en modo oscuro. La pantalla «Verificar cálculos» compara las distribuciones del celular con scipy (`web/diagnostico.json`).
- `tests/test_guia.py` y `tests/test_guia_completa.py`: cada test reproduce un ejercicio de la guía con su respuesta; entre los dos cubren todos los ejercicios con respuesta. `tests/test_parciales.py`: parciales y finales reales corregidos. En total 175 pasan y 1 xfail (`tests/test_aprox_chi.py`: χ² con ν > 150; `tests/test_planteo.py`: asistente; `tests/test_riesgos.py`: α + β ≥ 1 da error y β > 0,5 avisa; `tests/test_comprobacion.py`: comprobación de n; `tests/test_datos.py`: x̄, n y S desde los datos; `tests/test_aql.py`: AQL/LTPD ↔ α/β; `tests/test_relacion.py`: n por relación desde el intervalo anterior). Correr `python -m pytest -q` después de cada cambio.
- `caso` acepta I, II y III en todos los ensayos (III = bilateral, α/2 por cola). Un caso desconocido da `ValueError`: nunca se toma en silencio como otro caso.
- `docs/GUIA_DE_USO.md`: guía para el alumno por tipo de pregunta (`python -m estad ayuda`). Si agregás o cambiás una función, actualizala.
- En `comp_medias.comparar`, `comparar_agrupados` y `apareadas`, `caso` y `alpha` valen `None` por defecto: con `conf` y sin ellos solo se estima; sin `conf` el ensayo usa caso I y α = 0,05.
- `ejemplos/*.yaml`: ejemplos de los parciales. `parcial_alternativo.yaml` es un parcial real resuelto.

## Material del profesor

El libro teórico (apunte de Dopazo, 127 páginas: Estimación, Ensayos, Comparación, Chi², Regresión y Apéndice A) y la guía 2026 están en `Downloads/OneDrive_1_16-11-2026.zip`. Al extraer el texto con `pdftotext`, las letras griegas salen como caracteres U+F0xx (fuente Symbol): hay que restarles 0xF000 y mapearlos (a→α, b→β, c→χ, n→ν, m→μ, s→σ, ...).

## Diferencias entre la guía y el apunte (revisadas con el libro)

- **III-3b:** con r = 0, el apunte usa α (0,2057) y la guía α/2 (0,2589). Por defecto, el apunte (`bernoulli.intervalo(r0_alfa=...)`).
- **III-18:** el apunte no define el criterio de "solución óptima" del plan exacto; `plan_exacto` reproduce 9 de los 10 planes de la guía. Único `xfail`.
- **III-16b, IV-5b, VII-13e, VIII-2b:** erratas de la guía; los tests verifican el valor del apunte (ver README).
- **Aproximación de Poisson para n (resuelto):** el apunte (Ensayos, pp. 46-47) usa una "a" distinta para cada caso: caso I a = (Z(1−β) + Z(1−α)∛R)/(2(∛R−1)) con ν = 2rc; caso II a = (Z(1−α) + Z(1−β)∛R)/(2(∛R−1)) con ν = 2rc + 2. La guía redondea rc = ⌊ν/2⌋ (caso I) o ⌈(ν−2)/2⌉ (caso II) e informa el rc crítico del n final.
- **scipy en el iPhone (resuelto):** en Safari, el scipy de Pyodide devolvió nan en `binom.cdf(199, 200, 0.8)` (en Chrome y en la compu da 1). Por eso la app pasó a JavaScript (sin scipy). En Python, `Fb`, `Gb`, `Fp`, `Gp` y las binomiales de `plan_exacto` usan scipy y, solo donde da nan, la suma exacta término a término (`core.binom_cola_exacta`, `poisson_cola_exacta`). `tests/test_respaldo_nan.py` simula el scipy roto.
- **Chi² con clases en las colas (resuelto):** el apunte (VI-14) agrega las clases "≤ límite inferior" y "> límite superior" con Fo = 0; si su Fe es chica se amalgaman con la vecina. `ajuste_continuo` lo hace si se le pasan `extremos` o `marcas`.

- **García en el ensayo de σ, caso II (resuelto):** el apunte (Ensayos, pp. 38 y 40) invierte los Z en el caso II: a = (Z(1−β) + Z(1−α)∛R)/(2(∛R−1)). `varianza.n_alfa_beta` usaba la del caso I para los dos; con la del apunte, n coincide con la búsqueda exacta.
- **Comprobación de n:** todo tamaño de muestra termina con `core.comprobar_n`: con el n redondeado recalcula lo que n tenía que garantizar (e, β o B/A), muestra que cumple y que n − 1 no (o aclara que la fórmula es aproximada). En Bernoulli, los planes por aproximación se comprueban con la binomial exacta (`_comprobar_plan`). Un cálculo nuevo de n tiene que llamarla.

- **Datos crudos en los Temas I y II:** `intervalo`, `ensayo`, `alfa_posteriori` y `n_para_error` de media, e `intervalo` y `ensayo` de varianza, aceptan `datos`; `core.de_datos` calcula x̄, n y S (lo cargado a mano manda) y lo muestra con la fórmula. Por eso x̄ y n (y S en varianza) ya no son obligatorios en esas firmas: si faltan sin datos, `ValueError` claro.

- **«Disminuir un X % la relación del intervalo anterior»:** `varianza.n_relacion` y `comp_varianzas.n_relacion` aceptan, en vez de R, los límites `A` y `B` del intervalo anterior y `reduccion` (0,30 o 30): R = (B/A)·(1 − X/100), con el paso escrito (`core.relacion_pedida`). R a mano sigue igual.

- **χ² con ν > 150 (resuelto):** el apunte (Estimación, p. 14) aproxima χ²(p; ν) ≈ ½(Z(p) + √(2ν−1))². El cálculo usa el valor exacto (coincide con Probability Distributions del celular) y la resolución agrega una línea con la aproximación del apunte (`core.nota_chi`), en `varianza` y `chi2`.

## Estilo

Todo en castellano: mensajes, pasos y nombres. Los números se muestran con coma decimal (`fmt`). Cada resultado tiene que poder copiarse en un examen: H0, valor crítico, condición de rechazo y conclusión.
