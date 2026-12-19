# Guía de uso: cómo resolver cada ejercicio con el programa

Esta guía te acompaña desde que leés el enunciado hasta que escribís la conclusión en la hoja. Para cada tipo de pregunta te dice:

- **qué tema es** y **qué cálculo** elegir (con el nombre que ves en la app);
- **qué datos cargar** y qué decisiones tomás vos;
- **qué mirar** en la resolución y **qué escribir** en el examen;
- **qué fórmula** controlar a mano y los **errores típicos**.

Todo sigue el apunte del Ing. Dopazo y sus convenciones (ver `docs/convenciones.md`).

> Se abre con el botón **?** de la app, con **Shift+M** en la interfaz de la compu o con `python -m estad ayuda`. Tiene buscador e índice (☰). En cada cálculo, **«Ver en la guía»** te trae acá, a la fila de esa función.

---

## 1. Cómo resolver un ejercicio en seis pasos

1. **Leé el enunciado y subrayá los datos:** n, x̄, S o σ, r, N (si el lote es finito), α o el nivel de confianza, y los valores de referencia (μ0, σ0, p0, φ0…).
2. **Decidí el tema** mirando cómo son los datos, no la pregunta (sección 2).
3. **Decidí qué se pide:** estimar, ensayar, un tamaño de muestra, β o un plan (sección 3). Si es un ensayo, elegí el caso con el criterio.
4. **Elegí el cálculo y cargá los datos.** Si dudás qué significa un campo, cada uno tiene una ayuda debajo. En la app, abrí **«Qué hace este cálculo»** para ver para qué sirve, qué necesita y qué devuelve.
5. **Leé la resolución de arriba hacia abajo** (sección 4): explica qué distribución se usa y por qué, qué cola, cada fórmula con los números y la comparación final.
6. **Escribí en la hoja** con las frases de la sección 6 y repasá la checklist del final.

**¿No sabés qué tema o qué caso es?** Usá el **asistente de planteo** (sección 1.1): hace los pasos 2 y 3 con vos.

Si algo da raro (un d negativo, un n enorme, Fe chicas), no lo copies: casi siempre es una población invertida, un caso mal elegido o un dato en otra unidad. Mirá «Errores típicos» del tema.

### 1.1 El asistente de planteo

Te hace preguntas cortas sobre el enunciado y al final te dice **qué tema y qué cálculo usar, cómo queda H0, qué caso cargar y por qué**. Sirve justo para lo que el programa no puede adivinar: el tema, el criterio y la dirección del ensayo.

- **Dónde está:** en la app, arriba de todo en el inicio (🧭 «Asistente de planteo»). En la interfaz de la compu, el botón «🧭 Asistente de planteo». En la terminal, `python -m estad planteo` (o la opción `a` del menú).
- **Qué pregunta:** arranca por **lo que te piden**, con las palabras del enunciado: «estimar», «como mínimo / a lo sumo», «¿se puede asegurar…?», «¿cuántos datos…?», «probabilidad de detectar», «plan de muestreo», «¿se ajusta a…?», «la recta». Después pregunta **sobre qué** (un promedio, un porcentaje, la variabilidad, dos grupos, una recta). Si es un ensayo, pregunta desde qué punto de vista (control o recepción, inversión, «a la luz de los datos») y en qué dirección.
- **Hay varios caminos al mismo cálculo**, a propósito: elegí el que te resulte más claro. Si nada encaja, la última opción, «No sé: guiame por cómo son los datos», arranca por el tipo de datos (medidos o contados, una o dos muestras, tabla, pares x-y). Si no sabés si es control o inversión, elegí «No me doy cuenta»: te pregunta qué pasa si la respuesta es «sí» (¿hay que gastar plata o cambiar algo?, ¿se revisa algo que ya existe?).
- **Qué te devuelve:**
  - el tema y el cálculo;
  - el planteo (H0 y H1 con el criterio y la cola);
  - **«Por qué»**: la razón de cada respuesta, para que aprendas a decidirlo solo;
  - **«Se carga solo»**: los campos que completa (caso, criterio, unilateral, tipo…);
  - **«Ojo»**: los errores típicos de ese planteo (σ o S, población 1, rc = c + 1…).
- **«Abrir el cálculo con esto cargado»** te lleva al formulario con esos campos completos. Los datos numéricos los cargás vos.
- Tocá cualquier respuesta anterior (o «‹ Cambiar la última respuesta») para cambiarla.

**Para practicar:** antes de mirar la resolución de un ejercicio de la guía, pasalo por el asistente y fijate si llegás al mismo planteo. Si no, leé el «Por qué» del paso donde te separaste.

---

## 2. Paso 0: ¿qué tema es? (mirá los datos, no la pregunta)

| Si los datos son… | y la pregunta es sobre… | Tema |
|---|---|---|
| Una muestra de valores **medidos** (kg, lts, ppm, horas) | el promedio | I – Media |
| Una muestra de valores medidos | la variabilidad, el desvío, la "uniformidad" | II – Varianza |
| "r de n" (defectuosos, interesados, fallados) | un porcentaje o proporción | III – Bernoulli |
| Dos muestras de valores medidos | cuál es más pareja | IV – Comparación de varianzas |
| Dos muestras de valores medidos | cuál tiene mayor promedio, o cuánto más | V – Comparación de medias |
| Conteos en una tabla de doble entrada | si hay relación, o si las proporciones son iguales | VI – Contingencia |
| Una tabla de frecuencias o conteos por categoría | si siguen un modelo (Poisson, Normal, Gamma, histórico…) | VI – Bondad de ajuste |
| Pares (x, y) | relación, pendiente o pronóstico | VII – Regresión simple |
| Varias x y una y | qué variables explican y | VIII – Regresión múltiple |

**Ojo con "porcentaje":**

- Si la variable **se mide** (ppm, kg) y preguntan "un 10 % más", es un **promedio**: Tema I con `mu0` = 1,10 × valor, o Tema V con `h`.
- Si **se cuenta** cuántos cumplen algo ("el 7 % de fallas"), es una **proporción**: Tema III o VI.

**Ojo con "dos grupos":** si te dan la media **poblacional** de uno de ellos, no es una comparación: es un ensayo del Tema I con `mu0` = ese valor.

---

## 3. Las decisiones que tomás vos (el programa no las adivina)

### 3.1 ¿Estimación, ensayo, tamaño de muestra o β?

| Palabras del enunciado | Qué es | Qué cargás |
|---|---|---|
| "Estimar", "entre qué valores", "límites de confianza" | Intervalo bilateral | `conf`, sin `unilateral` |
| "Como mínimo", "valor mínimo garantizado" | Intervalo de un solo límite | `conf` y `unilateral: inferior` |
| "Como máximo", "a lo sumo", "máximo con riesgo del 5 %" | Intervalo de un solo límite | `conf` y `unilateral: superior` |
| "¿Se puede afirmar / asegurar?", "¿se aconseja?", "¿existen diferencias?" | Ensayo de hipótesis | `caso`, `alpha` (y `criterio` en Temas I–III) |
| "¿Cuántos datos para un error de ±e?" | n para un error | `e`, `conf` |
| "Límite superior el doble del inferior", "relación entre límites" | n por relación R | `R`, `conf` |
| "Probabilidad de detectar / de no darse cuenta si el valor real fuera…" | β y potencia | el ensayo con `mu1`, `sigma1`, `p1` o `phi1` |
| "¿Qué n para detectarlo con probabilidad 0,90?" | n para α y β | `alpha` y `beta` (β = 1 − 0,90) |
| "¿Con qué riesgo podría afirmarlo?" | α* a posteriori | la muestra obtenida |

- **Un solo límite:** todo α en una cola, cuantil (1 − α). **Intervalo:** α/2 por cola, cuantil (1 − α/2).
- En comparación de medias, con `conf` y **sin** `caso` ni `alpha`, el programa solo estima.

### 3.2 ¿Qué caso? (H0 y la cola)

| Caso | H0 | Se rechaza si el estimador sale… | Cola |
|---|---|---|---|
| I | con ≤ | muy grande | derecha, todo α |
| II | con ≥ | muy chico | izquierda, todo α |
| III | con = | muy lejos para cualquier lado | las dos, α/2 en cada una |

**Cómo elegirlo:**

- **Criterio optimista** (control, recepción de lotes): H0 es "todo está bien". Ejemplo: "¿el contenido medio es menor a lo declarado?" → H0: μ ≥ μ0, caso II.
- **Criterio pesimista** (inversión, cambiar una máquina, lanzar un producto): H0 es "no sirve". Ejemplo: "¿conviene la máquina nueva si produce más de 50?" → H0: μ ≤ 50, caso I.
- **"A la luz de los datos"** ("¿existen diferencias?" después de ver la muestra): unilateral en la dirección que muestran los datos.
- **Comparaciones (Temas IV y V):** lo que querés probar va en H1.
- **Caso III** solo si el enunciado pide igualdad **a priori** (control de una medida que debe ser exacta). El apunte dice que en varianzas y proporciones casi nunca tiene sentido.

### 3.3 ¿σ o S? ¿Población finita?

- **σ conocido** ("registros históricos", "desvío poblacional", "puede considerarse poblacional") → cargás `sigma` y se usa la **Normal (Z)**.
- **Solo S de la muestra** → cargás `S` y se usa la **t de Student** con ν = n − 1.
- **Lote o población chica** ("un lote de 500 piezas") → cargás `N`: el desvío se multiplica por √((N − n)/N) y el n se corrige con n = N·n∞/(N + n∞).

### 3.4 ¿Cuál es la población 1? (Temas IV y V)

- Poné como población 1 **la que sospechás mayor**, o la que el enunciado nombra primero en "de B respecto de A" (población 1 = B). Así casi siempre trabajás con el caso I.
- Si te equivocaste, d (o j) te da del lado contrario: invertí las poblaciones y corré de nuevo.

---

## 4. Cómo leer la resolución

Cada resolución está escrita para copiarla en el examen. En los Temas I–III viene explicada paso a paso, en este orden (en los demás temas, los mismos bloques más resumidos):

1. **Título y H0/H1** con α, n y ν.
2. **Datos:** lo que cargaste, con las cuentas previas (por ejemplo, σ0² o p̂ = r/n).
3. **Por qué esa distribución y esa cola:** "Caso I (H0 con ≤): se rechaza si x̄ sale bastante mayor que μ0 → zona de rechazo en la cola derecha".
4. **Cada fórmula con los números:** el desvío del estimador (σx̄ = σ/√n), el cuantil de tabla, el valor crítico.
5. **La comparación con la muestra:** "x̄ = 512 > x̄c = 508,2 → cae en la zona de rechazo".
6. **Valor crítico, CR y RD:** el valor crítico, la condición de rechazo y la regla de decisión en palabras del problema.
7. **Conclusión** y, en las estimaciones, **"Se interpreta:"** con el significado en palabras.
   En los **tamaños de muestra** la conclusión es la **comprobación de n**: con el n redondeado se recalcula lo que n tenía que garantizar (el error e, β o la relación B/A) y se muestra que cumple (✓); después, que con n − 1 no alcanzaba. Si n − 1 también cumple, se aclara que la fórmula es aproximada. En los planes de Bernoulli por aproximación se comprueban α real y β real con la binomial exacta.
8. **Resultados:** los números finales (`A`, `B`, `xc`, `rc`, `beta`, `n`, `chi2`…), para buscarlos rápido.
9. **Decisión:** "Se rechaza H0" o "No se rechaza H0 (no hay pruebas suficientes)".

- **«Qué hace este cálculo»** (desplegable arriba del formulario): para qué sirve, cuándo usarlo, qué necesita, cómo se resuelve y qué da.
- **«Copiar todo»** copia la resolución como texto.
- Los números se muestran con **coma decimal** y hasta 4 decimales.
- Si una línea dice **"Atención:"** (Fe < 5, n < 60, r = 0), leela: es una condición del apunte que no se cumple o un caso especial.
- **χ² con ν > 150:** el apunte usa la aproximación ½(Z + √(2ν − 1))². El programa calcula con el valor exacto y agrega una línea con el valor de la aproximación, para que puedas escribir el que use la cátedra.

---

## 5. Tema por tema

En cada tabla: **te preguntan → cálculo (nombre en la app) → cargás → mirás.** Debajo, las fórmulas para controlar a mano y los errores típicos.

### Tema I – Media

| Te preguntan | Cálculo | Cargás | Mirás |
|---|---|---|---|
| "Estimar la media", "entre qué valores" | `intervalo` (Intervalo de confianza) | `xbar, n, conf` y `sigma` **o** `S`; `N` si es un lote | `A`, `B`, `e` |
| "Valor mínimo que se puede garantizar" / "máximo" | `intervalo` | lo mismo + `unilateral: inferior` o `superior` | el límite |
| "Estimar el total del lote" | `intervalo` con `N` | lo mismo | `A_total`, `B_total` (límites × N) |
| "¿Cuántos datos para un error de ±e?" / "¿cuántos más?" | `n_para_error` (Tamaño de muestra n para un error e) | `e, conf, sigma` o `S`; `N`; `n_actual` | `n`, `adicionales` |
| "¿Se puede asegurar que…?", "¿se aconseja…?" | `ensayo` (Ensayo de hipótesis) | `mu0, caso, alpha, n, sigma` o `S, xbar`; `criterio` | `xc`, Decisión |
| "Probabilidad de detectar / de no detectar si μ = μ1" | `beta` (Error de tipo II) o `ensayo` con `mu1` | `mu0, caso, alpha, n, sigma, mu1` | `beta`, `potencia` |
| "¿Qué n para detectar μ1 con probabilidad 1 − β?" | `n_alfa_beta` (Tamaño de muestra n para α y β) | `mu0, mu1, sigma, alpha, beta_` | `n`, `xc` con el n nuevo |
| "¿Con qué riesgo daría que sí?" | `alfa_posteriori` (Riesgo a posteriori α*) | `mu0, xbar, n, sigma` o `S` | α* |
| "Aumenta un 10 % como mínimo" (una sola media) | `ensayo` | `mu0 = 1,10 × valor actual` | Decisión |
| Datos sueltos | el mismo cálculo, con el campo `datos` | los datos; x̄, n y S vacíos | x̄ y S en el primer paso |
| Tabla de frecuencias | primero x̄ y S | Python: `chi2.media_desvio_agrupados(marcas, frec)` | x̄, S |
| Curva OC o de potencia | `beta` varias veces | un `mu1` por punto (μ0, x̄c y uno lejano) | `beta` |

**Si el enunciado da los datos sueltos** (ej. "607; 725; 784; 790; 810"): cargalos en el campo `datos` (separados por espacio, `;` o guiones como en la guía) y dejá vacíos x̄, n y S. El programa los calcula y los muestra con la fórmula: x̄ = Σx/n y S = √(Σ(x − x̄)²/(n − 1)). Sirve en `intervalo`, `ensayo`, `alfa_posteriori` y `n_para_error`, donde los datos cuentan también como las unidades que ya se tienen. Lo mismo vale en el Tema II (`intervalo` y `ensayo` de σ). Si cargás algún valor a mano, se usa ese.

**Fórmulas para controlar:**

- Desvío del estimador: σx̄ = σ/√n (con S: Sx̄ = S/√n). Lote finito: × √((N − n)/N).
- Intervalo: x̄ ∓ Z(1−α/2)·σx̄, o x̄ ∓ t(1−α/2; n−1)·S/√n. Un solo límite: Z(1−α) o t(1−α; n−1).
- n para un error: n∞ = (Z(1−α/2)·σ/e)², hacia arriba. Con S se itera t(1−α/2; n−1) desde n = 100 hasta que n se repite. Lote finito: n = N·n∞/(N + n∞), otra vez hacia arriba.
- Valor crítico: caso I x̄c = μ0 + Z(1−α)·σx̄; caso II x̄c = μ0 − Z(1−α)·σx̄; caso III μ0 ∓ Z(1−α/2)·σx̄ (con S, t(…; n−1) y S/√n).
- β: caso I β = Φ((x̄c − μ1)/σx̄); caso II β = 1 − Φ((x̄c − μ1)/σx̄).
- n para α y β: n = [(Z(1−α) + Z(1−β))·σ/(μ1 − μ0)]², hacia arriba (bilateral: Z(1−α/2)).
- α*: caso I α* = 1 − Φ((x̄ − μ0)/σx̄); caso II α* = Φ((x̄ − μ0)/σx̄).

**Errores típicos:**

- Usar Z cuando solo tenés S (va t con ν = n − 1).
- Olvidar √((N − n)/N) cuando el enunciado da el tamaño del lote.
- Redondear n para abajo: **siempre hacia arriba**.
- Pedir β con σ desconocido: el apunte no lo desarrolla (haría falta la t no central). El programa lo avisa.
- Cargar la potencia como β. "Se quiere detectarlo con probabilidad 0,9" es 1 − β = 0,9, o sea **β = 0,10**. Si α + β da 1 o más, el programa da error; si β da más de 0,5, muestra un aviso (en n para α y β de todos los temas).

### Tema II – Varianza y desvío

| Te preguntan | Cálculo | Cargás | Mirás |
|---|---|---|---|
| "Estimar la varianza o el desvío" | `intervalo` | `n, S, conf`; `sobre: varianza` o `desvio` | `A`, `B` (o `A'`, `B'`) |
| "Desvío máximo con riesgo del 5 %" | `intervalo` | lo mismo + `unilateral: superior` | el máximo |
| "¿Cuántos datos si el límite superior del desvío debe ser el doble del inferior?" | `n_relacion` (n por relación entre límites R) | `R` (sobre el desvío: 2; el programa lo eleva al cuadrado), `conf`, `sobre` | `n` |
| "¿Cuántos más para disminuir un 30 % la relación del intervalo del desvío anterior?" | `n_relacion` | `R` vacío, `A` y `B` (los límites A' y B' del intervalo), `reduccion: 0,30`, `conf`, `n_actual` | `n`, `adicionales` |
| "¿La variabilidad supera lo permitido?" (control) | `ensayo` | `sigma0, caso: I, alpha, n, S`; `criterio: optimista` | `Sc`, Decisión |
| "¿La máquina nueva es más pareja?" (inversión) | `ensayo` | `caso: II`, `criterio: pesimista` | `Sc`, Decisión |
| "Probabilidad de detectar si σ = σ1" | `ensayo` con `sigma1` | + `sigma1` | `beta`, `potencia` |
| "¿Cuántas más para que esa probabilidad sea 0,95?" | `n_alfa_beta` (García) | `sigma0, sigma1, alpha, beta, n_actual` | `n`, `adicionales` |

**Fórmulas para controlar:**

- (n − 1)S²/σ² ~ χ² con ν = n − 1.
- Intervalo para σ²: A = (n−1)S²/χ²(1−α/2; ν), B = (n−1)S²/χ²(α/2; ν). El cuantil **más grande da el límite inferior**. Para σ: la raíz de cada límite.
- Máximo (un solo límite): B = (n−1)S²/χ²(α; ν).
- Valor crítico: caso I Sc² = σ0²·χ²(1−α; ν)/(n−1); caso II Sc² = σ0²·χ²(α; ν)/(n−1).
- β: caso I β = Fχ²((n−1)·Sc²/σ1²; ν); caso II β = 1 − Fχ²((n−1)·Sc²/σ1²; ν).
- García: ν = (2/9)·(a + √(a² + 1))², n = ν + 1 hacia arriba.
  - Estimación: a = Z(1−α/2)·(∛R + 1)/(2(∛R − 1)).
  - Ensayo, caso I (R = σ1²/σ0²): a = (Z(1−α) + Z(1−β)·∛R)/(2(∛R − 1)).
  - Ensayo, caso II (R = σ0²/σ1²): **se invierten los Z**: a = (Z(1−β) + Z(1−α)·∛R)/(2(∛R − 1)) (apunte, Ensayos p. 40).
- ν > 150: χ²(p; ν) ≈ ½(Z(p) + √(2ν − 1))².

**Errores típicos:**

- Comparar S con Sc² (o S² con Sc): fijate si el ensayo es sobre σ o σ².
- R sobre el desvío sin elevar al cuadrado (el programa lo hace si ponés `sobre: desvio`).
- Cruzar los cuantiles del intervalo (A va con el χ² grande).

### Tema III – Proporciones (Bernoulli)

| Te preguntan | Cálculo | Cargás | Mirás |
|---|---|---|---|
| "Estimar el porcentaje de defectuosos" | `intervalo` (binomial exacta) | `r, n, conf` | `A`, `B` |
| "Porcentaje de NO defectuosos" | `intervalo` | `r = n − defectuosos` | `A`, `B` |
| "Fracción defectuosa máxima" | `intervalo` | + `unilateral: superior` | el máximo |
| "¿Cuántas unidades para un error de ±e?" | `n_estimar` | `e, conf, p_hat` (0,5 si no hay dato), `n_actual` | `n` |
| "¿Cuántas para que B/A = R?" | `n_relacion` | `R, conf, p_hat`, `metodo: normal` o `poisson` | `n` |
| "¿Qué aproximación corresponde?" | `elegir_aproximacion` | `n, p` | Normal / Poisson (Mermoz) |
| "¿El proceso cumple el X %?", "¿la campaña fue efectiva?" | `ensayo` (exacto) | `p0, caso, alpha, n, r, criterio`; `p1` si piden β | `rc`, `alfa_real`, Decisión |
| "¿Con qué riesgo daría que sí?" | `alfa_posteriori` | `p0, n, r, caso` | α* |
| "Plan de muestreo: ¿cuántos revisar y cuándo rechazar?" | `plan_exacto` | `p0, p1, alpha, beta` | `n`, `rc` |
| Lo mismo "por aproximación" | `n_normal` o `n_poisson` | `p0, p1, alpha, beta` | `n`, `rc` |
| "Dado el plan (n, c), ¿qué AQL y LTPD tiene?" | `aql_ltpd` | `n, rc` (= c + 1), `alpha, beta` | AQL, LTPD |
| "Dado el plan y el AQL (o el LTPD), ¿cuál es el riesgo del proveedor (o del consumidor)?" | `aql_ltpd` | `n, rc`; `p0` = AQL y/o `p1` = LTPD (α y β vacíos) | `alfa`, `beta` |

**Notación:** Fb(r/n; p) = P(r' ≤ r) y Gb(r/n; p) = P(r' ≥ r), con r' binomial (n, p).

**Fórmulas para controlar:**

- Intervalo exacto: Gb(r/n; A) = α/2 y Fb(r/n; B) = α/2. Con r = 0: A = 0 y Fb(0/n; B) = α (apunte).
- rc caso I: el **menor** rc con Gb(rc/n; p0) ≤ α. Caso II: el **mayor** rc con Fb(rc/n; p0) ≤ α. El α real es esa probabilidad.
- β: caso I β = Fb((rc − 1)/n; p1); caso II β = Gb((rc + 1)/n; p1).
- α*: caso I α* = Gb(r/n; p0); caso II α* = Fb(r/n; p0).
- n para un error (Normal): n = (Z(1−α/2)/e)²·p̂(1 − p̂) + 1, hacia arriba.
- Elegir la aproximación: Normal si np > 10 y n(1−p) > 10; Poisson si p ≤ 0,005. Si se cumplen las dos o ninguna, **Mermoz**: n0 = 0,23(1−p)²/p³ (p ≤ 0,5) y Normal si n > n0. En un ensayo, usá el **menor** entre p0 y p1.
- Plan Normal: n = [(Z(1−α)·√(p0q0) + Z(1−β)·√(p1q1))/(p1 − p0)]², y después rc exacto con ese n.
- Plan Poisson: García con R = p1/p0 (caso I) y ν = 2rc; n = máx(χ²(α; ν)/(2p0), χ²(1−β; ν)/(2p1)).

**Errores típicos:**

- "Aumento de 3 puntos" es p1 = p0 + 0,03, no p0 × 1,03.
- "Se acepta si r ≤ c" significa rc = c + 1.
- Usar la Normal para estimar o ensayar: el apunte usa la **binomial exacta**; las aproximaciones son solo para calcular n.

### Tema IV – Comparación de varianzas

Notación: φ = σ1/σ2 (parámetro) y j = S1/S2 (estimador). ν1 = n1 − 1, ν2 = n2 − 1.

| Te preguntan | Cálculo | Cargás | Mirás |
|---|---|---|---|
| "Estimar la relación entre los desvíos (o varianzas)" | `intervalo` | `S1, n1, S2, n2, conf, sobre` | `A`, `B` |
| "¿La nueva es más pareja?" | `ensayo` | `S1, n1, S2, n2, caso, alpha`; `phi0 = 1` | `jc`, Decisión |
| "¿El desvío propuesto es menor en más de un 20 %?" | `ensayo` | población 1 = propuesta, `phi0: 0.8`, `caso: II` | `jc`, Decisión |
| "Probabilidad de detectar si la relación es φ1" | `ensayo` con `phi1` | + `phi1` | `beta`, `potencia` |
| "¿Qué n (igual en ambas) para α y β?" | `n_alfa_beta` | `phi0, phi1, alpha, beta` | `n` |
| "¿Qué n para que B/A = R?" | `n_relacion` | `R, conf, sobre` | `n` |
| "¿Qué n para que la relación del intervalo anterior quede a la mitad?" | `n_relacion` | `R` vacío, `A`, `B` (límites anteriores), `reduccion: 0,5`, `conf`, `sobre` | `n` |
| "¿Se pueden suponer varianzas iguales?" (antes del Tema V) | `prueba_F_previa` | `S1, n1, S2, n2` (α = 0,10) | método |

**Fórmulas para controlar:**

- j²/φ² ~ F(ν1; ν2), con los grados del **numerador primero**.
- Intervalo para φ²: A = j²/F(1−α/2; ν1; ν2), B = j²/F(α/2; ν1; ν2).
- Valor crítico: caso I jc² = φ0²·F(1−α; ν1; ν2); caso II jc² = φ0²·F(α; ν1; ν2).
- F previa: S mayor en el numerador, H0 σmayor ≤ σmenor, se rechaza si j² > F(0,90; νmayor; νmenor) → Welch; si no → amalgamado.

### Tema V – Comparación de medias

**Elegí el cálculo por cómo vienen los datos:**

- **x̄, S y n de cada grupo** → `comparar`.
- **Una tabla de frecuencias con las mismas marcas para los dos grupos** → `comparar_agrupados`.
- **Medidas sobre la misma unidad** (misma persona, finca o máquina, antes y después) → `apareadas`.

La prueba F previa se hace **sola** (`metodo: auto`): el programa elige amalgamado o Welch y lo muestra. Si te dan σ1 y σ2, cargalos y se usa Z.

| Te preguntan | Cargás (además de los datos) | Mirás |
|---|---|---|
| "¿Existen diferencias?", "¿A produce más que B?" (después de ver los datos) | población 1 = la mayor en los datos; `caso: I`, `alpha` | `dc`, Decisión |
| "¿Son iguales?" planteado **a priori** | `caso: III` | `dc1`, `dc2`, Decisión |
| "¿A supera a B en 2 unidades al menos?" | `delta0: 2`, `caso: I`, `alpha` | `dc`, Decisión |
| "¿A supera a B en más de un 1 %?" | `h: 1.01`, `caso: I`, `alpha` | `dc`, Decisión |
| "¿Disminuyó más de un 30 %?" | `h: 0.70` | `dc`, Decisión |
| "Estimar la diferencia" (intervalo) | `conf` (sin `caso` ni `alpha`) | `A`, `B` |
| "Diferencia **mínima** esperada / garantizada" | `conf`, `unilateral: inferior` | `minimo` |
| "Diferencia **máxima** esperada" | `conf`, `unilateral: superior` | `maximo` |
| "Porcentaje mínimo que se puede garantizar" | `h_minimo` con `x1, S1, n1, x2, S2, n2, alpha` | `h`, `porcentaje` |
| "¿Cuántos datos (iguales en ambas) para un error e?" | `n_para_error` con `e, conf, S1, S2` (o `Sd`), `metodo` | `n` |

**Fórmulas para controlar:**

- Estimador: d = x̄1 − x̄2; en porcentaje d* = x̄1 − h·x̄2 (δ* = μ1 − h·μ2).
- Amalgamado: Sa² = [(n1−1)S1² + (n2−1)S2²]/(n1 + n2 − 2), ν = n1 + n2 − 2, σd = Sa·√(1/n1 + h²/n2).
- Welch: σd = √(S1²/n1 + h²S2²/n2); ν = (S1²/n1 + h²S2²/n2)² / [(S1²/n1)²/(n1−1) + (h²S2²/n2)²/(n2−1)], **hacia abajo**.
- Apareadas: dᵢ = x1ᵢ − h·x2ᵢ, d̄ y Sd de esas diferencias, σd = Sd/√n, ν = n − 1.
- Valor crítico: caso I dc = δ0 + t(1−α; ν)·σd; caso II dc = δ0 − t(1−α; ν)·σd.
- Intervalo: d ∓ t(1−α/2; ν)·σd; mínimo d − t(1−α; ν)·σd.

**Errores típicos:**

- Población 1 al revés: d negativo en un caso I. Invertí y corré de nuevo.
- Un mínimo negativo se lee al revés: −0,73 → "A podría estar por debajo de B en 0,73".
- Tratar como independientes datos que son del mismo individuo (van apareadas).

### Tema VI – Chi-Cuadrado

| Te preguntan | Cálculo | Cargás | Mirás |
|---|---|---|---|
| "¿Las fallas dependen del color?", "¿hay relación entre A y B?" | `contingencia` | `tabla` (una fila por renglón o filas con `;`), `alpha`, `tipo: independencia` | `chi2`, `critico`, Decisión |
| "¿La proporción de defectos es la misma en los tres turnos?" | `contingencia` | `tabla`, `alpha`, `tipo: consistencia` | `chi2`, Decisión |
| "¿Existen diferencias en el **porcentaje** de piezas con X entre procedimientos?" | `contingencia` | tabla 2 × k: con X / sin X, una columna por procedimiento; `tipo: consistencia` | Decisión |
| "¿Las ventas siguen su patrón histórico?", "¿el dado está equilibrado?" | `bondad_ajuste` | `observadas`, `probabilidades` (dadas), `p_estimados: 0` | Decisión |
| "¿Los reclamos por día siguen una Poisson?" | `ajuste_poisson` | `valores` (0, 1, 2 … el último es "o más"), `frecuencias` | `chi2`, `nu`, Decisión |
| "¿Se ajusta a una Normal / Gamma / Log-normal / Exponencial / Weibull / Gumbel / Pareto?" | `ajuste_continuo` | `limites`, `frecuencias`, `modelo`; `marcas` si cargaste solo los límites internos | `chi2`, `nu`, Decisión |
| Lo mismo con los parámetros dados ("Normal con μ = 45 y σ = 11,4") | `ajuste_continuo` | + `params` (entonces p = 0) | Decisión |
| "¿Sigue una Binomial?" | Python (ver abajo) | — | Decisión |

**Fórmulas y condiciones:**

- χ²obs = Σ(Fo − Fe)²/Fe. Se rechaza H0 si χ²obs > χ²(1−α; ν). Siempre cola derecha.
- Contingencia: Fe = (total de la fila × total de la columna)/n; ν = (R − 1)(C − 1).
- Ajuste: Fe = n·P(clase); ν = k − 1 − p, con k las clases que quedan **después de amalgamar** y p los parámetros estimados con los datos (Poisson 1, Normal 2, Gamma 2, Exponencial 1).
- Condiciones: Fe ≥ 5 (si no, se amalgama con la clase vecina) y n ≥ 60. El apunte aconseja también n ≥ 5·k.
- En los ajustes continuos se agregan las clases de las colas ("≤ límite inferior" y "> límite superior") con Fo = 0 (apunte, VI-14).
- Si χ²obs < χ²(α; ν), el ajuste es "demasiado bueno": se duda de los datos.

**Detalles de carga:**

- **Nombres de modelo:** `normal`, `lognormal`, `exponencial`, `gamma`, `pareto` (con `theta` = mínimo), `gumbel_max`, `gumbel_min`, `weibull`, `uniforme`.
- **Límites:** cargá **todos** los de la tabla (por ejemplo `150 200 250 300 350 400` para 5 clases) o solo los internos (`200 250 300 350`) junto con las `marcas`.
- **Parámetros dados pero calculados con los mismos datos** (μ = x̄, σ = S): cargá `params` **y** `p_estimados` para que ν salga bien.
- **Amalgamado:** el programa amalgama solo y dice qué clases juntó: copialo en la hoja.

**Ajuste a una Binomial** (con el n de cada muestra dado), en Python:

```python
from estad import chi2
p_hat = sum(v*f for v, f in zip(valores, frec)) / (n_cada_muestra * sum(frec))
print(chi2.bondad_ajuste(frec, chi2.probs_binomial(valores, n_cada_muestra, p_hat), p_estimados=1))
```

**Conclusión de bondad de ajuste:**

- Se rechaza → el modelo no sirve.
- No se rechaza → el modelo es un buen candidato. Si además se cumple el proceso físico (Poisson, Bernoulli), se puede asegurar.

### Tema VII – Regresión simple

Primero elegís **«Simple: recta ŷ = b0 + b1·x y validación»** y cargás `x`, `y` y la `transformacion`. Las otras consultas «Simple: …» trabajan sobre esa misma recta: los datos pasan solos.

| Te preguntan | Cálculo | Cargás | Mirás |
|---|---|---|---|
| "Recta de regresión", "¿existe relación?", "¿el modelo es válido?" | `ajuste` | `campo` (social, econometria, industrial, cualquiera) | `b0`, `b1`, `r`, `r2`, `tc`, Decisión |
| "¿Cada $1 en publicidad aumenta las ventas en más de 2,5?" | `ensayo_b1` | `beta10: 2.5, caso: I, alpha` | `b1c`, Decisión |
| "Estimar cuánto aumenta y por unidad de x" | `ic_b1` | `conf` | `A`, `B` |
| "Influencia **mínima** (o máxima) de x sobre y" | `ic_b1` | `conf`, `unilateral` | el límite |
| "Estimar la correlación poblacional" | `ic_rho` | `conf` | `A`, `B` |
| "Ventas **medias** esperadas si x = 6" | `intervalo_y` | `x0: 6, conf` | `y0`, `A`, `B` |
| "Ventas de **un** mes / **una** pieza si x = 6" | `intervalo_y` | `x0: 6, conf, prediccion: si` | `A`, `B` |
| "Venta **mínima**" o "demanda **máxima**" | `intervalo_y` | + `unilateral` | el límite |
| "¿Qué modelo ajusta mejor?" (lineal, doble log…) | `comparar_modelos` | `x, y` | el de mayor r en valor absoluto |
| "Recta por el origen" | `por_origen` | `x, y` | `b1` |
| Te dan solo las sumas (Σx, Σy, Σx², Σy², Σxy) | YAML o Python: `Simple(n=…, sx=…, sy=…, sxx=…, syy=…, sxy=…)` | — | igual que arriba |

**Fórmulas y criterios:**

- Validación, primer criterio (existencia): tc = b1/Sb1 = r·√(n−2)/√(1 − r²); se rechaza H0 (β1 = 0) si el valor absoluto de tc supera t(1−α; n−2). Además, **r en valor absoluto ≥ 0,7**.
- Segundo criterio (r² mínimo según el campo): social 0,4; econometría 0,6; procesos físicos e industriales 0,8; cualquier campo 0,9.
- Intervalo para β1: b1 ∓ t(1−α/2; n−2)·Sb1.
- Intervalo para ρ (Fisher): Z = ½·ln((1 + r)/(1 − r)) ∓ Z(1−α/2)/√(n − 3), y se vuelve con (e^(2Z) − 1)/(e^(2Z) + 1). Para ρ², los límites al cuadrado.
- Media de y en x0: ŷ0 ∓ t(1−α/2; n−2)·S·√(1/n + (x0 − x̄)²/(Σx² − n·x̄²)). Predicción de un valor: agregá 1 dentro de la raíz.
- **Doble log:** b1 es la elasticidad (cambio % de y por cada 1 % de x). **Log-lineal:** (b1 − 1)·100 es el cambio % de y por unidad de x.

### Tema VIII – Regresión múltiple

| Te preguntan | Cargás | Mirás |
|---|---|---|
| "¿Qué modelo elegiría?" (exploratorio) | `X` (una fila por variable), `y`, `nombres` | la tabla con DET, Cp/p, R², R² ajustado, S², PRESS |
| "¿Todas las variables aportan?" (confirmatorio) | lo mismo | `t` de cada variable contra t(1−α; n−p). Si una no rechaza, sacala y corré de nuevo |
| "Coeficientes de determinación parcial" | lo mismo | `parciales` |

**Criterios:**

- **Descartan un modelo:** DET ≤ 0,1 (colinealidad) o Cp/p ≥ 5.
- **Orientan:** R² ajustado alto, S² y PRESS bajos.
- **Decide** la t individual de cada variable.
- R² parcial: R²xᵢ = 1 − (1 − R²)/(1 − rᵢ²), con rᵢ² el de la regresión simple con esa variable.
- La F global se muestra, pero el apunte dice que no es robusta y ya no se usa.

---

## 6. Qué escribir en la hoja

**Ensayo de hipótesis:**

1. Criterio: "Criterio optimista (control de calidad): H0 supone que el proceso cumple."
2. H0 y H1 en símbolos y en palabras.
3. α y n.
4. Valor crítico con la fórmula y el número de tabla (copialo de la resolución).
5. CR: "Si x̄ > x̄c → se rechaza H0."
6. RD en palabras del problema: "Si en 16 envases el promedio supera 508,2 g, se rechaza el lote."
7. Muestra y decisión: "x̄ = 512 > 508,2 → se rechaza H0."
8. Conclusión: "**Puedo asegurar** que…" o "**No hay pruebas suficientes** para asegurar que…" (nunca "acepto H0").

**Intervalo de confianza:** "Con un 95 % de confianza, la media de la población está entre A y B [unidades]." Un solo límite: "…es como mínimo A" o "…como máximo B".

**Tamaño de muestra:** "Hacen falta n = … observaciones (siempre hacia arriba)". Si ya había muestra: "… o sea, … más".

**β y potencia:** "Si en realidad μ = μ1, la probabilidad de no darse cuenta es β = …; la de detectarlo es 1 − β = …".

**Chi-Cuadrado:** clases amalgamadas, ν = k − 1 − p con los números, χ²obs, χ²(1−α; ν) y la conclusión.

**Regresión:** la recta con sus coeficientes, los dos criterios de validación (tc y r²) y la interpretación de b1 en unidades.

---

## 7. Controlar a mano o con Probability Distributions

La app **Probability Distributions** (Matthew Bognar), en su **versión del celular**, da los mismos valores que este programa. Se verificó en Normal, t, χ², F, binomial y Poisson. Usa otras letras:

| Lo nuestro | En Probability Distributions |
|---|---|
| Z(p): cuantil de la Normal estándar | N(μ = 0, σ = 1); el desvío es σ, no σ² |
| t(p; ν) | t(df = ν) |
| χ²(p; ν) | χ²(df = ν) |
| F(p; ν1; ν2) | F(ν1, ν2), con el numerador primero |
| Fb(r/n; p) = P(r' ≤ r) | Bin(n, p), P(X ≤ x) con x = r |
| Gb(r/n; p) = P(r' ≥ r) | Bin(n, p), P(X ≥ x) con x = r |
| Fp y Gp de Poisson | Pois(λ) con λ = n·p |

- La app **trunca** el último decimal y el programa **redondea**: una diferencia de 1 en el último dígito no es un error.
- Para un cuantil, cargá la probabilidad acumulada a la izquierda (p) y leé x.
- **χ² con ν > 150:** la app y el programa dan el valor exacto (por ejemplo 233,9943 para χ²(0,95; 200)). El apunte usa ½(Z + √(2ν − 1))² = 233,7087. La resolución muestra los dos.
- En la app del celular, **✓ Verificar cálculos** compara unos 600 valores de distribuciones con scipy, y **Pruebas completas** corre los 2.637 casos de la suite de tests.

---

## 8. Formas de usar el programa

| Forma | Cómo | Cuándo conviene |
|---|---|---|
| App del celular | Abrir la página de GitHub Pages y «Agregar a pantalla de inicio» | En el celular y sin conexión. Mismos cálculos y mismos textos que en la compu, traducidos a JavaScript. |
| Interfaz gráfica | `python -m estad gui` | En la compu: elegís tema y cálculo y completás un formulario. |
| Menú interactivo | `python -m estad` | Un ejercicio suelto en la terminal. Te pide los datos de a uno. |
| Asistente de planteo | `python -m estad planteo` | Para decidir tema, cálculo y caso (también está en la app y en la interfaz). |
| Archivo YAML | `python -m estad resolver mi_parcial.yaml` | Un parcial entero: cargás todo una vez y lo corrés. |
| Python | `from estad import comp_medias` … | Cuando necesitás algo que el formulario no pide (por ejemplo, la Binomial del Tema VI). |

### La app del celular

- **Instalarla (iPhone):** abrir la página en **Safari**, **Compartir → Agregar a pantalla de inicio**. La primera vez tiene que haber conexión; después abre sin conexión. Verde «Listo · funciona sin conexión ✓»: ya se puede resolver.
- **Tema → cálculo → formulario → Resolver.** Abajo aparece la resolución completa. «Copiar todo» la copia como texto.
- **Lo cargado se guarda** en cada cálculo, y los datos (`x`, `y`, `n1`, `x1`, `tabla`…) pasan de un cálculo a otro.
- **Exámenes guardados:** los parciales de `ejemplos/*.yaml`. «Ver resolución» los resuelve tal cual; «Cargar en el formulario» los pasa al formulario para **cambiarles los números** si te toman uno parecido. También podés pegar o abrir un YAML propio.
- **Si un resultado sale con «nan»**, aparece un aviso rojo y ese resultado no se copia.
- **Actualizaciones:** con conexión, la app baja la versión nueva al abrirse. Si recién se corrigió algo, abrila con conexión, cerrala del todo y volvé a abrirla.

### Cómo se cargan los datos

- **Decimales:** con coma o con punto (`0,05` o `0.05`).
- **Listas:** separadas por espacios (`7 41 55 16 9`); en la app también un número por renglón.
- **Tablas** (`tabla`, `X`): una fila por renglón, o filas separadas por `;` (`450 680 320; 45 80 40`).
- **Campo vacío:** usa el valor por defecto o saltea el dato. Por ejemplo, `sigma` vacío significa σ desconocido.
- `conf`: acepta `0.90` o `90`.
- `caso`: `I`, `II` o `III` (ver 3.2). Un caso desconocido da error: nunca se toma otro en silencio.

---

## 9. Ejemplo completo: "incrustaciones en dos procedimientos"

> a) ¿Existen diferencias en la presencia de incrustaciones en los procedimientos? (α = 5 %)
> b) Estimar la diferencia mínima esperada en p.p.m. del procedimiento B respecto del A, con un nivel de confianza del 90 %.
> c) Con un 5 % de riesgo, ¿se puede afirmar que las incrustaciones del procedimiento A se ajustan a un modelo Gamma?

**Paso 0, qué tema es:**

- Las incrustaciones se **miden** en p.p.m., así que a) y b) son una **comparación de medias** (Tema V).
- c) es una **bondad de ajuste** de una variable continua (Tema VI).
- Si en cambio te dieran **cuántas piezas tienen o no tienen** incrustaciones, a) sería un **Chi-Cuadrado de consistencia** (tabla con / sin × procedimiento).

**Paso 1, decisiones:**

- **a)** "¿Existen diferencias?" se contesta a la luz de los datos. Mirás qué promedio dio más alto y lo ponés como población 1, con `caso: I`. El programa te muestra los dos x̄ al principio; si d te da negativo, invertí las poblaciones.
- **b)** "De B respecto de A" → población 1 = B, población 2 = A. "Mínima" → `unilateral: inferior`. Sin `caso` ni `alpha`, porque es solo estimación.
- **c)** Usás solo la columna de A. `modelo: gamma` (2 parámetros por momentos → p = 2).

**Plantilla YAML** (copiala como `mi_parcial.yaml`, completala y corré `python -m estad resolver mi_parcial.yaml`, o pegala en «Exámenes guardados → Resolver un YAML propio» de la app):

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

Si te dan **x̄, S y n** de cada procedimiento, usá `funcion: comparar` con `x1, S1, n1, x2, S2, n2`. Si te dan **los datos sueltos**, calculá antes x̄ y S con `media.describir(datos)`.

**Qué mirar y qué escribir:**

- **a)** La prueba F previa (amalgamado o Welch), H0: δ ≤ 0, dc y la decisión.
  - Si se rechaza: "Puedo asegurar que el procedimiento [1] presenta más incrustaciones que el [2]".
  - Si no: "No hay pruebas suficientes para afirmar que existan diferencias".
- **b)** `minimo`: "Con 90 % de confianza, el procedimiento B tiene como mínimo [minimo] p.p.m. más que el A". Si da negativo: "B podría tener hasta [valor] p.p.m. menos que A".
- **c)** λ̂ y r̂ por momentos, las clases amalgamadas, χ²obs, ν y χ²(0,95; ν).
  - Si no se rechaza: "No se puede rechazar que las incrustaciones de A sigan una Gamma; el modelo es un buen candidato".

**Un ejemplo real, ya cargado:** `ejemplos/parcial_alternativo.yaml` es un parcial con la misma estructura (dos máquinas con tabla de frecuencias, diferencia máxima, ajuste a Gamma y un ensayo de proporciones). Está en «Exámenes guardados» de la app.

---

## 10. Diferencias con la guía y dudas abiertas

| Tema | Qué pasa | Qué hace el programa |
|---|---|---|
| III-3 b (intervalo con r = 0) | El apunte usa α y la guía α/2 | Apunte por defecto; `r0_alfa: guia` para la otra |
| III-18 (plan exacto) | El apunte no define la "solución óptima" | Reproduce 9 de los 10 planes de la guía |
| III-16 b, IV-5 b, VII-13 e, VIII-2 b | Erratas de la guía | Da el valor del apunte (ver `README.md`) |
| χ² con ν > 150 | El apunte aproxima con ½(Z + √(2ν − 1))² | Calcula exacto y muestra la aproximación |
| Fe en Chi-Cuadrado | El apunte (p. 85) escribe "mayores que 5" | Amalgama si Fe < 5 (Fe = 5 justo queda sola). **Pendiente de revisar con los apuntes de clase** |
| F previa con α = 10 % | El apunte no fija ese α; viene de la cátedra | Usa α = 0,10 |
| Signo en muestras amalgamadas | El apunte define δ = μ2 − μ1 en ese apartado | Siempre μ1 − μ2: es lo mismo con las poblaciones renombradas |
| VIF en regresión múltiple | El apunte lo da como opcional (< 10) | No lo calcula; usa DET y los rᵢ² |

---

## 11. Qué no hace el programa (y qué hacer)

| Situación | Qué hacer |
|---|---|
| Dibujar curvas OC o de potencia | Corré `beta` (o el ensayo con `mu1`, `sigma1`, `p1` o `phi1`) para varios valores y graficá a mano. |
| β o n por α y β con σ desconocido | El apunte no lo desarrolla (t no central). Si el enunciado da un σ "estimado", usalo como σ. |
| `params` (diccionario) desde el menú de la terminal | Usá la interfaz gráfica, la app, un YAML o Python. |
| Muestreo a la Pascal | El apunte no lo desarrolla. |

## 12. Checklist antes de entregar

- [ ] ¿Escribiste el criterio (optimista, pesimista o "a la luz de los datos") y por qué?
- [ ] ¿H0 y H1 tienen su significado en palabras?
- [ ] ¿Elegiste bien Z o t (σ conocido o solo S) y corregiste por N si era un lote?
- [ ] ¿Copiaste el valor crítico con el número de tabla?
- [ ] ¿Escribiste la CR **y** la RD en palabras del problema?
- [ ] ¿La conclusión dice "puedo asegurar" o "no hay pruebas suficientes" (nunca "acepto H0")?
- [ ] ¿Los n están redondeados hacia arriba, y dijiste "cuántos más" si lo preguntaban?
- [ ] ¿En Chi-Cuadrado anotaste las clases amalgamadas y ν con los números?
- [ ] ¿Pusiste unidades en todos los resultados?
