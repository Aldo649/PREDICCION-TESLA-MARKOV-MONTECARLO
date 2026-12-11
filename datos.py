"""Descarga, limpieza y separación de los datos de Tesla."""

from pathlib import Path

import pandas as pd

from .config import COLUMNAS_NUMERICAS


def descargar_datos(ticker: str, inicio: str, fin: str | None, destino: Path) -> pd.DataFrame:
    """Descarga el histórico diario desde Yahoo Finance y lo guarda en CSV.

    Se importa yfinance aquí dentro para que el resto del proyecto (y las
    pruebas) funcionen aunque no haya conexión a internet.
    """
    import yfinance as yf

    print(f"Descargando datos de {ticker} desde Yahoo Finance...")
    datos = yf.download(
        ticker,              # símbolo bursátil
        start=inicio,        # fecha inicial
        end=fin,             # fecha final (None = hasta hoy)
        auto_adjust=False,   # conserva Close y Adj Close por separado
        progress=False,      # oculta la barra de progreso
    )
    if datos is None or datos.empty:
        raise RuntimeError(
            f"No se pudieron descargar datos de {ticker}. Revise su conexión a "
            "internet o use --csv con un archivo ya descargado."
        )

    # Algunas versiones de yfinance devuelven columnas MultiIndex
    # (por ejemplo ('Close', 'TSLA')); se conserva solo el primer nivel.
    if isinstance(datos.columns, pd.MultiIndex):
        datos.columns = datos.columns.get_level_values(0)

    # El índice de fechas pasa a ser una columna normal llamada Date
    datos = datos.reset_index()
    datos["Date"] = pd.to_datetime(datos["Date"]).dt.tz_localize(None)

    destino.parent.mkdir(parents=True, exist_ok=True)
    datos.to_csv(destino, index=False)
    print(f"Datos guardados en: {destino}")
    return datos


def cargar_csv(ruta: Path) -> pd.DataFrame:
    """Lee un CSV previamente descargado."""
    datos = pd.read_csv(ruta, parse_dates=["Date"])
    print(f"Datos leídos de: {ruta}")
    return datos


def limpiar_datos(datos: pd.DataFrame) -> pd.DataFrame:
    """Convierte las columnas a número y elimina filas incompletas."""
    datos = datos.copy()
    for col in COLUMNAS_NUMERICAS:
        if col in datos.columns:
            # errors="coerce": un valor no numérico se vuelve NaN
            datos[col] = pd.to_numeric(datos[col], errors="coerce")
    datos = datos.dropna(subset=["Close"]).dropna()
    return datos.sort_values("Date").reset_index(drop=True)


def ocultar_ultimo_dia(datos: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """Separa el último día (evaluación) del resto (entrenamiento)."""
    if len(datos) < 30:
        raise ValueError("Se necesitan al menos 30 días de datos.")
    ultima_fila = datos.iloc[-1]
    datos_entrena = datos.iloc[:-1].copy()
    return datos_entrena, ultima_fila
