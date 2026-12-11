"""Cadena de Markov de 3 estados sobre los rendimientos diarios de Close.

Estados:
    0 = Bajista  -> rendimiento < percentil 33
    1 = Neutral  -> percentil 33 <= rendimiento <= percentil 67
    2 = Alcista  -> rendimiento > percentil 67
"""

from dataclasses import dataclass

import numpy as np


def calcular_rendimientos(cierres: list[float]) -> list[float]:
    """Rendimiento simple diario: (P_t - P_{t-1}) / P_{t-1}."""
    return [(cierres[i] - cierres[i - 1]) / cierres[i - 1] for i in range(1, len(cierres))]


@dataclass
class ModeloMarkov:
    p33: float
    p67: float
    estados: list[int]
    conteo: list[list[int]]
    matriz: list[list[float]]
    rend_medio: dict[int, float]

    def clasificar(self, r: float) -> int:
        """Convierte un rendimiento en estado (0, 1 o 2)."""
        if r < self.p33:
            return 0
        elif r <= self.p67:
            return 1
        return 2


def ajustar_modelo(rendimientos: list[float]) -> ModeloMarkov:
    """Estima umbrales, secuencia de estados, matriz de transición y
    rendimiento medio por estado a partir del histórico."""
    arr = np.array(rendimientos)
    p33 = float(np.percentile(arr, 33))
    p67 = float(np.percentile(arr, 67))

    def clasificar(r):
        return 0 if r < p33 else (1 if r <= p67 else 2)

    estados = [clasificar(r) for r in rendimientos]

    # conteo[i][j] = veces que el estado i fue seguido por el estado j
    conteo = [[0, 0, 0] for _ in range(3)]
    for t in range(len(estados) - 1):
        conteo[estados[t]][estados[t + 1]] += 1

    # Normalización por filas (estimador de máxima verosimilitud).
    # Si un estado nunca fue origen, su fila se deja uniforme (1/3).
    matriz = []
    for fila in conteo:
        total = sum(fila)
        matriz.append([1 / 3] * 3 if total == 0 else [x / total for x in fila])

    # Rendimiento medio de los días que cayeron en cada estado
    rend_medio = {}
    for e in range(3):
        valores = [r for r, est in zip(rendimientos, estados) if est == e]
        rend_medio[e] = sum(valores) / len(valores) if valores else 0.0

    return ModeloMarkov(p33, p67, estados, conteo, matriz, rend_medio)


def distribucion_estacionaria(matriz: list[list[float]]) -> list[float]:
    """Resuelve pi = pi P con sum(pi) = 1 (comportamiento de largo plazo).

    Equivale al sistema lineal (P^T - I) pi^T = 0 más la ecuación de
    normalización; se resuelve por mínimos cuadrados, que da la solución
    exacta cuando la cadena es irreducible.
    """
    P = np.array(matriz)
    n = len(P)
    A = np.vstack([P.T - np.eye(n), np.ones(n)])
    b = np.concatenate([np.zeros(n), [1.0]])
    pi, *_ = np.linalg.lstsq(A, b, rcond=None)
    return [float(x) for x in pi]


def imprimir_modelo(m: ModeloMarkov, nombres: dict[int, str]) -> None:
    print(f"Umbral Bajista  < {m.p33:.5f}  ({m.p33*100:.3f}%)")
    print(f"Umbral Neutral  [{m.p33:.5f}, {m.p67:.5f}]")
    print(f"Umbral Alcista  > {m.p67:.5f}  ({m.p67*100:.3f}%)")
    print("\n MATRIZ DE TRANSICIÓN ")
    print(f"{'':10} {'Bajista':>10} {'Neutral':>10} {'Alcista':>10}")
    for i in range(3):
        f = m.matriz[i]
        print(f"{nombres[i]:10} {f[0]:>10.4f} {f[1]:>10.4f} {f[2]:>10.4f}")
    print("\nRendimiento medio por estado:")
    for e, nombre in nombres.items():
        print(f"  {nombre}: {m.rend_medio[e]*100:.4f}%")
