"""Pruebas automáticas (no requieren internet).

Ejecutar desde la raíz del repositorio:
    python -m unittest discover -s tests -v
"""

import sys
import tempfile
import types
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from markov_tesla.datos import descargar_datos, limpiar_datos, ocultar_ultimo_dia  # noqa: E402
from markov_tesla.markov import (ajustar_modelo, calcular_rendimientos,  # noqa: E402
                                 distribucion_estacionaria)
from markov_tesla.montecarlo import error_porcentual, monte_carlo_markov, muestrear_estado  # noqa: E402
from markov_tesla.rng import GeneradorLCG  # noqa: E402


class PruebasLCG(unittest.TestCase):
    def test_primer_valor_conocido(self):
        g = GeneradorLCG(987654321)
        esperado = (1664525 * 987654321 + 1013904223) % 2**32
        g.uniforme()
        self.assertEqual(g.estado, esperado)

    def test_rango_y_media(self):
        g = GeneradorLCG(1)
        u = [g.uniforme() for _ in range(20000)]
        self.assertTrue(all(0 <= x < 1 for x in u))
        self.assertAlmostEqual(np.mean(u), 0.5, delta=0.01)

    def test_reproducible(self):
        a, b = GeneradorLCG(42), GeneradorLCG(42)
        self.assertEqual([a.uniforme() for _ in range(5)], [b.uniforme() for _ in range(5)])

    def test_entero(self):
        g = GeneradorLCG(7)
        valores = {g.entero(1, 6) for _ in range(1000)}
        self.assertEqual(valores, {1, 2, 3, 4, 5, 6})


class PruebasMarkov(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(0)
        self.cierres = list(100 * np.exp(np.cumsum(rng.normal(0, 0.02, 500))))
        self.rend = calcular_rendimientos(self.cierres)
        self.modelo = ajustar_modelo(self.rend)

    def test_rendimiento(self):
        self.assertAlmostEqual(calcular_rendimientos([100, 102])[0], 0.02)

    def test_filas_suman_uno(self):
        for fila in self.modelo.matriz:
            self.assertAlmostEqual(sum(fila), 1.0)

    def test_conteo_total(self):
        total = sum(sum(f) for f in self.modelo.conteo)
        self.assertEqual(total, len(self.rend) - 1)

    def test_clasificacion(self):
        m = self.modelo
        self.assertEqual(m.clasificar(m.p33 - 1e-9), 0)
        self.assertEqual(m.clasificar(m.p67), 1)
        self.assertEqual(m.clasificar(m.p67 + 1e-9), 2)

    def test_estacionaria(self):
        pi = distribucion_estacionaria(self.modelo.matriz)
        self.assertAlmostEqual(sum(pi), 1.0)
        np.testing.assert_allclose(np.array(pi) @ np.array(self.modelo.matriz), pi, atol=1e-8)

    def test_monte_carlo(self):
        r = monte_carlo_markov(self.modelo, self.cierres, self.rend, GeneradorLCG(1), 5000)
        self.assertEqual(sum(r.conteo_estados), 5000)
        fila = self.modelo.matriz[r.estado_actual]
        for p_sim, p_teo in zip(r.dist_estados, fila):
            self.assertAlmostEqual(p_sim, p_teo, delta=0.03)


class PruebasRuleta(unittest.TestCase):
    def test_probabilidad_degenerada(self):
        self.assertEqual(muestrear_estado([0, 0, 1], GeneradorLCG(3)), 2)

    def test_error_porcentual(self):
        self.assertAlmostEqual(error_porcentual(200, 190), 5.0)


class PruebasDatos(unittest.TestCase):
    def test_descarga_simulada_multiindex(self):
        """Simula yfinance con columnas MultiIndex y fechas con zona horaria."""
        fechas = pd.date_range("2024-01-01", periods=40, freq="B", tz="America/New_York")
        cols = pd.MultiIndex.from_product([["Adj Close", "Close", "High", "Low", "Open", "Volume"], ["TSLA"]])
        df = pd.DataFrame(np.ones((40, 6)), index=fechas, columns=cols)
        df.index.name = "Date"
        falso = types.ModuleType("yfinance")
        falso.download = lambda *a, **k: df
        sys.modules["yfinance"] = falso
        with tempfile.TemporaryDirectory() as tmp:
            datos = descargar_datos("TSLA", "2024-01-01", None, Path(tmp) / "TSLA.csv")
            self.assertIn("Close", datos.columns)
            self.assertTrue((Path(tmp) / "TSLA.csv").exists())
        del sys.modules["yfinance"]

    def test_limpieza_y_dia_oculto(self):
        df = pd.DataFrame({"Date": pd.date_range("2024-01-01", periods=35),
                           "Close": ["x"] + list(range(1, 35))})
        limpio = limpiar_datos(df)
        self.assertEqual(len(limpio), 34)
        entrena, ultima = ocultar_ultimo_dia(limpio)
        self.assertEqual(len(entrena), 33)
        self.assertEqual(ultima["Close"], 34)


if __name__ == "__main__":
    unittest.main()
