"""Explicaciones para el alumno de cada cálculo («Qué hace este cálculo» en la app, la interfaz y el menú).

Están en Markdown simple (negrita, listas). Si un cálculo no tiene explicación acá, se muestra el docstring.
"""
from __future__ import annotations

import inspect
import re

EXPLICACIONES = {
    # ---------------- Tema I – Media ----------------
    "media.intervalo": """\
**Para qué sirve:** estimar la media μ de la población con un intervalo de confianza.

**Cuándo usarlo:** «estime con 95 % de confianza el peso medio», «¿cuál es el valor máximo/mínimo de μ?».

**Qué necesitás:** x̄, n, la confianza y σ (si es conocido) o S (si se calculó de la muestra). Si la población es chica, N.

**Cómo se resuelve:**
1. Con σ conocido se usa la Normal (Z); con S, la t de Student con ν = n − 1.
2. Intervalo: α/2 en cada cola → Z(1−α/2). Solo máximo o solo mínimo: todo α en una cola → Z(1−α).
3. Desvío del estimador: σx̄ = σ/√n (con N, se multiplica por √((N−n)/N)).
4. Error muestral: e = Z·σx̄. Límites: x̄ − e y x̄ + e.

**Qué da:** A y B (o un solo límite) y el error e.""",

    "media.n_para_error": """\
**Para qué sirve:** calcular cuántas observaciones hacen falta para estimar μ con un error máximo e.

**Cuándo usarlo:** «¿cuántas piezas hay que medir para que el error no supere 0,5 mm con 95 % de confianza?».

**Qué necesitás:** el error e, la confianza y σ (o S de una muestra piloto). Si hay población finita, N. Si ya tenés una muestra, cuántas observaciones tiene.

**Cómo se resuelve:**
1. Se despeja n de e = Z(1−α/2)·σ/√n → n = (Z·σ/e)².
2. Con S, como t depende de n, se itera hasta que n se repite.
3. Con N: n = N·n∞/(N + n∞).
4. n siempre se redondea hacia arriba.

**Qué da:** n y cuántas observaciones faltan.""",

    "media.ensayo": """\
**Para qué sirve:** decidir si la media μ cumple lo que se afirma (por ejemplo, «el contenido medio es de al menos 500 g»).

**Cuándo usarlo:** cuando hay que aceptar o rechazar una afirmación sobre μ con un riesgo α.

**Qué necesitás:** μ0, el caso, α, n y σ o S. Para decidir, x̄. Para β, el valor alternativo μ1.

**Cómo se elige el caso:**
- **Caso I** (H0: μ ≤ μ0): se rechaza si x̄ sale muy grande (cola derecha).
- **Caso II** (H0: μ ≥ μ0): se rechaza si x̄ sale muy chico (cola izquierda).
- **Caso III** (H0: μ = μ0): se rechaza si x̄ se aleja hacia cualquier lado (α/2 por cola).

**Cómo se resuelve:**
1. Valor crítico a priori: x̄c = μ0 ± Z(1−α)·σ/√n.
2. Se compara x̄ con x̄c y se decide.
3. β = probabilidad de no rechazar si en realidad μ = μ1.

**Qué da:** H0 y H1, x̄c, la condición de rechazo, la decisión y β si se pide.""",

    "media.beta": """\
**Para qué sirve:** calcular el error de tipo II (β) y la potencia (1 − β) de un ensayo sobre μ.

**Cuándo usarlo:** «¿cuál es la probabilidad de no detectar que la media bajó a 492?».

**Qué necesitás:** μ0, el caso, α, n, σ y el valor alternativo μ1.

**Cómo se resuelve:**
1. Se calcula el valor crítico x̄c con μ0.
2. β = probabilidad de que x̄ caiga en la zona de aceptación si μ = μ1: se estandariza z = (x̄c − μ1)/σx̄ y se busca en la tabla Normal.

**Qué da:** β y la potencia 1 − β.""",

    "media.n_alfa_beta": """\
**Para qué sirve:** calcular el n que asegura a la vez el riesgo α (con μ0) y el riesgo β (con μ1).

**Cuándo usarlo:** «¿qué tamaño de muestra hace falta para que α = 5 % y, si la media fuera 492, β = 10 %?».

**Qué necesitás:** μ0, μ1, σ, α y β.

**Cómo se resuelve:**
1. El caso sale de comparar μ1 con μ0.
2. Se pide que el mismo x̄c deje α del lado de μ0 y β del lado de μ1.
3. Despejando: n = [(Z(1−α) + Z(1−β))·σ/(μ1 − μ0)]², redondeado hacia arriba.

**Qué da:** n y el valor crítico x̄c con ese n.""",

    "media.alfa_posteriori": """\
**Para qué sirve:** calcular el riesgo a posteriori α*: el α más chico con el que se rechazaría H0 con la muestra obtenida.

**Cuándo usarlo:** «¿con qué riesgo se podría afirmar que la media es menor que 250?».

**Qué necesitás:** μ0, x̄, n y σ o S.

**Cómo se resuelve:**
1. Se estandariza la distancia entre x̄ y μ0: Z (o t) = |x̄ − μ0|/σx̄.
2. α* es la probabilidad de la cola más allá de ese valor.

**Qué da:** α*. Con cualquier α ≥ α* se rechaza H0.""",

    # ---------------- Tema II – Varianza ----------------
    "varianza.intervalo": """\
**Para qué sirve:** estimar la varianza σ² o el desvío σ de la población con un intervalo de confianza.

**Cuándo usarlo:** «estime con 95 % de confianza la variabilidad del proceso», «¿cuál es el desvío máximo?».

**Qué necesitás:** n, S y la confianza. Elegí si el intervalo es para σ (desvío) o para σ² (varianza).

**Cómo se resuelve:**
1. (n−1)S²/σ² sigue una Chi-Cuadrado con ν = n − 1.
2. A = (n−1)S²/χ²(1−α/2; ν) y B = (n−1)S²/χ²(α/2; ν).
3. Para σ, se saca la raíz de los dos límites.

**Qué da:** los límites del intervalo (o uno solo si se pide máximo o mínimo).""",

    "varianza.n_relacion": """\
**Para qué sirve:** calcular el n para que el intervalo de σ (o σ²) tenga una relación R = B/A entre sus límites.

**Cuándo usarlo:** «¿qué n hace falta para que el límite superior no supere el doble del inferior?».

**Qué necesitás:** R, la confianza y si R es para σ o para σ².

**Cómo se resuelve:**
1. Si R es para σ, se eleva al cuadrado (para σ²).
2. Ecuación de García: a = Z(1−α/2)(∛R + 1)/(2(∛R − 1)); ν = (2/9)(a + √(a²+1))².
3. n = ν + 1, redondeado hacia arriba.

**Qué da:** ν, n y cuántas observaciones faltan.""",

    "varianza.ensayo": """\
**Para qué sirve:** decidir si la variabilidad (σ o σ²) cumple lo que se afirma.

**Cuándo usarlo:** «la especificación exige σ ≤ 2,5: ¿se cumple con α = 5 %?».

**Qué necesitás:** σ0, el caso, α y n. Para decidir, S. Para β, el valor alternativo σ1.

**Cómo se elige el caso:**
- **Caso I** (H0: σ ≤ σ0): se rechaza si S² sale muy grande.
- **Caso II** (H0: σ ≥ σ0): se rechaza si S² sale muy chico.
- **Caso III** (H0: σ = σ0): α/2 en cada cola.

**Cómo se resuelve:**
1. Valor crítico: Sc² = σ0²·χ²/(n−1), con χ²(1−α; ν) en el caso I o χ²(α; ν) en el caso II.
2. Se compara S² con Sc².
3. β con la Chi-Cuadrado usando σ1.

**Qué da:** Sc² (y Sc), la condición de rechazo, la decisión y β si se pide.""",

    "varianza.n_alfa_beta": """\
**Para qué sirve:** calcular el n de un ensayo sobre σ que cumpla α (con σ0) y β (con σ1).

**Cuándo usarlo:** «¿cuántas piezas hay que medir para detectar con β = 5 % que el desvío subió a 4?».

**Qué necesitás:** σ0, σ1, α y β.

**Cómo se resuelve:**
1. El caso sale de comparar σ1 con σ0; R = cociente de las varianzas (mayor sobre menor).
2. Ecuación de García: a = (Z(1−α) + Z(1−β)·∛R)/(2(∛R − 1)); ν = (2/9)(a + √(a²+1))².
3. n = ν + 1, redondeado hacia arriba.

**Qué da:** n y el valor crítico Sc con ese n.""",

    # ---------------- Tema III – Bernoulli ----------------
    "bernoulli.intervalo": """\
**Para qué sirve:** estimar la proporción p (de defectuosos, de éxitos) con un intervalo de confianza exacto.

**Cuándo usarlo:** «en 80 piezas hubo 6 defectuosas: estime la proporción de defectuosos».

**Qué necesitás:** r (cantidad de éxitos), n y la confianza.

**Cómo se resuelve:**
1. Se usa la binomial exacta (Fb y Gb), como indica el apunte.
2. A: el p con el que sacar r o más tiene probabilidad α/2 → Gb(r/n; A) = α/2.
3. B: el p con el que sacar r o menos tiene probabilidad α/2 → Fb(r/n; B) = α/2.
4. Se verifica con la F de Snedecor.
5. Con r = 0: A = 0 y, según el apunte, Fb(0/n; B) = α.

**Qué da:** A y B (o un solo límite si se pide máximo o mínimo).""",

    "bernoulli.elegir_aproximacion": """\
**Para qué sirve:** decidir si se aproxima la binomial con la Normal o con Poisson.

**Cuándo usarlo:** antes de calcular un tamaño de muestra con una aproximación.

**Qué necesitás:** n y p.

**Cómo se resuelve:**
1. Normal si np > 10 y n(1−p) > 10.
2. Poisson si p ≤ 0,005.
3. Si se cumplen las dos o ninguna, criterio de Mermoz: n0 = 0,23(1−p)²/p³; si n > n0, Normal; si no, Poisson.

**Qué da:** la aproximación que corresponde.""",

    "bernoulli.n_estimar": """\
**Para qué sirve:** calcular cuántas unidades hay que revisar para estimar p con un error máximo e.

**Cuándo usarlo:** «¿cuántas piezas revisar para estimar la proporción de defectuosos con un error de 0,03?».

**Qué necesitás:** e, la confianza y una estimación previa p̂ (si no hay, 0,5, que es el peor caso).

**Cómo se resuelve:**
1. Aproximación Normal: n = (Z(1−α/2)/e)²·p̂(1−p̂) + 1.
2. n se redondea hacia arriba.

**Qué da:** n y cuántas unidades faltan.""",

    "bernoulli.ensayo": """\
**Para qué sirve:** decidir si la proporción p cumple lo que se afirma, con la binomial exacta.

**Cuándo usarlo:** «el proveedor asegura a lo sumo 5 % de defectuosos: en 100 hubo 9, ¿se rechaza el lote?».

**Qué necesitás:** p0, el caso, α y n. Para decidir, r. Para β, el valor alternativo p1.

**Cómo se elige el caso:**
- **Caso I** (H0: p ≤ p0): se rechaza con muchos éxitos; rc es el menor r con Gb(r/n; p0) ≤ α.
- **Caso II** (H0: p ≥ p0): se rechaza con pocos éxitos; rc es el mayor r con Fb(r/n; p0) ≤ α.
- **Caso III** (H0: p = p0): α/2 en cada cola.

**Cómo se resuelve:**
1. Se busca rc probando valores de r en la binomial.
2. Se compara r con rc.
3. β con la binomial usando p1.

**Qué da:** rc, el α real, la decisión y β si se pide.""",

    "bernoulli.alfa_posteriori": """\
**Para qué sirve:** calcular el riesgo a posteriori α*: el α más chico con el que se rechazaría H0 con la muestra obtenida.

**Cuándo usarlo:** «¿con qué riesgo se puede afirmar que hay más de 10 % de defectuosos?».

**Qué necesitás:** p0, n, r y el caso.

**Cómo se resuelve:**
1. Caso I: α* = Gb(r/n; p0), la probabilidad de r o más si p = p0.
2. Caso II: α* = Fb(r/n; p0), la probabilidad de r o menos.

**Qué da:** α*. Con cualquier α ≥ α* se rechaza H0.""",

    "bernoulli.plan_exacto": """\
**Para qué sirve:** diseñar un plan de muestreo (n; rc) con la binomial exacta que cumpla α y β.

**Cuándo usarlo:** «diseñe un plan que acepte lotes con 2 % de defectuosos con α = 5 % y rechace los de 8 % con β = 10 %».

**Qué necesitás:** p0, p1, α y β.

**Cómo se resuelve:**
1. El caso sale de comparar p1 con p0.
2. Se prueba n = 1, 2, 3, …: para cada n se calcula el rc exacto y se verifica que α real ≤ α y β real ≤ β.
3. La guía toma como «solución óptima» el plan cuyos α y β reales quedan más cerca de los pedidos.

**Qué da:** n, rc, α real y β real, y también el primer n que cumple.""",

    "bernoulli.n_normal": """\
**Para qué sirve:** calcular un plan (n; rc) con la aproximación Normal.

**Cuándo usarlo:** cuando la aproximación que corresponde es la Normal (np > 10 y n(1−p) > 10).

**Qué necesitás:** p0, p1, α y β.

**Cómo se resuelve:**
1. n = [(Z(1−α)√(p0q0) + Z(1−β)√(p1q1))/(p1 − p0)]², redondeado hacia arriba.
2. Con ese n, rc se busca con la binomial exacta.

**Qué da:** n, rc y el β real.""",

    "bernoulli.n_poisson": """\
**Para qué sirve:** calcular un plan (n; rc) con la aproximación de Poisson (p chico).

**Cuándo usarlo:** cuando la aproximación que corresponde es Poisson (p ≤ 0,005 o por Mermoz).

**Qué necesitás:** p0, p1, α y β.

**Cómo se resuelve:**
1. R = cociente entre p1 y p0 (mayor sobre menor).
2. Ecuación de García (apunte, pp. 46-47) para ν.
3. rc sale de ν; n = máx de los dos cocientes χ²/(2p).
4. Con ese n, se informa el rc crítico exacto.

**Qué da:** ν, n y rc.""",

    "bernoulli.aql_ltpd": """\
**Para qué sirve:** dado un plan (n; rc), pasar de riesgos a calidades o al revés: con α se busca el AQL (p0) y con el AQL se calcula α; con β se busca el LTPD (p1) y con el LTPD se calcula β.

**Cuándo usarlo:** «para el plan n = 125, rc = 4, ¿qué calidad acepta con α = 5 %?», o «con AQL = 5 %, ¿cuál es el riesgo del proveedor?».

**Qué necesitás:** n, rc y, de cada lado, uno de los dos: α o el AQL (p0); β o el LTPD (p1).

**Cómo se resuelve:**
1. Riesgo del proveedor: α = Gb(rc/n; AQL) (rechazar un lote bueno). Si te dan α, se busca el AQL que cumple eso.
2. Riesgo del consumidor: β = Fb(rc−1/n; LTPD) (aceptar un lote malo). Si te dan β, se busca el LTPD.

**Qué da:** AQL, LTPD y los α o β que falten.""",

    "bernoulli.n_relacion": """\
**Para qué sirve:** calcular el n para que el intervalo de p tenga una relación R = B/A entre sus límites.

**Cuándo usarlo:** «¿qué n hace falta para que el límite superior sea a lo sumo el triple del inferior?».

**Qué necesitás:** R, la confianza, una estimación p̂ y el método (Normal o Poisson).

**Cómo se resuelve:**
1. Normal: n = [(R + 1)·Z(1−α/2)/(R − 1)]²·(1/p̂ − 1) + 1.
2. Poisson: se prueban valores hasta que el cociente de las χ² alcanza R.

**Qué da:** n.""",
    # ---------------- Temas VII y VIII – Regresión ----------------
    "regresion.ajuste": """\
**Para qué sirve:** encontrar la recta ŷ = b0 + b1·x que mejor describe cómo cambia y con x, y decidir si la relación existe y es fuerte.

**Cuándo usarlo:** «investigar la relación lineal», «interpretar los estimadores», «determinar la influencia porcentual de x», «¿es válido el modelo?».

**Qué necesitás:** los pares (x, y). Opcional: el riesgo α y el campo (social, econometría, industrial) para el r² mínimo.

**Cómo se resuelve:**
1. Medias y sumas de cuadrados: Sxx = Σx² − n·x̄², Syy = Σy² − n·ȳ², Sxy = Σyx − n·x̄·ȳ.
2. Recta: b1 = Sxy/Sxx (pendiente) y b0 = ȳ − b1·x̄ (ordenada).
3. Desvío de la regresión S = √(SCR/(n − 2)) y desvío de b1: Sb1 = S/√Sxx.
4. Criterio 1, existencia: H0 β1 = 0; tc = b1/Sb1 contra t(1−α; n−2), según el apunte. Si |tc| es mayor, existe relación lineal.
5. Criterio 2, fuerza: r = Sxy/√(Sxx·Syy), con |r| ≥ 0,7, y r² contra el mínimo del campo (0,4 / 0,6 / 0,8 / 0,9).

**Qué da:** b0, b1, S, Sb1, r, r² (influencia porcentual) y la decisión. b1 es cuánto cambia y por cada unidad de x.""",

    "regresion.ic_rho": """\
**Para qué sirve:** estimar con un intervalo la correlación ρ de la población (y ρ², la proporción explicada).

**Cuándo usarlo:** «estimar el coeficiente de correlación poblacional», «¿entre qué valores está ρ?».

**Qué necesitás:** los pares (x, y) y la confianza.

**Cómo se resuelve:**
1. r no es Normal, así que se transforma con Fisher: Z = ½·ln((1 + r)/(1 − r)).
2. Z es aproximadamente Normal con desvío 1/√(n − 3): límites Z ∓ Z(1−α/2)/√(n − 3).
3. Se vuelve a ρ con (e^(2Z) − 1)/(e^(2Z) + 1).
4. ρ²: se elevan al cuadrado los límites (si el intervalo de ρ incluye el 0, el mínimo de ρ² es 0).

**Qué da:** A y B para ρ y para ρ².""",

    "regresion.ic_b1": """\
**Para qué sirve:** estimar la pendiente β1 de la población, o sea cuánto cambia en promedio y por cada unidad de x.

**Cuándo usarlo:** «¿qué influencia (mínima/máxima) puede atribuirse a x por cada unidad?», «estimar β1».

**Qué necesitás:** los pares (x, y), la confianza y, si piden solo el mínimo o el máximo, `unilateral`.

**Cómo se resuelve:**
1. Sb1 = S/√Sxx.
2. t de Student con ν = n − 2. Intervalo: t(1−α/2); un solo límite: t(1−α).
3. Límites: b1 ∓ t·Sb1.
4. Ojo con el signo: si b1 es negativo, la influencia mínima en valor absoluto es el límite superior.

**Qué da:** A y B (o un solo límite).""",

    "regresion.ensayo_b1": """\
**Para qué sirve:** probar si la pendiente β1 es mayor, menor o distinta de un valor β10.

**Cuándo usarlo:** «¿se puede asegurar que por cada unidad de x, y aumenta más de …?».

**Qué necesitás:** los pares (x, y), β10, el caso y α.

**Cómo se resuelve:**
1. Sb1 = S/√Sxx; t de Student con ν = n − 2.
2. Caso I (H0 β1 ≤ β10): b1c = β10 + t(1−α)·Sb1; se rechaza si b1 > b1c.
3. Caso II (H0 β1 ≥ β10): b1c = β10 − t(1−α)·Sb1; se rechaza si b1 < b1c.
4. Caso III (H0 β1 = β10): b1c = β10 ∓ t(1−α/2)·Sb1; se rechaza si b1 queda afuera.

**Qué da:** el valor crítico y la decisión.""",

    "regresion.intervalo_y": """\
**Para qué sirve:** estimar y para un valor dado x0: el valor medio de y (todas las observaciones con ese x) o un valor individual (una sola observación nueva).

**Cuándo usarlo:** «estimar la conductividad media para 5 ppm» (media) o «¿qué valor tendrá un lingote con 5 ppm?» (predicción individual).

**Qué necesitás:** los pares (x, y), x0, la confianza; `prediccion` para un valor individual y `unilateral` si piden solo el mínimo o el máximo.

**Cómo se resuelve:**
1. ŷ0 = b0 + b1·x0.
2. Desvío: S·√(1/n + (x0 − x̄)²/Sxx) para la media; S·√(1 + 1/n + (x0 − x̄)²/Sxx) para un valor individual (más ancho).
3. t de Student con ν = n − 2: t(1−α/2) para el intervalo, t(1−α) para un solo límite.
4. Límites: ŷ0 ∓ t·desvío.

**Qué da:** ŷ0, A y B (o un solo límite).""",

    "regresion.por_origen": """\
**Para qué sirve:** ajustar una recta que pasa por el origen, ŷ = b1·x, sin ordenada.

**Cuándo usarlo:** solo si por la lógica del problema y = 0 cuando x = 0 (ej.: sin producción no hay costo variable).

**Qué necesitás:** los pares (x, y).

**Cómo se resuelve:** b1 = Σyx/Σx². Si los datos están lejos de x = 0, compará con la recta común: puede ajustar mucho peor.

**Qué da:** b1.""",

    "regresion.comparar_modelos": """\
**Para qué sirve:** elegir entre los modelos linealizables del apunte el que mejor describe los datos.

**Cuándo usarlo:** «¿qué modelo ajusta mejor?», cuando la nube de puntos es curva.

**Qué necesitás:** los pares (x, y).

**Cómo se resuelve:**
1. Se ajusta una recta a los datos transformados: lineal (y vs x), doble log (ln y vs ln x), log-lineal (ln y vs x) y lineal-log (y vs ln x).
2. Se elige el de mayor |r|.
3. Después se valida con «Recta de mínimos cuadrados y validación» y esa transformación.

**Qué da:** r, b0 y b1 de cada modelo y el elegido.""",

    "regresion.multiple": """\
**Para qué sirve:** ajustar y = b0 + b1·x1 + … + bk·xk con varias variables y decidir cuáles sirven.

**Cuándo usarlo:** «regresión múltiple», «¿qué variables conviene incluir?», «validar el modelo».

**Qué necesitás:** los valores de cada variable x (una fila por variable) e y; opcional, los nombres y α.

**Cómo se resuelve:**
1. Exploratorio: todos los modelos posibles. Se descartan los de DET ≤ 0,1 (multicolinealidad) y Cp/p ≥ 5; entre los que quedan, R² ajustado alto y S² y PRESS bajos.
2. Confirmatorio del modelo completo: coeficientes, R² y R² ajustado.
3. F global (según el apunte, no robusta) y t de cada variable: si |tc| ≤ t(1−α; n−p), la variable no aporta y se saca.
4. R² parciales: R²xi = 1 − (1 − R²)/(1 − rᵢ²).

**Qué da:** la tabla del exploratorio, los b, R², R² ajustado, F, la t de cada variable y los R² parciales.""",
}


def explicacion(func) -> str:
    """Explicación en Markdown del cálculo; si no hay, el docstring de la función."""
    clave = f"{func.__module__.split('.')[-1]}.{func.__name__}"
    return EXPLICACIONES.get(clave) or inspect.getdoc(func) or ""


def texto_plano(md: str) -> str:
    """La explicación sin marcas de Markdown, para la interfaz de escritorio y el menú."""
    return re.sub(r"\*\*(.+?)\*\*", r"\1", md).replace("`", "")
