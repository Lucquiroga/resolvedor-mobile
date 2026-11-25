# Convenciones del apunte aplicadas en el código

- **Ensayos a priori**: se calcula el valor crítico del estimador (x̄c, Sc, rc, jc, dc, b1c) y se compara. El p‑value y el estadístico pivotal no se usan como método. Excepción: Chi‑Cuadrado y la validación de regresión, que usan χ²c, tc y Fc.
- La conclusión sin rechazo es "no se rechaza H0 (no hay pruebas suficientes)", nunca "se acepta".
- **Criterio** (Temas I–III): control o recepción → optimista; inversión o cambio → pesimista. En los Temas IV y V, lo que se quiere probar va en H1. El parámetro `criterio` solo agrega la explicación; el `caso` lo elegís vos.
- **"A la luz de los datos"**: unilateral en el sentido que muestran los datos.
- **Tamaños de muestra** siempre al entero superior. Con población finita: n∞ arriba, después n = N·n∞/(N + n∞) y otra vez arriba (I‑34 d).
- **Iteraciones con t**: desde n = 100 hasta que n se repite.
- **García**: ν = (2/9)(a + √(a² + 1))²; n = ν + 1 arriba.
  - Estimación: a = Z(1−α/2)(∛R + 1)/(2(∛R − 1)).
  - Ensayo de σ²: a = (Z(1−α) + Z(1−β)·∛R)/(2(∛R − 1)).
  - Poisson, caso I (apunte, p. 46): a = (Z(1−β) + Z(1−α)·∛R)/(2(∛R − 1)); ν = 2rc.
  - Poisson, caso II (apunte, p. 47): a = (Z(1−α) + Z(1−β)·∛R)/(2(∛R − 1)); ν = 2rc + 2.
  - Redondeo (según la guía): rc = ⌊ν/2⌋ en el caso I y ⌈(ν−2)/2⌉ en el caso II; con ese ν se calcula n y se informa el rc crítico para ese n.
- **Bernoulli**: estimación y ensayo con la Binomial exacta. La aproximación Normal solo para n, con n − 1: n = (Z/e)²·p̂(1−p̂) + 1. Mermoz: n0 = 0,23(1−p)²/p³ para p ≤ 0,5.
- **F previa** antes de comparar medias: α = 10 %, S mayor en el numerador. Si no rechaza → amalgamado; si rechaza → Welch, con ν al entero inferior.
- **Porcentajes**: δ* = μ1 − h·μ2; para varianzas, φ0 ≠ 1.
- **Regresión**: existencia con |tc| > t(1−α; n−2) (fractil 1−α) y |r| ≥ 0,7. r² mínimo: 0,4 social, 0,6 econometría, 0,8 procesos físicos/industriales, 0,9 cualquier campo. ρ con Fisher Z; ρ² con el cuadrado de los límites.
- **Múltiple**: DET > 0,1 y Cp/p < 5 descartan; Cp = SCRᵢ/S²(completo) − (n − 2pᵢ); decide la t individual; R²xi = 1 − (1 − R²)/(1 − rᵢ²).
- **Chi‑Cuadrado**: Fe ≥ 5 (se amalgama con la clase vecina), n ≥ 60, ν = k − 1 − p. Si χ²c < χ²(α; ν), se duda de los datos. En los ajustes a modelos continuos se agregan las clases de las colas ("≤ extremo inferior" y "> extremo superior") con Fo = 0; si su Fe es chica se amalgaman, que equivale a abrir la primera y la última clase (apunte, VI‑14).
