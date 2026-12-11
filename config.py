"""Parámetros del proyecto. Cambiar aquí si se quiere otro activo o periodo."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
CARPETA_DATOS = RAIZ / "data"
CARPETA_SALIDA = RAIZ / "salida"
CARPETA_FIGURAS = CARPETA_SALIDA / "figuras"

# Símbolo bursátil de Tesla, Inc. en Yahoo Finance (NASDAQ)
TICKER = "TSLA"
NOMBRE_ACTIVO = "Tesla, Inc. (TSLA)"

# Fecha inicial de descarga (la misma que en la versión del IPC)
FECHA_INICIO = "2021-01-01"

# Archivo donde se guardan los datos descargados (fuente de datos del repositorio)
ARCHIVO_DATOS = CARPETA_DATOS / f"{TICKER}.csv"

# Número de simulaciones Monte Carlo
N_SIMULACIONES = 10_000

# Semilla del generador LCG propio
SEMILLA = 987654321

# Columnas numéricas que entrega Yahoo Finance
COLUMNAS_NUMERICAS = ["Open", "High", "Low", "Close", "Adj Close", "Volume"]

# Estados de la cadena de Markov
NOMBRES_ESTADOS = {0: "Bajista", 1: "Neutral", 2: "Alcista"}
