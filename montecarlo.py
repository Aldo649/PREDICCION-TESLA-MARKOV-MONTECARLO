"""Simulación Monte Carlo de un día hacia adelante con la cadena de Markov."""

from dataclasses import dataclass

from .markov import ModeloMarkov
from .rng import GeneradorLCG


def muestrear_estado(probs: list[float], generador: GeneradorLCG) -> int:
    """Método de la ruleta (CDF acumulada): devuelve j tal que
    F(j-1) <= u < F(j), con u ~ U(0,1) generado por el LCG propio."""
    u = generador.uniforme()
    acum = 0.0
    for j, p in enumerate(probs):
        acum += p
        if u < acum:
            return j
    return len(probs) - 1  # protección contra redondeo


@dataclass
class ResultadoMC:
    estado_actual: int
    estado_pred: int
    precio_actual: float
    precio_pred: float
    dist_estados: list[float]
    conteo_estados: list[int]
    precios_sim: list[float]


def monte_carlo_markov(modelo: ModeloMarkov, cierres: list[float], rendimientos: list[float],
                       generador: GeneradorLCG, n_sim: int) -> ResultadoMC:
    """Ejecuta n_sim simulaciones del día siguiente.

    a) Estado actual = estado del último rendimiento de entrenamiento.
    b) Se muestrea el estado siguiente con la fila correspondiente de P.
    c) Precio simulado: P(t+1) = P(t) * (1 + rendimiento medio del estado).
    d) Predicción = promedio de los precios simulados; estado = moda.
    """
    precio_actual = cierres[-1]
    estado_actual = modelo.clasificar(rendimientos[-1])
    probs = modelo.matriz[estado_actual]

    conteo = [0, 0, 0]
    precios = []
    for _ in range(n_sim):
        sig = muestrear_estado(probs, generador)
        conteo[sig] += 1
        precios.append(precio_actual * (1 + modelo.rend_medio[sig]))

    return ResultadoMC(
        estado_actual=estado_actual,
        estado_pred=conteo.index(max(conteo)),
        precio_actual=precio_actual,
        precio_pred=sum(precios) / len(precios),
        dist_estados=[c / n_sim for c in conteo],
        conteo_estados=conteo,
        precios_sim=precios,
    )


def error_porcentual(real: float, predicho: float) -> float:
    """Error porcentual absoluto: |real - predicho| / |real| * 100."""
    return abs(real - predicho) / abs(real) * 100
