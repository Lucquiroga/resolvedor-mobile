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

- Fe ≥ 5: si no se cumple, se amalgaman clases.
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
- `tests/test_guia.py`: cada test reproduce un ejercicio de la guía con su respuesta (47 pasan, 5 xfail). Correr `python -m pytest -q` después de cada cambio.
- `ejemplos/*.yaml`: ejemplos de los parciales. `parcial_alternativo.yaml` es un parcial real resuelto.

## Discrepancias pendientes (esperando los apuntes en papel del usuario)

- **III-3b:** con r = 0, el apunte usa α (da 0,2057) y la guía usa α/2 (da 0,2589). Las dos opciones están implementadas en `bernoulli.intervalo(r0_alfa=...)`.
- **III-18:** el plan de muestreo exacto no reproduce la respuesta de la guía.
- **Aproximación Poisson para n** (III-11c, 17, 22): no reproduce la respuesta de la guía.
- **IV-5b:** la guía es inconsistente con IV-4b.
- **VII-13e:** probablemente es un error de tipeo de la guía.

## Estilo

Todo en castellano: mensajes, pasos y nombres. Los números se muestran con coma decimal (`fmt`). Cada resultado tiene que poder copiarse en un examen: H0, valor crítico, condición de rechazo y conclusión.
