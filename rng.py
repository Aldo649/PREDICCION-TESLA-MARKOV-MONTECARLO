"""Generador congruencial lineal (LCG) propio.

Fórmula:  X(n+1) = (a * X(n) + c) mod m
Parámetros de Knuth / Numerical Recipes:
    a = 1664525,  c = 1013904223,  m = 2^32
"""


class GeneradorLCG:
    """LCG con estado propio (en lugar de una variable global).

    Tener objetos separados permite usar un generador "espejo" para las
    pruebas empíricas sin gastar números del flujo de la simulación.
    """

    A = 1664525
    C = 1013904223
    M = 2**32

    def __init__(self, semilla: int):
        self.estado = semilla % self.M

    def uniforme(self) -> float:
        """Devuelve un número pseudoaleatorio uniforme en [0, 1)."""
        self.estado = (self.A * self.estado + self.C) % self.M
        return self.estado / self.M

    def entero(self, minimo: int, maximo: int) -> int:
        """Devuelve un entero uniforme entre minimo y maximo (incluidos)."""
        return minimo + int(self.uniforme() * (maximo - minimo + 1))
