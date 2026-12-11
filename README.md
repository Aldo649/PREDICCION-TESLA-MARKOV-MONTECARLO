# Predicción del precio de cierre de Tesla con cadena de Markov y Monte Carlo

Modelo estocástico que estima el precio de cierre de las acciones de **Tesla, Inc. (TSLA)** para el último día de negociación disponible, sin haberlo visto. Clasifica cada día del histórico en uno de tres estados (*Bajista*, *Neutral* o *Alcista*), estima con esa secuencia una **cadena de Markov** y simula 10,000 escenarios del día siguiente con **Monte Carlo**, usando un **generador de números pseudoaleatorios propio** (congruencial lineal) cuya calidad se verifica con pruebas estadísticas. Al final compara la predicción con el valor real que se había ocultado.

Es la adaptación a Tesla del modelo construido originalmente con el Índice de Precios y Cotizaciones (IPC) de la Bolsa Mexicana de Valores.

El fundamento teórico completo está en [`docs/documento_teorico.pdf`](docs/documento_teorico.pdf) (fuente: [`docs/documento_teorico.md`](docs/documento_teorico.md)).

## Objetivo

Construir y evaluar un modelo de predicción a un día basado en procesos estocásticos que (1) describa la dinámica de los rendimientos de Tesla mediante probabilidades de transición entre estados del mercado, (2) genere sus propios números aleatorios y demuestre que son adecuados, y (3) mida su desempeño contra un dato real no utilizado en la estimación.

## Contenido del repositorio

```
prediccion-tesla-markov-montecarlo/
├── README.md                   ← este archivo
├── main.py                     ← archivo ejecutable: corre todo el modelo
├── requirements.txt            ← librerías y versiones
├── data/
│   ├── LEEME.md                ← descripción de la fuente de datos
│   └── TSLA.csv                ← se genera en la primera ejecución
├── docs/
│   ├── documento_teorico.md    ← documento teórico (fuente)
│   └── documento_teorico.pdf   ← documento teórico (PDF)
├── src/markov_tesla/
│   ├── config.py               ← parámetros: ticker, fechas, semilla, simulaciones
│   ├── datos.py                ← descarga, limpieza y día oculto
│   ├── rng.py                  ← generador congruencial lineal (LCG)
│   ├── pruebas_rng.py          ← chi-cuadrada, Kolmogorov-Smirnov, autocorrelación
│   ├── markov.py               ← estados, matriz de transición, distribución estacionaria
│   ├── montecarlo.py           ← método de la ruleta y simulación
│   ├── graficas.py             ← figuras
│   └── reporte.py              ← reporte en terminal y en Markdown
├── tests/test_modelo.py        ← 14 pruebas automáticas (sin internet)
└── salida/                     ← reporte_resultados.md y figuras/ (se generan al ejecutar)
```

## Requisitos del entorno

| Componente | Versión mínima | Para qué se usa |
|---|---|---|
| Python | 3.10 | Lenguaje (probado con 3.12) |
| yfinance | 0.2.54 | Descargar el histórico de Tesla desde Yahoo Finance |
| pandas | 2.0 | Tablas de datos |
| numpy | 1.24 | Cálculo numérico y percentiles |
| matplotlib | 3.7 | Gráficas |
| scipy | 1.10 | Distribución chi-cuadrada y prueba KS |
| Conexión a internet | — | Solo la primera vez (o con `--descargar`) |
| Pandoc + XeLaTeX | opcional | Solo para regenerar el PDF |

## Instrucciones de ejecución paso a paso

**1. Verificar Python.**

```bash
python --version
```

Debe mostrar 3.10 o mayor (en macOS/Linux puede ser `python3`). Si no lo tiene, instálelo desde <https://www.python.org/downloads/> marcando **"Add Python to PATH"** en Windows.

**2. Descargar el repositorio.**

```bash
git clone https://github.com/<su-usuario>/prediccion-tesla-markov-montecarlo.git
cd prediccion-tesla-markov-montecarlo
```

**3. Crear y activar un entorno virtual** (recomendado, evita choques de versiones):

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate
```

**4. Instalar las librerías.**

```bash
pip install -r requirements.txt
```

**5. Ejecutar el modelo.**

```bash
python main.py
```

La primera vez descarga los datos de Tesla y los guarda en `data/TSLA.csv`; las siguientes reutiliza ese archivo, así que el resultado no cambia entre ejecuciones. El programa imprime las pruebas del generador, la matriz de transición, la predicción y el error, y guarda:

* `salida/reporte_resultados.md`: todos los números de la ejecución en tablas, con las figuras.
* `salida/figuras/`: 7 gráficas (precio histórico, matriz de transición, distribución simulada, serie de estados, histograma, pares consecutivos y autocorrelación del generador).

Opciones:

```bash
python main.py --descargar              # vuelve a descargar los datos (hasta hoy)
python main.py --descargar --fin 2026-12-01   # descarga hasta una fecha fija
python main.py --n-sim 50000            # cambia el número de simulaciones
python main.py --mostrar                # además abre las gráficas en pantalla
python main.py --csv otro_archivo.csv   # usa otro CSV con columnas Date y Close
```

**6. Correr las pruebas automáticas** (no necesitan internet):

```bash
python -m unittest discover -s tests -v
```

Deben pasar las 14 pruebas (`OK`).

**7. (Opcional) Regenerar el PDF del documento teórico.**

```bash
cd docs
pandoc documento_teorico.md -o documento_teorico.pdf --pdf-engine=xelatex
```

## Cambios respecto a la versión del IPC

| Versión IPC | Esta versión |
|---|---|
| Símbolo `^MXX` | Símbolo `TSLA` (se cambia en `config.py`) |
| Un solo cuaderno con variables globales | Módulos separados; el LCG es una clase con su propio estado |
| `plt.show()` detiene la ejecución en cada gráfica | Las gráficas se guardan sin abrir ventanas (salvo `--mostrar`) |
| Descarga en cada ejecución | El CSV se guarda en `data/` y se reutiliza (reproducible) |
| — | Distribución estacionaria de la cadena y bandas de confianza en la autocorrelación |
| — | Reporte automático en Markdown y 14 pruebas unitarias |

La lógica del modelo (estados por percentiles 33 y 67, matriz de transición, rendimiento medio por estado, método de la ruleta, 10,000 simulaciones, semilla 987654321) es la misma.

## Solución de problemas

| Mensaje | Solución |
|---|---|
| `No se pudieron descargar datos de TSLA` | Revise la conexión a internet. Si Yahoo limita las descargas, espere unos minutos y ejecute de nuevo. |
| `ModuleNotFoundError: No module named 'yfinance'` | Active el entorno virtual y repita el paso 4. |
| `'python' no se reconoce como un comando` | Reinstale Python con *Add Python to PATH* o use `py main.py`. |
| Los resultados cambian de un día a otro | Se volvió a descargar el CSV. Use el `data/TSLA.csv` guardado o fije `--fin`. |

## Aviso

Proyecto académico. No constituye recomendación de inversión.
