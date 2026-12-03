# Guía de uso: qué hacer según lo que te pregunten

Esta guía sirve para el parcial. Para cada tipo de pregunta te dice:

- **qué función usar** (tema y cálculo del menú);
- **qué datos cargar**;
- **qué línea mirar** en la salida;
- **qué escribir** en la hoja.

Todo sigue las convenciones del apunte del Ing. Dopazo (ver `docs/convenciones.md`).

> En la interfaz gráfica se abre con **Shift+M** (o el botón «Guía de uso»). Desde la terminal: `python -m estad ayuda`

---

## 1. Las tres formas de usar el programa

| Forma | Comando | Cuándo conviene |
|---|---|---|
| Interfaz gráfica (recomendada) | `python -m estad gui` | Elegís tema y cálculo y completás un formulario. Cada campo tiene una ayuda debajo; los nombres son los mismos de esta guía. |
| App del celular | Abrir la página de GitHub Pages y «Agregar a pantalla de inicio» | Lo mismo que la interfaz gráfica, en el celular y sin conexión. Corre el mismo código Python. |
| Menú interactivo | `python -m estad` | Un ejercicio suelto. Te pide los datos de a uno. |
| Archivo YAML | `python -m estad resolver mi_parcial.yaml` | Un parcial entero: cargás todo una vez y lo corrés. |
| Python | `from estad import comp_medias` … | Cuando necesitás algo que el menú no pide (por ejemplo, `params` de un modelo). |

### La app del celular

- **Instalarla (iPhone):** abrir la página en **Safari**, tocar **Compartir → Agregar a pantalla de inicio**. La primera vez tiene que haber conexión (baja menos de 1 MB). Desde ahí abre sin conexión.
- **Los cálculos** son el mismo resolvedor traducido a JavaScript: abre al instante y no necesita Python. Verde «Listo · funciona sin conexión ✓»: ya se puede resolver.
- **Tema → cálculo → formulario → Resolver.** Abajo aparece lo que va en la hoja: hipótesis, tablas, valor crítico, CR, RD, desarrollo, conclusión y valores. «Copiar todo» lo copia como texto.
- **Listas y tablas:** en las listas, un número por espacio o por renglón. En `tabla` y `X`, **una fila por renglón** (equivale al `;`).
- **Lo cargado se guarda** en cada cálculo, y los datos (`x`, `y`, `n1`, `x1`, `tabla`…) pasan de un cálculo a otro, igual que en la interfaz gráfica.
- **📁 Exámenes guardados:** los parciales de `ejemplos/*.yaml`. «Ver resolución» los resuelve tal cual. «Cargar en el formulario» los pasa al formulario para **cambiarles los números** si te toman uno parecido. También se puede pegar o abrir un YAML propio.
- **Guía:** el botón **?** (o Shift+M con teclado). Tiene buscador e índice (☰). En cada cálculo, «Ver en la guía» busca esa función.
- **✓ Verificar cálculos en este celular** (en el inicio, abajo de todo): compara unos 600 valores de Z, t, χ², F, binomial y Poisson con los de scipy en la compu. Si dice que todo da igual, los cálculos del celular son los mismos. «Pruebas completas» corre en el celular los 2.597 casos de la suite de tests (tiene que decir 2597 de 2597).
- **Si un resultado sale con «nan»**, la app pone un aviso rojo arriba: ese resultado no se copia. (Pasó en el iPhone con la binomial cuando la app usaba el scipy del celular; por eso ahora los cálculos son JavaScript.)
- **Actualizaciones:** con conexión, la app baja la versión nueva al abrirse. Si recién se corrigió algo, abrila con conexión, cerrala del todo y volvé a abrirla.

### Cómo se cargan los datos (en la interfaz, el menú y el YAML)

- **Decimales:** con coma o con punto (`0,05` o `0.05`).
- **Listas:** separadas por espacios, por ejemplo `7 41 55 16 9`.
- **Tablas:** filas separadas por `;`, por ejemplo `450 680 320; 45 80 40; 5 40 40`.
- **Enter vacío:** usa el valor por defecto o saltea el dato. Por ejemplo, `sigma` vacío significa σ desconocido.
- **`conf`:** acepta `0.90` o `90`.
- **`caso`:**
  - `I`: H0 con ≤, se rechaza por la derecha.
  - `II`: H0 con ≥, se rechaza por la izquierda.
  - `III`: bilateral (α/2 por cola). Sirve en todos los ensayos.

### Cómo se lee la salida

```
== Título del cálculo ==
1. … pasos numerados, redactados como en la guía (H0, valor crítico, CR, decisión) …
Resultados: nombre = valor · nombre = valor · …
Decisión: Se rechaza H0   /   No se rechaza H0 (no hay pruebas suficientes)
```

- **Los pasos** son lo que copiás en la hoja, con tu estructura: datos → criterio → H0/H1 → α y n → valor crítico → CR → RD → muestra → conclusión.
- **`Resultados`** tiene los números finales: `A`, `B`, `dc`, `rc`, `beta`, `n`, `chi2`, etc.
- **`Decisión`** te dice si se rechaza. **La conclusión en palabras del problema la escribís vos** ("Puedo asegurar que…" / "No puedo asegurar que…").

---

## 2. Paso 0: ¿qué tema es? (mirá el enunciado, no la pregunta)

| Si los datos son… | y la pregunta es sobre… | Tema | Menú |
|---|---|---|---|
| Una sola muestra de valores medidos (kg, lts, ppm, horas) | el promedio | I – Media | `1` |
| Una sola muestra de valores medidos | la variabilidad o el desvío | II – Varianza | `2` |
| "r de n" (defectuosos, interesados, fallados) | un porcentaje o proporción | III – Bernoulli | `3` |
| Dos muestras de valores medidos | cuál es más pareja | IV – Comparación de varianzas | `4` |
| Dos muestras de valores medidos | cuál tiene mayor promedio, o cuánto más | V – Comparación de medias | `5` |
| Conteos en una tabla de dos entradas | si hay relación, o si las proporciones son iguales | VI – Contingencia | `6` |
| Una tabla de frecuencias, o conteos por categoría | si siguen un modelo (Poisson, Normal, Gamma, histórico…) | VI – Bondad de ajuste | `6` |
| Pares (x, y) | relación, pendiente o pronóstico | VII – Regresión simple | `7` |
| Varias x y una y | qué variables explican y | VIII – Regresión múltiple | `7` |

**Ojo con "porcentaje":**

- Si la variable **se mide** (ppm, kg) y preguntan "un 10 % más", es un **promedio** (Tema I o V, con `h` o `mu0 = 1,10·…`).
- Si **se cuenta** cuántos cumplen algo ("el 7 % de fallas"), es una **proporción** (Tema III o VI).

---

## 3. Antes de cargar: las cuatro decisiones que el programa NO toma por vos

1. **¿Cuál es la población 1?** En comparaciones (Temas IV y V), poné como población 1 **la que sospechás que es mayor**, o la que el enunciado nombra primero en "de B respecto de A" (→ población 1 = B). Así casi siempre trabajás con el caso I.
2. **¿Qué caso?**
   - **Optimista** (control, recepción): H0 = "todo bien".
   - **Pesimista** (inversión, lanzar algo): H0 = "no sirve".
   - **"¿Existen diferencias?", "¿difieren?" o "¿se puede afirmar…?" después de ver los datos** → **"a la luz de los datos":** unilateral en la dirección que muestran los datos. Si x̄B > x̄A, entonces H0: μB ≤ μA, con población 1 = B y `caso: I`.
3. **¿Ensayo o estimación?**
   - "¿Se puede afirmar / asegurar…?", "¿existen diferencias?" → **ensayo**. Cargás `caso` y `alpha`.
   - "Estimar", "entre qué valores", "mínimo", "máximo" → **estimación**. Cargás `conf` y dejás **`caso` y `alpha` vacíos**, así el programa solo estima.
4. **¿Uno o dos límites?**
   - "Estimar" o "entre qué valores" → bilateral (sin `unilateral`).
   - "Mínimo" o "como mínimo" → `unilateral: inferior`.
   - "Máximo" o "como mucho" → `unilateral: superior`.

---

## 4. Tema por tema

En cada fila: **te preguntan → usás (menú tema / cálculo) → cargás → mirás**.

### Tema I – Media (menú `1`)

| Te preguntan | Usás | Cargás | Mirás |
|---|---|---|---|
| "Estimar la media", "entre qué valores", "límites de confianza" | `intervalo` | `xbar, n, conf` y `sigma` (si es conocido) **o** `S`. Lote chico: `N` | `A`, `B`, `e` |
| "Valor mínimo que se puede garantizar" o "máximo" | `intervalo` | lo mismo + `unilateral: inferior` o `superior` | el límite |
| "¿Cuántos datos para un error de ±e?" o "¿cuántos más?" | `n_para_error` | `e, conf, sigma` o `S`, `N` si hay; `n_actual` para "cuántos más" | `n`, `adicionales` |
| "¿Se puede asegurar que…?", "¿se aconseja…?" | `ensayo` | `mu0, caso, alpha, n, sigma` o `S`, `xbar`; `criterio` (optimista/pesimista) | `xc`, Decisión |
| "Probabilidad de detectar / de no detectar si μ = μ1" | `beta` (o `ensayo` con `mu1`) | `mu0, caso, alpha, n, sigma, mu1` | `beta`, `potencia` |
| "¿Qué n para que la probabilidad anterior sea 0,90?" | `n_alfa_beta` | `mu0, mu1, sigma, alpha, beta_` | `n`, `xc` (con el n nuevo) |
| "¿Con qué riesgo daría que sí?" | `alfa_posteriori` | `mu0, xbar, n, sigma` o `S` | α* |
| "Aumenta un 10 % como mínimo" (una sola media) | `ensayo` | `mu0 = 1,10 × valor actual` | Decisión |
| Datos sueltos o tabla de frecuencias | primero calculá x̄ y S | Python: `media.describir(datos)` o `chi2.media_desvio_agrupados(marcas, frec)` | x̄, S |
| Curva OC o de potencia | `beta` varias veces | un `mu1` por punto (incluí μ0, x̄c y uno con β ≈ 0,05) | `beta` |

- **Si te dan σ** ("registros históricos", "puede considerarse poblacional") → cargás `sigma` y se usa Z.
- **Si solo tenés S** → cargás `S` y se usa t.
- El apunte **no** desarrolla β ni n por α y β con σ desconocido.

### Tema II – Varianza y desvío (menú `2`)

| Te preguntan | Usás | Cargás | Mirás |
|---|---|---|---|
| "Estimar la varianza o el desvío" | `intervalo` | `n, S, conf`; `sobre: varianza` o `desvio` | `A`, `B` |
| "Desvío máximo con riesgo del 5 %" | `intervalo` | lo mismo + `unilateral: superior` | el máximo |
| "¿Cuántos datos si el límite superior del desvío debe ser el doble del inferior?" | `n_relacion` | `R` (2 si es sobre el desvío; el programa lo eleva), `conf`, `sobre` | `n` |
| "¿La variabilidad supera lo permitido?" (control) | `ensayo` | `sigma0, caso: I, alpha, n, S`; `criterio: optimista` | `Sc`, Decisión |
| "¿La máquina nueva es más pareja?" (inversión) | `ensayo` | `caso: II`, `criterio: pesimista` | `Sc`, Decisión |
| "Probabilidad de detectar si σ = σ1" | `ensayo` con `sigma1` | + `sigma1` | `beta`, `potencia` |
| "¿Cuántas más para que esa probabilidad sea 0,95?" | `n_alfa_beta` (García) | `sigma0, sigma1, alpha, beta, n_actual` | `n`, `adicionales` |

### Tema III – Proporciones (menú `3`)

| Te preguntan | Usás | Cargás | Mirás |
|---|---|---|---|
| "Estimar el porcentaje de defectuosos" | `intervalo` (exacto) | `r, n, conf` | `A`, `B` |
| "Porcentaje de NO defectuosos / no fallados" | `intervalo` | `r = n − defectuosos` | `A`, `B` |
| "Fracción defectuosa máxima" | `intervalo` | + `unilateral: superior` | el máximo |
| "¿Cuántas unidades para un error de ±e?" | `n_estimar` (Normal) | `e, conf, p_hat` (0,5 si no hay dato), `n_actual` | `n` |
| "¿Qué aproximación corresponde?" | `elegir_aproximacion` | `n, p` | Normal / Poisson (Mermoz) |
| "¿El proceso cumple el X %?", "¿la campaña fue efectiva?" | `ensayo` (exacto) | `p0, caso, alpha, n, r, criterio`; `p1` si piden β | `rc`, `alfa_real`, Decisión |
| "¿Con qué riesgo daría que sí?" | `alfa_posteriori` | `p0, n, r, caso` | α* |
| "Plan de muestreo: ¿cuántos revisar y cuándo rechazar?" | `plan_exacto` | `p0, p1, alpha, beta` | `n`, `rc` |
| Lo mismo "por aproximación" | `n_normal` o `n_poisson` | `p0, p1, alpha, beta` | `n`, `rc` |
| "Dado el plan (n, c), ¿qué AQL y LTPD tiene?" | `aql_ltpd` | `n, rc` (= c + 1), `alpha, beta` | AQL, LTPD |

- **"Aumento de 3 puntos"** → p1 = p0 + 0,03 (no p0 × 1,03).
- **"Se acepta si r ≤ c"** → rc = c + 1.

### Tema IV – Comparación de varianzas (menú `4`)

| Te preguntan | Usás | Cargás | Mirás |
|---|---|---|---|
| "Estimar la relación entre los desvíos" | `intervalo` | `S1, n1, S2, n2, conf, sobre` | `A`, `B` |
| "¿La nueva es más pareja?" | `ensayo` | `S1, n1, S2, n2, caso, alpha`; `phi0 = 1` | `jc`, Decisión |
| "¿El desvío propuesto es menor en más de un 20 %?" | `ensayo` | población 1 = propuesta, `phi0: 0.8`, `caso: II` | `jc`, Decisión |
| "Probabilidad de detectar si la relación es φ1" | `ensayo` con `phi1` | + `phi1` | `beta`, `potencia` |
| "¿Qué n (igual en ambas) para α y β?" | `n_alfa_beta` | `phi0, phi1, alpha, beta` | `n` |
| "¿Se pueden suponer varianzas iguales?" (antes del Tema V) | `prueba_F_previa` | `S1, n1, S2, n2` (α = 0,10 fijo) | método |

### Tema V – Comparación de medias (menú `5`)

**Elegí la función por cómo vienen los datos:**

- **x̄, S y n de cada grupo** → `comparar`.
- **Una tabla de frecuencias con las mismas marcas para los dos grupos** → `comparar_agrupados`.
- **Medidas sobre la misma unidad** (misma persona, finca o máquina) → `apareadas`.

La prueba F previa se hace **sola**: el programa elige entre amalgamado y Welch. Si te dan σ1 y σ2, cargalos y usa Z.

| Te preguntan | Cargás (además de los datos) | Mirás |
|---|---|---|
| "¿Existen diferencias?", "¿A produce más que B?" (después de ver los datos) | población 1 = la mayor en los datos; `caso: I`, `alpha` | `dc`, Decisión |
| "¿Son iguales?" planteado **a priori** (antes de ver los datos) | `caso: III` | `dc1`, `dc2`, Decisión |
| "¿A supera a B en 2 unidades al menos?" | `delta0: 2`, `caso: I`, `alpha` | `dc`, Decisión |
| "¿A supera a B en más de un 1 %?" | `h: 1.01`, `caso: I`, `alpha` | `dc`, Decisión |
| "¿Disminuyó más de un 30 %?" | `h: 0.70` | `dc`, Decisión |
| "Estimar la diferencia" (intervalo) | `conf` (sin `caso` ni `alpha`) | `A`, `B` |
| "Diferencia **mínima** esperada / garantizada" | `conf`, `unilateral: inferior` | `minimo` |
| "Diferencia **máxima** esperada" | `conf`, `unilateral: superior` | `maximo` |
| "Porcentaje mínimo que se puede garantizar" | `h_minimo` con `x1, S1, n1, x2, S2, n2, alpha` | `h`, `porcentaje` |
| "¿Cuántos datos (iguales en ambas) para un error e?" | `n_para_error` con `e, conf, S1, S2` (o `Sd`), `metodo` | `n` |

- Si un mínimo da **negativo**, se lee al revés. Por ejemplo, −0,73 → "A podría estar por debajo de B en 0,73".
- Si te dan **la media poblacional de un grupo**, ya no es una comparación: es un ensayo del Tema I con `mu0` = ese valor.

### Tema VI – Chi-Cuadrado (menú `6`)

| Te preguntan | Usás | Cargás | Mirás |
|---|---|---|---|
| "¿Las fallas dependen del color?", "¿hay relación entre A y B?" | `contingencia` | `tabla` (filas con `;`), `alpha`, `tipo: independencia` | `chi2`, `critico`, Decisión |
| "¿La proporción de defectos es la misma en los tres turnos?" | `contingencia` | `tabla`, `alpha`, `tipo: consistencia` | `chi2`, Decisión |
| "¿Existen diferencias en el **porcentaje** de piezas con X entre los procedimientos?" | `contingencia` | tabla 2 × k: con X / sin X, una columna por procedimiento; `tipo: consistencia` | Decisión |
| "¿Las ventas siguen su patrón histórico?" o "¿el dado está equilibrado?" | `bondad_ajuste` | `observadas`, `probabilidades` (dadas), `p_estimados: 0` | Decisión |
| "¿Los reclamos por día siguen una Poisson?" | `ajuste_poisson` | `valores` (0, 1, 2 … último = "o más"), `frecuencias` | `chi2`, `nu`, Decisión |
| "¿Se ajusta a una Normal / Gamma / Log-normal / Exponencial / Weibull / Gumbel / Pareto?" | `ajuste_continuo` | `limites` (bordes internos), `frecuencias`, `modelo`, `marcas` | `chi2`, `nu`, Decisión |
| Lo mismo, con los parámetros dados ("Normal con μ = 45 y σ = 11,4") | `ajuste_continuo` (desde YAML o Python) | + `params: {mu: 45, sigma: 11.4}` (entonces p = 0) | Decisión |
| "¿Sigue una Binomial?" | Python (ver abajo) | — | Decisión |

- **Nombres de `modelo`:** `normal`, `lognormal`, `exponencial`, `gamma`, `pareto` (con `theta` = mínimo), `gumbel_max`, `gumbel_min`, `weibull`, `uniforme`.
- **Límites:** podés cargar **todos** los límites de la tabla (por ejemplo `150 200 250 300 350 400` para 5 clases) o solo los internos (`200 250 300 350`) junto con las `marcas`. Así el programa agrega, como el apunte (VI-14), las clases de las colas "≤ límite inferior" y "> límite superior" con Fo = 0, y las amalgama si su Fe es chica.
- **Parámetros dados pero calculados con los mismos datos** (por ejemplo μ = x̄ y σ = S): cargá `params` **y** `p_estimados` (Normal 2, Exponencial 1…) para que ν salga bien.
- **Amalgamado:** si alguna Fe < 5, el programa amalgama solo y cuenta ν = k − 1 − p con las clases que quedan. En la salida dice qué clases juntó: copialo.
- **Binomial** (n de cada muestra dado):
  ```python
  from estad import chi2
  p_hat = sum(v*f for v, f in zip(valores, frec)) / (n_cada_muestra * sum(frec))
  print(chi2.bondad_ajuste(frec, chi2.probs_binomial(valores, n_cada_muestra, p_hat), p_estimados=1))
  ```
- **Conclusión de bondad de ajuste:**
  - Se rechaza → el modelo no sirve.
  - No se rechaza → el modelo es un buen candidato. Si además se cumple el proceso físico (Poisson/Bernoulli), se puede asegurar.

### Tema VII – Regresión simple (menú `7` → `simple`)

En el menú cargás `x`, `y` y la transformación. Después elegís consultas sobre esa misma recta, una tras otra.

| Te preguntan | Consulta | Cargás | Mirás |
|---|---|---|---|
| "Recta de regresión", "¿existe relación?", "¿el modelo es válido?" | (sale sola: `ajuste`) | `campo` (en YAML: `social`, `econometria`, `industrial`, `cualquiera`) | `b0`, `b1`, `r`, `r2`, `tc`, Decisión |
| "¿Cada $1 en publicidad aumenta las ventas en más de 2,5?" | `ensayo_b1` | `beta10: 2.5, caso: I, alpha` | `b1c`, Decisión |
| "Estimar cuánto aumenta y por unidad de x" | `ic_b1` | `conf` | `A`, `B` |
| "Influencia **mínima** (o máxima) de x sobre y" | `ic_b1` | `conf`, `unilateral: inferior` o `superior` | el límite |
| "Estimar la correlación poblacional" | `ic_rho` | `conf` | `A`, `B` |
| "Ventas **medias** esperadas si x = 6" | `intervalo_y` | `x0: 6, conf` | `y0`, `A`, `B` |
| "Ventas de **un** mes / **una** pieza si x = 6" | `intervalo_y` | `x0: 6, conf, prediccion: si` | `A`, `B` |
| "Venta **mínima**" o "demanda **máxima**" con 90 % | `intervalo_y` | + `unilateral: inferior` o `superior` | el límite |
| "Si no se gasta nada en publicidad" | `intervalo_y` | `x0: 0` | `A`, `B` |
| "¿Qué modelo ajusta mejor?" (lineal, doble log, …) | `comparar_modelos` | `x, y` | el de mayor \|r\| |
| "Recta por el origen" | `por_origen` | `x, y` | `b1` |
| Te dan solo las sumas (Σx, Σy, Σx², Σy², Σxy) | YAML o Python: `Simple(n=…, sx=…, sy=…, sxx=…, syy=…, sxy=…)` | — | igual que arriba |

- **Doble log:** b1 es la **elasticidad** (cambio % de y por cada 1 % de x).
- **Log-lineal:** (b1 − 1)·100 es el cambio % de y por unidad de x.

### Tema VIII – Regresión múltiple (menú `7` → `multiple`)

| Te preguntan | Cargás | Mirás |
|---|---|---|
| "¿Qué modelo elegiría?" (exploratorio) | `X` (una fila por variable, filas con `;`), `y`, `nombres` | la tabla con DET, Cp/p, R², R² ajustado, S², PRESS |
| "¿Todas las variables aportan?" (confirmatorio) | lo mismo | `t` de cada variable contra t(1−α; n−p). Si una no rechaza, sacala y corré de nuevo |
| "Coeficientes de determinación parcial" | lo mismo | `parciales` |

---

## 5. Ejemplo completo: "incrustaciones en dos procedimientos"

> a) ¿Existen diferencias en la presencia de incrustaciones en los procedimientos? (α = 5 %)
> b) Estimar la diferencia mínima esperada en p.p.m. del procedimiento B respecto del A, con un nivel de confianza del 90 %.
> c) Con un 5 % de riesgo, ¿se puede afirmar que las incrustaciones del procedimiento A se ajustan a un modelo Gamma?

**Paso 0, qué tema es:**

- Las incrustaciones se **miden** en p.p.m., así que a) y b) son una **comparación de medias** (Tema V).
- c) es una **bondad de ajuste** de una variable continua (Tema VI).
- Si en cambio te dieran **cuántas piezas tienen o no tienen** incrustaciones, a) sería un **Chi-Cuadrado de consistencia** (tabla con / sin × procedimiento).

**Paso 1, decisiones:**

- **a)** "¿Existen diferencias?" se contesta a la luz de los datos. Mirás qué promedio dio más alto y lo ponés como población 1, con `caso: I`. El programa te muestra los dos x̄ en el primer paso. Si te equivocaste de orden, d te va a dar negativo: invertí las poblaciones y corré de nuevo.
- **b)** "De B respecto de A" → población 1 = B, población 2 = A. "Mínima" → `unilateral: inferior`. Sin `caso` ni `alpha`, porque es solo estimación.
- **c)** Usás solo la columna de A. `modelo: gamma` (2 parámetros por momentos → p = 2).

**Plantilla YAML** (copiala como `mi_parcial.yaml`, completá con el enunciado y corré `python -m estad resolver mi_parcial.yaml`):

```yaml
# Si los datos vienen en una tabla de frecuencias con las mismas clases para A y B:
- titulo: "a) ¿Existen diferencias entre procedimientos? (α = 5 %)"
  tema: comp_medias
  funcion: comparar_agrupados
  datos:
    marcas: [COMPLETAR]        # marcas de clase (punto medio de cada intervalo)
    frec1: [COMPLETAR]         # la que dio MAYOR promedio
    frec2: [COMPLETAR]
    caso: I
    alpha: 0.05

- titulo: "b) Diferencia mínima esperada (ppm) de B respecto de A, NC 90 %"
  tema: comp_medias
  funcion: comparar_agrupados
  datos:
    marcas: [COMPLETAR]
    frec1: [COMPLETAR]         # B
    frec2: [COMPLETAR]         # A
    conf: 0.90
    unilateral: inferior       # sin caso ni alpha: solo estima

- titulo: "c) ¿A se ajusta a una Gamma? (α = 5 %)"
  tema: chi2
  funcion: ajuste_continuo
  datos:
    limites: [COMPLETAR]       # TODOS los límites de la tabla (k + 1 valores), o solo los internos + marcas
    frecuencias: [COMPLETAR]   # las de A
    modelo: gamma
    alpha: 0.05
```

Si en vez de una tabla te dan **x̄, S y n** de cada procedimiento, usá `funcion: comparar` con `x1, S1, n1, x2, S2, n2` en lugar de `marcas` y `frec`. Si te dan **los datos sueltos**, calculá antes x̄ y S con `media.describir(datos)`.

**Qué mirar y qué escribir:**

- **a)** Los pasos muestran la prueba F previa (amalgamado o Welch), H0: δ ≤ 0, dc y la decisión.
  - Si se rechaza: "Puedo asegurar que el procedimiento [1] presenta más incrustaciones que el [2]".
  - Si no: "No hay pruebas suficientes para afirmar que existan diferencias".
- **b)** Mirás `minimo`. Escribís: "Con 90 % de confianza, el procedimiento B tiene como mínimo [minimo] p.p.m. más que el A". Si da negativo: "B podría tener hasta [|minimo|] p.p.m. menos que A".
- **c)** Mirás λ̂ y r̂ (por momentos), las clases amalgamadas, χ²c, ν y χ²(0,95; ν).
  - Si no se rechaza: "No se puede rechazar que las incrustaciones de A sigan una Gamma; el modelo es un buen candidato".

**Un ejemplo real, ya cargado:** `ejemplos/parcial_alternativo.yaml` es un parcial con la misma estructura (dos máquinas con tabla de frecuencias, diferencia máxima, ajuste a Gamma y un ensayo de proporciones). Corrélo con `python -m estad resolver ejemplos/parcial_alternativo.yaml` y compará con tu resolución.

---

## 6. Qué no hace el programa (y qué hacer)

| Situación | Qué hacer |
|---|---|
| Dibujar curvas OC o de potencia | Corré `beta` (o `ensayo` con `mu1`/`sigma1`/`p1`/`phi1`) para varios valores y graficá a mano. |
| `params` (diccionario) desde el menú de consola | Usá la interfaz gráfica, un YAML o Python. |
| Ejercicios donde la guía y el apunte no coinciden (III-3 b, III-11 c, III-18, III-22, IV-5 b, VII-13 e) | Mirá la tabla del `README.md` y tus apuntes de clase. |

## 7. Checklist antes de entregar

- [ ] ¿Escribiste el criterio (optimista o pesimista) y por qué?
- [ ] ¿H0 y H1 tienen su significado en palabras?
- [ ] ¿Copiaste el valor crítico con el número de tabla?
- [ ] ¿Escribiste la CR **y** la RD en palabras del problema?
- [ ] ¿La conclusión dice "puedo asegurar" o "no puedo asegurar" (nunca "acepto H0")?
- [ ] ¿Los n están redondeados hacia arriba, y dijiste "cuántos más" si lo preguntaban?
- [ ] ¿Pusiste unidades en todos los resultados?
