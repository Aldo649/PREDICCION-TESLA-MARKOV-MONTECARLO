---
title: "Predicción del precio de cierre de Tesla mediante cadenas de Markov y simulación Monte Carlo"
subtitle: "Documento teórico: justificación, objetivos, fundamento matemático y metodología"
author: "Nombre del estudiante"
date: "Diciembre de 2026"
lang: es
geometry: margin=2.5cm
fontsize: 11pt
mainfont: DejaVu Serif
monofont: DejaVu Sans Mono
linestretch: 1.2
toc: true
numbersections: true
colorlinks: true
header-includes:
  - \usepackage{amsmath}
  - \usepackage{amssymb}
---

\newpage

# Resumen

Se presenta un modelo estocástico para predecir, con un día de anticipación, el precio de cierre de la acción de Tesla, Inc. (TSLA). Los rendimientos diarios observados desde enero de 2021 se discretizan en tres estados (*Bajista*, *Neutral* y *Alcista*) mediante los percentiles 33 y 67 de su distribución empírica. Con la secuencia de estados se estima por máxima verosimilitud la matriz de transición de una cadena de Markov homogénea de primer orden. El día siguiente se simula 10,000 veces por el método de Monte Carlo, muestreando el estado futuro con la transformada inversa discreta (método de la ruleta) y números pseudoaleatorios producidos por un generador congruencial lineal propio, cuya calidad se valida con pruebas de bondad de ajuste (chi-cuadrada y Kolmogorov-Smirnov) y de independencia (autocorrelación). La predicción se contrasta con el último día de negociación, que se oculta durante la estimación. El documento justifica el problema, define los objetivos, desarrolla el fundamento matemático y estadístico de cada componente, describe la metodología paso a paso y discute las limitaciones del enfoque.

**Palabras clave:** cadenas de Markov, simulación Monte Carlo, generador congruencial lineal, máxima verosimilitud, pruebas de aleatoriedad, Tesla, series financieras.

# Introducción y contexto

Tesla, Inc. es un fabricante estadounidense de vehículos eléctricos y sistemas de almacenamiento de energía que cotiza en el NASDAQ con el símbolo TSLA. Es una de las acciones más negociadas y más volátiles entre las empresas de gran capitalización: su precio reacciona con fuerza a reportes trimestrales de entregas, anuncios de su director general, cambios regulatorios y expectativas sobre conducción autónoma. Esa volatilidad la convierte en un caso de estudio exigente para cualquier modelo de predicción y en un buen contraste con un índice diversificado como el IPC mexicano, sobre el que se construyó la primera versión de este modelo.

Los datos se obtienen de Yahoo Finance mediante la librería `yfinance`. Los precios históricos que entrega ya están ajustados por el *split* de 3 a 1 de agosto de 2022, de modo que la serie es comparable a lo largo de todo el periodo; como Tesla no paga dividendos, el precio de cierre y el cierre ajustado coinciden.

# El porqué: planteamiento del problema

## Problemática

La evolución de un precio bursátil depende de una gran cantidad de factores que no pueden observarse ni modelarse de forma determinista. Bajo la hipótesis de mercados eficientes en su forma débil (Fama, 1970), los precios pasados no deberían contener información útil para predecir los rendimientos futuros, y el precio seguiría aproximadamente una caminata aleatoria. Sin embargo, la evidencia empírica muestra regularidades de corto plazo, como el agrupamiento de la volatilidad: a los días de movimientos grandes tienden a seguir días de movimientos grandes.

Ante esta incertidumbre, un enfoque determinista (una fórmula que diga "mañana el precio será $x$") es inadecuado. Lo que sí puede hacerse es describir la incertidumbre: asignar probabilidades a los escenarios posibles y derivar de ellas un valor esperado. Eso exige tres herramientas: un modelo probabilístico de cómo cambia el mercado de un día a otro, un mecanismo para simular escenarios de ese modelo y una fuente de aleatoriedad confiable para la simulación.

## Justificación del enfoque

**¿Por qué una cadena de Markov?** Porque es el modelo estocástico más sencillo que incorpora dependencia temporal: el estado de mañana depende del de hoy. Si los rendimientos fueran independientes, todas las filas de la matriz de transición serían iguales; si no lo son, la matriz lo revela. Así, el modelo no solo predice, sino que permite contrastar empíricamente la hipótesis de independencia.

**¿Por qué discretizar en tres estados?** Porque reduce el problema continuo a uno categórico interpretable ("¿mañana sube, baja o se queda igual?") y permite estimar las probabilidades con suficientes observaciones por celda. Usar los percentiles 33 y 67 garantiza que los tres estados tengan aproximadamente la misma frecuencia, con lo que ninguna fila de la matriz se estima con pocos datos.

**¿Por qué Monte Carlo?** Porque convierte un modelo probabilístico en una distribución de resultados mediante la repetición de experimentos aleatorios, y escala a problemas donde el cálculo analítico es impráctico (por ejemplo, horizontes de varios días con trayectorias dependientes).

**¿Por qué un generador propio?** Porque toda simulación es tan confiable como sus números aleatorios. Implementar el generador y someterlo a pruebas estadísticas hace explícito un supuesto que, al usar una librería, suele pasar inadvertido.

# El para qué: objetivos e impacto

## Objetivo general

Estimar el precio de cierre de Tesla para el último día de negociación disponible mediante una cadena de Markov de tres estados y simulación Monte Carlo con un generador pseudoaleatorio propio, y evaluar la predicción contra el valor real.

## Objetivos específicos

1. Obtener, limpiar y documentar el histórico diario de Tesla desde enero de 2021, reservando el último día como dato de evaluación.
2. Implementar un generador congruencial lineal y verificar su uniformidad e independencia con pruebas formales.
3. Definir los estados del mercado a partir de los percentiles empíricos de los rendimientos.
4. Estimar la matriz de transición y su distribución estacionaria.
5. Simular el día siguiente con Monte Carlo y obtener la distribución del estado futuro y el precio esperado.
6. Medir el acierto del estado y el error porcentual del precio.

## Impacto

En lo académico, el proyecto integra probabilidad, procesos estocásticos, estadística inferencial y programación en un caso real y reproducible. En lo práctico, la matriz de transición resume de forma interpretable el comportamiento de corto plazo de una acción de alta volatilidad, y el marco es extensible a otros activos cambiando un solo parámetro. Además, la comparación con el modelo del IPC permite discutir cómo cambia la dinámica entre un índice diversificado y una acción individual.

# El cómo: fundamento teórico

## Rendimientos

Sea $P_t$ el precio de cierre del día $t$. El rendimiento simple diario es

$$r_t = \frac{P_t - P_{t-1}}{P_{t-1}}, \qquad t = 1, \dots, T.$$

Se trabaja con rendimientos, y no con precios, porque son adimensionales, comparables a lo largo del tiempo y aproximadamente estacionarios, mientras que el precio de Tesla tiene una tendencia y un nivel que varían por órdenes de magnitud.

## Discretización en estados

Sean $q_{0.33}$ y $q_{0.67}$ los percentiles empíricos 33 y 67 de $\{r_1, \dots, r_T\}$. Se define la función de clasificación

$$S(r) = \begin{cases} 0 \ (\text{Bajista}) & r < q_{0.33} \\ 1 \ (\text{Neutral}) & q_{0.33} \le r \le q_{0.67} \\ 2 \ (\text{Alcista}) & r > q_{0.67} \end{cases}$$

y la secuencia de estados $X_t = S(r_t)$. Por construcción, cada estado contiene alrededor de un tercio de los días. Los umbrales se calculan solo con los datos de entrenamiento, por lo que el día oculto no influye en ellos.

## Cadenas de Markov

Un proceso $\{X_t\}$ con espacio de estados finito $E = \{0, 1, 2\}$ es una **cadena de Markov** de primer orden si cumple la propiedad de Markov:

$$\Pr(X_{t+1} = j \mid X_t = i, X_{t-1} = i_{t-1}, \dots, X_0 = i_0) = \Pr(X_{t+1} = j \mid X_t = i).$$

Es decir, dado el presente, el futuro no depende del pasado. Si además esa probabilidad no depende de $t$, la cadena es **homogénea** y queda descrita por la matriz de transición $P = (p_{ij})$, con $p_{ij} = \Pr(X_{t+1} = j \mid X_t = i)$, que es estocástica: $p_{ij} \ge 0$ y $\sum_j p_{ij} = 1$ para cada $i$.

Por la ecuación de Chapman-Kolmogorov, las probabilidades a $n$ pasos son las entradas de $P^n$:

$$p_{ij}^{(n)} = \sum_{k \in E} p_{ik}^{(m)}\, p_{kj}^{(n-m)}, \qquad P^{(n)} = P^n .$$

## Estimación por máxima verosimilitud

Sea $n_{ij}$ el número de veces que el estado $i$ fue seguido por el estado $j$, y $n_i = \sum_j n_{ij}$. Dada la secuencia observada, la verosimilitud es

$$L(P) = \Pr(X_1) \prod_{t=1}^{T-1} p_{X_t X_{t+1}} \;\propto\; \prod_{i}\prod_{j} p_{ij}^{\,n_{ij}} .$$

Maximizar $\log L = \sum_{i,j} n_{ij} \log p_{ij}$ sujeto a $\sum_j p_{ij} = 1$ con multiplicadores de Lagrange,

$$\frac{\partial}{\partial p_{ij}}\left[\sum_{i,j} n_{ij}\log p_{ij} - \sum_i \lambda_i\Big(\sum_j p_{ij} - 1\Big)\right] = \frac{n_{ij}}{p_{ij}} - \lambda_i = 0 \;\Rightarrow\; p_{ij} = \frac{n_{ij}}{\lambda_i},$$

y la restricción da $\lambda_i = n_i$. Por lo tanto, el estimador de máxima verosimilitud es la frecuencia relativa de cada transición:

$$\hat{p}_{ij} = \frac{n_{ij}}{n_i}.$$

Esto justifica el procedimiento del código: contar transiciones y normalizar cada fila. Cada fila es una muestra multinomial, por lo que el error estándar aproximado de cada probabilidad es $\sqrt{\hat{p}_{ij}(1-\hat{p}_{ij})/n_i}$. Con aproximadamente 1,500 días de datos, cada fila tiene unas 500 observaciones y el error estándar ronda los 2 puntos porcentuales. Si un estado nunca hubiera sido origen ($n_i = 0$), el estimador no estaría definido; en ese caso el código asigna la distribución uniforme como regla de respaldo.

## Distribución estacionaria

Una distribución $\pi = (\pi_0, \pi_1, \pi_2)$ es **estacionaria** si $\pi = \pi P$ y $\sum_i \pi_i = 1$. Si la cadena es irreducible y aperiódica (lo que ocurre cuando todas las entradas de $P$ son positivas, como es de esperarse con datos reales), $\pi$ es única y $\lim_{n\to\infty} p_{ij}^{(n)} = \pi_j$ para todo $i$: describe la proporción de días que, a largo plazo, el mercado pasa en cada estado. El código la obtiene resolviendo el sistema lineal $(P^\top - I)\pi^\top = 0$ junto con la ecuación de normalización. Como los estados se definieron por tercilas, se espera $\pi \approx (1/3, 1/3, 1/3)$, lo que sirve como verificación de consistencia del modelo.

## Rendimiento representativo de cada estado

Para pasar de un estado a un precio se asocia a cada estado $j$ el rendimiento medio de los días clasificados en él:

$$\bar{r}_j = \frac{1}{|\{t : X_t = j\}|}\sum_{t : X_t = j} r_t .$$

Dado el precio actual $P_T$ y un estado simulado $j$, el precio simulado es $\tilde{P} = P_T(1 + \bar{r}_j)$.

## Generación de números pseudoaleatorios

Un **generador congruencial lineal** (Lehmer, 1951) produce la sucesión

$$X_{n+1} = (a X_n + c) \bmod m, \qquad U_n = \frac{X_n}{m} \in [0, 1),$$

con los parámetros de Knuth y *Numerical Recipes*: $a = 1\,664\,525$, $c = 1\,013\,904\,223$, $m = 2^{32}$, y semilla $X_0 = 987\,654\,321$.

**Periodo completo.** Por el teorema de Hull y Dobell (1962), un LCG con $c \ne 0$ alcanza el periodo máximo $m$ si y solo si (i) $c$ y $m$ son primos relativos, (ii) $a - 1$ es divisible entre todos los factores primos de $m$ y (iii) $a - 1$ es divisible entre 4 si $m$ lo es. Aquí $m = 2^{32}$ tiene como único factor primo el 2; $c$ es impar, así que (i) se cumple; $a - 1 = 1\,664\,524 = 4 \times 416\,131$, así que (ii) y (iii) se cumplen. El generador recorre los $2^{32} \approx 4.3 \times 10^9$ valores posibles antes de repetirse, muchos más de los 20,000 que usa el proyecto.

**Debilidades conocidas.** Con $m$ potencia de 2, los bits de menor orden tienen periodos cortos, y las $k$-tuplas de valores consecutivos caen sobre un número reducido de hiperplanos (Marsaglia, 1968). Por eso el código usa siempre $U_n = X_n / m$, que depende sobre todo de los bits altos, y por eso se grafican los pares $(U_n, U_{n+1})$ para inspeccionar visualmente esa estructura.

## Validación del generador

Se toma una muestra de $n = 10\,000$ valores con un generador "espejo" que parte de la misma semilla, de modo que las pruebas no consumen números de la simulación principal.

**Momentos.** Si $U \sim \mathcal{U}(0, 1)$, entonces $E[U] = 1/2$ y $\operatorname{Var}(U) = 1/12 \approx 0.08333$.

**Prueba chi-cuadrada.** Se divide $[0,1)$ en $k = 10$ intervalos iguales con frecuencias observadas $O_i$ y esperadas $E_i = n/k = 1\,000$. El estadístico

$$\chi^2 = \sum_{i=1}^{k}\frac{(O_i - E_i)^2}{E_i}$$

se distribuye asintóticamente como $\chi^2_{k-1}$ bajo $H_0$: los datos son uniformes. Se rechaza $H_0$ con $\alpha = 0.05$ si $\chi^2 > \chi^2_{0.95,\,9} = 16.919$.

**Prueba de Kolmogorov-Smirnov.** Compara la función de distribución empírica $F_n$ con la teórica $F(u) = u$:

$$D_n = \sup_{u \in [0,1]} |F_n(u) - u| .$$

Bajo $H_0$, $\sqrt{n}\,D_n$ converge a la distribución de Kolmogorov; se rechaza si el valor $p$ es menor que 0.05. A diferencia de la chi-cuadrada, no depende de cómo se agrupen los datos.

**Autocorrelación.** Para el rezago $h$,

$$\hat{\rho}(h) = \frac{\frac{1}{n-h}\sum_{t=1}^{n-h}(U_t - \bar{U})(U_{t+h} - \bar{U})}{\hat{\sigma}^2}.$$

Bajo independencia, $\hat{\rho}(h) \approx \mathcal{N}(0, 1/n)$, de modo que valores dentro de $\pm 1.96/\sqrt{n} = \pm 0.0196$ son compatibles con ausencia de correlación al 95 %. La gráfica de autocorrelación del proyecto dibuja estas bandas.

## Muestreo del estado siguiente: transformada inversa discreta

Para muestrear $J$ con $\Pr(J = j) = p_{ij}$ se construye la función de distribución acumulada $F(j) = \sum_{l \le j} p_{il}$ y, con $U \sim \mathcal{U}(0,1)$, se toma

$$J = \min\{\, j : U < F(j) \,\}.$$

Como $\Pr(F(j-1) \le U < F(j)) = F(j) - F(j-1) = p_{ij}$, el estado muestreado tiene exactamente la distribución deseada. Es el "método de la ruleta": cada estado ocupa en $[0,1)$ un segmento de longitud igual a su probabilidad.

## Simulación Monte Carlo

Sean $\tilde{P}^{(1)}, \dots, \tilde{P}^{(N)}$ los $N = 10\,000$ precios simulados. La predicción es la media muestral

$$\hat{P}_{T+1} = \frac{1}{N}\sum_{k=1}^{N}\tilde{P}^{(k)}.$$

Por la ley de los grandes números, $\hat{P}_{T+1}$ converge al valor esperado del modelo,

$$E[\tilde{P}] = P_T\left(1 + \sum_{j=0}^{2} p_{X_T j}\,\bar{r}_j\right),$$

y por el teorema central del límite su error de simulación es aproximadamente $\sigma_{\tilde{P}}/\sqrt{N}$: con 10,000 simulaciones el error de Monte Carlo es del orden del 1 % de la dispersión de los precios simulados. La frecuencia relativa de cada estado en las simulaciones estima la fila $p_{X_T\cdot}$ de la matriz, y el **estado predicho** es el de mayor frecuencia (la moda).

Es importante señalar, por rigor, que en un horizonte de un día $E[\tilde{P}]$ puede calcularse de forma exacta con la fórmula anterior; la simulación lo aproxima y sirve para ilustrar el método. Su verdadero valor aparece al extender el horizonte a varios días, donde el número de trayectorias posibles crece como $3^h$ y la simulación se vuelve la vía práctica.

## Métricas de evaluación

Con $P^{\text{real}}$ el cierre del día oculto:

$$\text{Error porcentual} = \frac{|P^{\text{real}} - \hat{P}_{T+1}|}{|P^{\text{real}}|}\times 100 .$$

El acierto del estado compara la moda simulada con $S\big((P^{\text{real}} - P_T)/P_T\big)$, clasificado con los mismos umbrales de entrenamiento. Una sola predicción no permite concluir sobre la capacidad del modelo; para ello haría falta repetir el procedimiento en muchos días (validación rodante), como se discute en las limitaciones.

# Metodología paso a paso

1. **Descarga** (`datos.py`). Se obtiene el histórico diario de TSLA desde el 1 de enero de 2021 con `yfinance` (precios sin autoajuste). Si las columnas llegan como `MultiIndex`, se conserva el primer nivel. Los datos se guardan en `data/TSLA.csv`, que es la fuente de datos del repositorio y permite reproducir los resultados sin volver a descargar.
2. **Limpieza.** Las columnas de precio y volumen se convierten a número (los valores inválidos pasan a `NaN`), se eliminan filas incompletas y se ordena por fecha.
3. **Separación entrenamiento–prueba.** El último día se reserva como dato de evaluación; todo lo demás constituye el conjunto de entrenamiento.
4. **Generador y su validación** (`rng.py`, `pruebas_rng.py`). Se crean dos instancias del LCG con la misma semilla: una para la simulación y una espejo para las pruebas. Con 10,000 valores se calculan media y varianza, chi-cuadrada, Kolmogorov-Smirnov, la gráfica de pares consecutivos y la autocorrelación hasta el rezago 20.
5. **Rendimientos y estados** (`markov.py`). Se calculan los rendimientos simples, los percentiles 33 y 67 y la secuencia de estados.
6. **Matriz de transición.** Se cuentan las transiciones $n_{ij}$, se normaliza cada fila ($\hat{p}_{ij} = n_{ij}/n_i$), se calculan los rendimientos medios por estado y la distribución estacionaria.
7. **Monte Carlo** (`montecarlo.py`). A partir del estado del último día de entrenamiento se ejecutan 10,000 simulaciones con el método de la ruleta; se registran la frecuencia de cada estado y el precio simulado.
8. **Evaluación.** Se comparan el estado predicho y el precio promedio simulado con los valores reales del día oculto y se calcula el error porcentual.
9. **Reporte** (`graficas.py`, `reporte.py`). Se generan siete figuras y el archivo `salida/reporte_resultados.md` con todos los resultados numéricos de la ejecución.
10. **Verificación** (`tests/`). Catorce pruebas unitarias comprueban el LCG (valor conocido, rango, reproducibilidad), que las filas de $P$ sumen 1, que el conteo de transiciones sea correcto, que $\pi P = \pi$, que la frecuencia simulada converja a la fila teórica y que la descarga maneje columnas `MultiIndex`.

# Resultados

## Validación del generador

Las pruebas del generador no dependen de los datos de mercado, sino solo de la semilla, por lo que sus resultados son fijos:

| Prueba | Valor obtenido | Referencia | Conclusión |
|---|---|---|---|
| Media | 0.50090 | 0.5 | Consistente |
| Varianza | 0.08278 | 0.08333 | Consistente |
| Chi-cuadrada (9 g.l.) | 5.0400 | Valor crítico 16.919 | No se rechaza uniformidad |
| Kolmogorov-Smirnov | $D = 0.00645$, $p = 0.797$ | $\alpha = 0.05$ | No se rechaza uniformidad |
| Autocorrelación, rezagos 1 a 5 | 0.0004, 0.0105, 0.0157, $-0.0055$, $-0.0077$ | Banda $\pm 0.0196$ | Compatibles con independencia |

El generador supera todas las pruebas, por lo que es adecuado para la simulación.

## Resultados del modelo para Tesla

Los umbrales, la matriz de transición, la distribución estacionaria, la predicción y el error dependen del periodo descargado, ya que cada día de negociación agrega una observación. Por eso el programa los escribe automáticamente en `salida/reporte_resultados.md` en cada ejecución, junto con las figuras, y quedan fijos mientras se conserve el archivo `data/TSLA.csv`.

Como referencia, la versión del modelo aplicada al IPC mexicano, evaluada el 12 de junio de 2026, obtuvo umbrales de $-0.358\,\%$ y $0.433\,\%$, predijo el estado *Bajista* cuando el real fue *Alcista* y registró un error porcentual de 1.43 % en el precio. Al ser Tesla mucho más volátil que un índice diversificado, se espera que sus umbrales y rendimientos medios por estado sean varias veces mayores en valor absoluto, y que el error porcentual de un día también lo sea.

# Limitaciones

1. **Pérdida de información por discretización.** Tres estados no distinguen un día de $+0.5\,\%$ de uno de $+10\,\%$ si ambos son alcistas; el rendimiento medio por estado suaviza los extremos, que en Tesla son frecuentes.
2. **Memoria de un solo paso y homogeneidad.** El modelo supone que solo importa el día anterior y que las probabilidades son constantes desde 2021. Los cambios de régimen (euforia de 2021, caída de 2022) violan la homogeneidad.
3. **Predicción concentrada en la media.** Como solo hay tres precios simulados posibles, el promedio de Monte Carlo queda cerca del precio actual y el modelo no anticipa movimientos grandes.
4. **Evaluación con un solo día.** Un acierto o error aislado no tiene significancia estadística.
5. **Generador no criptográfico.** El LCG es adecuado para simulación, pero sus propiedades de retícula lo hacen inapropiado para aplicaciones de seguridad.

# Trabajo futuro

Validación rodante sobre los últimos 250 días para estimar la tasa de acierto y el error porcentual medio; prueba de independencia de la matriz (chi-cuadrada de Anderson y Goodman, 1957) para contrastar si $P$ difiere de una matriz con filas iguales; más estados o cadenas de orden superior; muestreo de rendimientos reales dentro de cada estado (*bootstrap*) en lugar de su media, para obtener una distribución continua de precios e intervalos de predicción; y horizontes de varios días con trayectorias simuladas.

# Conclusiones

El proyecto integra en un flujo reproducible la estimación de una cadena de Markov por máxima verosimilitud, la generación y validación de números pseudoaleatorios y la simulación Monte Carlo, aplicados a una acción de alta volatilidad. El generador congruencial con parámetros de Knuth cumple las condiciones de Hull-Dobell y supera las pruebas de uniformidad e independencia. La matriz de transición permite contrastar empíricamente si los rendimientos de Tesla tienen dependencia de corto plazo, y el contraste con el día oculto ofrece una evaluación honesta, aunque limitada, de su capacidad predictiva. La estructura modular facilita aplicar el mismo análisis a cualquier otro activo cambiando un solo parámetro.

# Referencias

* Anderson, T. W., y Goodman, L. A. (1957). Statistical inference about Markov chains. *The Annals of Mathematical Statistics, 28*(1), 89–110.
* Fama, E. F. (1970). Efficient capital markets: A review of theory and empirical work. *The Journal of Finance, 25*(2), 383–417.
* Glasserman, P. (2003). *Monte Carlo Methods in Financial Engineering*. Springer.
* Hull, T. E., y Dobell, A. R. (1962). Random number generators. *SIAM Review, 4*(3), 230–254.
* Knuth, D. E. (1997). *The Art of Computer Programming, Vol. 2: Seminumerical Algorithms* (3.ª ed.). Addison-Wesley.
* Law, A. M. (2015). *Simulation Modeling and Analysis* (5.ª ed.). McGraw-Hill.
* Marsaglia, G. (1968). Random numbers fall mainly in the planes. *Proceedings of the National Academy of Sciences, 61*(1), 25–28.
* Norris, J. R. (1997). *Markov Chains*. Cambridge University Press.
* Press, W. H., Teukolsky, S. A., Vetterling, W. T., y Flannery, B. P. (2007). *Numerical Recipes* (3.ª ed.). Cambridge University Press.
* Ross, S. M. (2013). *Simulation* (5.ª ed.). Academic Press.
* Tsay, R. S. (2010). *Analysis of Financial Time Series* (3.ª ed.). Wiley.
