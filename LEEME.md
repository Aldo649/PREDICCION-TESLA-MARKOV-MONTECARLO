# Fuente de datos

`TSLA.csv` contiene el histórico diario de Tesla, Inc. (símbolo `TSLA`, NASDAQ) descargado de Yahoo Finance con la librería `yfinance`, desde el 1 de enero de 2021.

Columnas: `Date`, `Adj Close`, `Close`, `High`, `Low`, `Open`, `Volume`. Los precios están en dólares estadounidenses y ya vienen ajustados por el *split* 3 a 1 de agosto de 2022. Tesla no paga dividendos, así que `Close` y `Adj Close` coinciden.

El archivo se crea automáticamente la primera vez que se ejecuta `python main.py`. Para que los resultados del repositorio sean reproducibles, súbalo a GitHub junto con el código: las siguientes ejecuciones lo reutilizan en lugar de volver a descargar (Yahoo agrega un día nuevo cada jornada y eso cambiaría los resultados). Para actualizarlo use `python main.py --descargar`.
