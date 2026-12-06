# estad — Resolvedor de Estadística Aplicada (apunte de Dopazo)

Resuelve los ejercicios de la Guía de Problemas 2026 con las fórmulas y convenciones del apunte del Ing. Sergio Dopazo. Cada resultado trae los pasos redactados como en la guía: H0 y criterio, valor crítico, condición de rechazo (CR), regla de decisión (RD) y conclusión.

## Instalación

Necesitás Python 3.10 o más nuevo. El instalador revisa la versión, instala los paquetes (numpy, scipy, pyyaml, pytest) y verifica que el programa y la interfaz gráfica carguen.

- **Windows:** doble clic en `instalar.bat`, o en la terminal de IntelliJ `.\instalar.bat`. Si no hay Python, ofrece instalarlo con winget.
- **macOS / Linux:** `sh instalar.sh`.
- **Desde IntelliJ:** abrí `instalar.py` y apretá Run. Se instala en el intérprete del proyecto, así que después todo anda con Run.

Opciones: `--venv` instala en un entorno aislado `.venv` (después hay que elegirlo como intérprete en IntelliJ: *Settings > Project > Python Interpreter > Add Interpreter > Existing*), y `--tests` corre además todos los tests de la guía. Si el Python del sistema no deja instalar paquetes (algunos Linux y Homebrew), el instalador crea `.venv` solo.

A mano: `python -m pip install -r requirements.txt`.

## Guía por tipo de pregunta

**`docs/GUIA_DE_USO.md`**: qué función usar según lo que te pregunten ("¿existen diferencias?", "diferencia mínima esperada", "¿se ajusta a una Gamma?", etc.), qué cargar, qué línea mirar y qué escribir. También se ve con `python -m estad ayuda`.

## Uso

**Interfaz gráfica** (recomendada): elegís tema y cálculo, cargás los datos y muestra los pasos para copiar en la hoja, con H0 en azul, la condición de rechazo en naranja y la decisión en un recuadro.

```bash
python -m estad gui
```

También se abre ejecutando `estad/gui.py` (botón Run de IntelliJ). Con **Shift+M** (o el botón «Guía de uso») se abre una ventana con la guía de uso (`docs/GUIA_DE_USO.md`): qué función usar según lo que pregunten, con buscador. Desde la terminal: `python -m estad ayuda`. Los campos con `*` son obligatorios y cada uno tiene una ayuda debajo. Los datos (marcas, frecuencias, x, y…) se conservan al pasar de un cálculo a otro; las opciones (caso, h, conf, unilateral…) vuelven a su valor por defecto.

**App del celular** (carpeta `web/`): la misma interfaz para el celular, instalable desde Safari con «Agregar a pantalla de inicio» y usable sin conexión. Los cálculos están traducidos a **JavaScript** en `web/js/` (un archivo por módulo, con las mismas fórmulas, redondeos y textos; las distribuciones se calculan con precisión completa, sin scipy), así que abre al instante y no depende del scipy del celular. El formulario, las opciones y las ayudas salen de `estad/meta.py`, el mismo módulo que usa la interfaz de escritorio, a través de `web/catalogo.json` y `web/firmas.json`. Se publica con GitHub Pages desde la raíz de `main` (`index.html` redirige a `web/`).

- Después de cambiar una función, una opción o un YAML de `ejemplos/`, correr `python web/generar.py` (regenera `web/catalogo.json`, `firmas.json`, `examenes.json` y `diagnostico.json`). `tests/test_web.py` falla si quedaron desactualizados.
- Probar en la compu: `python -m http.server 8765` desde la raíz del repo y abrir `http://localhost:8765/web/`.
- **Que JavaScript dé lo mismo que Python:** `python web/grabar_casos.py` corre toda la suite de `pytest` grabando cada llamada que hace un test (argumentos y resultado completo) y los exámenes guardados en `web/js/casos.json` (tarda cerca de una hora). `web/pruebas.html` corre esos casos en el navegador (en la compu o en el celular) y exige el mismo texto para la hoja, los mismos valores (error relativo ≤ 1e‑9), la misma decisión y los mismos errores; además compara las distribuciones con scipy (`diagnostico.json`) y el lector de YAML con pyyaml. Hoy: **2.597 de 2.597 iguales**. Si cambiás una función en Python, hacé el mismo cambio en `web/js/`, volvé a grabar los casos y corré `pruebas.html`.

**Modo interactivo en consola** (te pregunta tema, cálculo y datos):

```bash
python -m estad
```

- Los números pueden ir con coma o punto (`0,05` o `0.05`).
- Las listas se escriben separadas por espacios: `3,8 3,74 3,98`.
- Las tablas se escriben con filas separadas por `;`: `10 22; 20 12`.
- Enter deja el valor por defecto o lo saltea (por ejemplo, `sigma` vacío = σ desconocido).
- `caso` es `I` (H0 con ≤, cola derecha), `II` (H0 con ≥, cola izquierda) o `III` (bilateral).
- `conf` acepta `0.95` o `95`.
- En comparación de medias, si cargás `conf` y dejás vacíos `caso` y `alpha`, el programa **solo estima** (no hace el ensayo).

**Desde un archivo YAML** (varios problemas juntos):

```bash
python -m estad resolver ejemplos/parcial2_ejemplos.yaml
```

En `ejemplos/` hay archivos para los dos parciales, con ejercicios de la guía.

**Desde Python:**

```python
from estad import media, comp_medias, regresion
print(media.ensayo(4, "II", 0.05, 5, sigma=0.15, xbar=3.904, mu1=3.85))
print(comp_medias.comparar(8.5, 1.2, 21, 7.6, 1.25, 61, "I", 0.05, delta0=0.45))
s = regresion.Simple([5, 7.2, 6.3, 4.2, 5.4, 6.8], [72, 79, 73, 59, 67, 69])
print(s.ajuste()); print(s.intervalo_y(0, 0.95))
```

## Qué resuelve cada módulo

| Módulo | Tema | Funciones |
|---|---|---|
| `media` | I | `intervalo` (Z o t, población finita, un solo límite), `n_para_error`, `ensayo` (casos I/II/III), `beta`, `n_alfa_beta`, `alfa_posteriori` |
| `varianza` | II | `intervalo` (σ o σ²), `n_relacion` (García), `ensayo` (Sc, β), `n_alfa_beta` (García) |
| `bernoulli` | III | `intervalo` exacto, `elegir_aproximacion` (Mermoz), `n_estimar`, `n_relacion` (por relación entre límites, Normal o Poisson), `ensayo` exacto (rc, β), `alfa_posteriori`, `plan_exacto` (solución óptima de la guía por defecto), `n_normal`, `n_poisson` (aproximación de Poisson con la "a" de García de cada caso, como el apunte), `aql_ltpd` |
| `comp_varianzas` | IV | `intervalo`, `ensayo` (con φ0 ≠ 1 para porcentajes), `prueba_F_previa`, `n_alfa_beta`, `n_relacion` |
| `comp_medias` | V | `comparar` (F previa automática → amalgamado o Welch; σ conocidos; porcentual con `h`), `apareadas`, `h_minimo`, `n_para_error` |
| `chi2` | VI | `contingencia` (independencia/consistencia), `bondad_ajuste` (amalgama Fe < 5), `ajuste_poisson`, `ajuste_continuo` (Normal, log-normal, exponencial, Gamma, Pareto, Gumbel del máximo y del mínimo, Weibull, uniforme; parámetros por momentos del Apéndice A; agrega las clases de las colas como el apunte) |
| `regresion` | VII y VIII | `Simple` (datos o sumas; lineal, doble log, log-lineal, lineal-log): `ajuste`, `ic_rho`, `ic_b1`, `ensayo_b1`, `intervalo_y`; `por_origen`, `comparar_modelos`, `multiple` (exploratorio + confirmatorio + R² parciales) |

## Tests

```bash
python -m pytest -q
```

Resultado actual: **152 pasan y 1 figura como `xfail`**. `tests/test_guia.py` tiene los ejercicios originales y `tests/test_guia_completa.py` el resto de la guía: están todos los ejercicios con respuesta de los Temas I a VIII. `tests/test_parciales.py` resuelve parciales y finales reales ya corregidos (1.er parcial 2016, 2.º parcial 2015, 2017 y 2019, finales 2015 y 2016).

Errores de los alumnos que aparecen en esas hojas (el programa da el valor correcto):

| Examen | Qué pasa |
|---|---|
| 2.º parcial 2015, Chi² | Suma mal los términos: 63,96. Con los mismos Eᵢⱼ da 64,505. |
| 2.º parcial 2015, Gumbel | θ = x̄ + β·C (237,68). Para el máximo es θ = x̄ − β·C = 195,15. |
| 2.º parcial 2017, punto 1 | Bilateral con la condición de rechazo al revés (corregido con R). Se plantea a la luz de los datos. |
| Final 2016, regresión | Centra el intervalo en ȳ = 38,1; va centrado en ŷ(3,5) = 40,008. |
| Final 2015, β1 mínimo | Usa ν = 8 con n = 9; es ν = n − 2 = 7 (A = −4,546). |
| Final 2015, comparación | Hace la F previa al 5 %; el profesor la hace al 10 % y da Welch (misma decisión). |

Cuando la guía no coincide con el apunte, manda el apunte (`docs/convenciones.md`). Diferencias encontradas en la revisión completa de la guía:

| Ejercicio | Qué pasa |
|---|---|
| III‑3 b | Con r = 0 el apunte usa α (B = 0,2057) y la guía α/2 (0,2589). Por defecto se usa el apunte; la variante de la guía está en `bernoulli.intervalo(0, 10, 0.90, r0_alfa="guia")`. |
| III‑16 b | Con la aproximación Normal la guía da CR: r ≥ 229, pero calcula la potencia (0,5443) con rc = 228. Con rc = 229 la potencia es 0,5159. |
| III‑18 (`xfail`) | La guía informa el plan 1.585/73, pero 1.561/72 y 1.562/72 también cumplen α y β con menos unidades. El apunte no define el criterio de "solución óptima", y ningún criterio probado reproduce los 10 planes de la guía a la vez; `plan_exacto` acierta 9 de 10. |
| IV‑5 b | Errata de la guía: informa como 1 − β el valor de β (0,1972). La potencia es 0,8028 (fórmula del apunte, p. 54), coherente con n = 174 del punto c. |
| VII‑13 e | Errata de la guía: da como límite el valor de b1 (−0,2937). El intervalo es b1 ± e = [−0,3708; −0,2168]. |
| VIII‑2 b | La guía calcula R² ajustado con (n − 1)/(n − k) (0,8957). El apunte (p. 119), igual que la tabla del VIII‑1, usa (n − 1)/(n − p): 0,8808. |
| V‑6 | La tabla del PDF está desalineada: la solución de la guía (x̄A = 1,53) usa las frecuencias corridas un renglón. |

Hay diferencias menores en la 3.ª o 4.ª cifra que vienen de redondeos intermedios de la guía (por ejemplo I‑20, I‑27 y VI‑20).

## Convenciones del apunte que aplica el código

Ver `docs/convenciones.md`.
