# estad — Resolvedor de Estadística Aplicada (apunte de Dopazo)

Resuelve los ejercicios de la Guía de Problemas 2026 con las fórmulas y convenciones del apunte del Ing. Sergio Dopazo. Cada resultado trae los pasos redactados como en la guía: H0 y criterio, valor crítico, condición de rechazo (CR), regla de decisión (RD) y conclusión.

## Instalación

Necesitás Python 3.10 o más nuevo.

```bash
pip install -r requirements.txt
```

## Uso

**Modo interactivo** (te pregunta tema, cálculo y datos):

```bash
python -m estad
```

- Los números pueden ir con coma o punto (`0,05` o `0.05`).
- Las listas se escriben separadas por espacios: `3,8 3,74 3,98`.
- Las tablas se escriben con filas separadas por `;`: `10 22; 20 12`.
- Enter deja el valor por defecto o lo saltea (por ejemplo, `sigma` vacío = σ desconocido).
- `caso` es `I` (H0 con ≤, cola derecha), `II` (H0 con ≥, cola izquierda) o `III` (bilateral).
- `conf` acepta `0.95` o `95`.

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
| `bernoulli` | III | `intervalo` exacto, `elegir_aproximacion` (Mermoz), `n_estimar`, `n_relacion` (por relación entre límites, Normal o Poisson), `ensayo` exacto (rc, β), `alfa_posteriori`, `plan_exacto` (solución óptima de la guía por defecto), `n_normal`, `n_poisson`, `aql_ltpd` |
| `comp_varianzas` | IV | `intervalo`, `ensayo` (con φ0 ≠ 1 para porcentajes), `prueba_F_previa`, `n_alfa_beta`, `n_relacion` |
| `comp_medias` | V | `comparar` (F previa automática → amalgamado o Welch; σ conocidos; porcentual con `h`), `apareadas`, `h_minimo`, `n_para_error` |
| `chi2` | VI | `contingencia` (independencia/consistencia), `bondad_ajuste` (amalgama Fe < 5), `ajuste_poisson`, `ajuste_continuo` (Normal, log-normal, exponencial, Gamma, Pareto, Gumbel, Weibull, uniforme; parámetros por momentos del Apéndice A) |
| `regresion` | VII y VIII | `Simple` (datos o sumas; lineal, doble log, log-lineal, lineal-log): `ajuste`, `ic_rho`, `ic_b1`, `ensayo_b1`, `intervalo_y`; `por_origen`, `comparar_modelos`, `multiple` (exploratorio + confirmatorio + R² parciales) |

## Tests

```bash
python -m pytest -q
```

Resultado actual: **47 pasan y 5 figuran como `xfail`**. Los `xfail` son casos donde la respuesta de la guía no sale con las fórmulas del apunte. Quedan pendientes de confirmar con los apuntes de clase:

| Test | Qué falta confirmar |
|---|---|
| III‑11 c | La guía da 855 usando ν sin redondear; con rc = ν/2 redondeado arriba da 863. ¿Cómo se redondea rc en la aproximación de Poisson? |
| III‑18 | `plan_exacto` usa el criterio de la guía: entre los (n, rc) que cumplen, el que deja α y β reales más cerca de los pedidos (\|α real − α\| + \|β real − β\| mínimo). Reproduce 9 planes de la guía, pero en el III‑18 da 1.562/72 y la guía informa 1.585/73. |
| III‑22 a | Con la fórmula de "a" del apunte para Poisson no salen 325/10. ¿Qué fórmula de "a" y qué redondeo de rc corresponden? (`n_poisson(..., variante="varianza")` usa la otra.) |
| IV‑5 b | La guía dice 1 − β = 0,1972; con la fórmula del apunte la potencia da 0,8028 y el punto c (n = 174) solo coincide con 0,8028. Con la fórmula invertida sale 0,1972, pero entonces el IV‑4 b deja de coincidir (0,8221 en vez de 0,1779). |
| VII‑13 e | La guía da como límite superior del IC de β1 el valor −0,2937 (b1); con la fórmula del apunte es −0,2168. |

Además, III‑3 b: con r = 0 el apunte usa α (B = 0,2057) y la guía α/2 (0,2589). Las dos están implementadas: `bernoulli.intervalo(0, 10, 0.90, r0_alfa="guia")`.

## Convenciones del apunte que aplica el código

Ver `docs/convenciones.md`.
