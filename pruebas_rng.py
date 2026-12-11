"""Pruebas empíricas del generador: histograma, chi-cuadrada, KS,
pares consecutivos y autocorrelación."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import chi2, kstest

from .rng import GeneradorLCG


def pruebas_empiricas_rng(generador: GeneradorLCG, n_prueba: int, carpeta: Path,
                          k: int = 10, alpha: float = 0.05) -> dict:
    """Evalúa estadísticamente el LCG y guarda 3 gráficas. Devuelve los resultados."""
    muestra = np.array([generador.uniforme() for _ in range(n_prueba)])
    media, var = muestra.mean(), muestra.var()

    # Histograma
    plt.figure(figsize=(6, 4))
    plt.hist(muestra, bins=20, edgecolor="black", color="steelblue")
    plt.title(f"Histograma LCG (n={n_prueba:,})")
    plt.xlabel("Valor generado")
    plt.ylabel("Frecuencia")
    plt.tight_layout()
    plt.savefig(carpeta / "rng_histograma.png", dpi=120)
    plt.close()

    # Prueba chi-cuadrada de bondad de ajuste con k clases iguales
    frec_obs, _ = np.histogram(muestra, bins=k, range=(0, 1))
    frec_esp = n_prueba / k
    chi2_stat = float(np.sum((frec_obs - frec_esp) ** 2 / frec_esp))
    chi2_crit = float(chi2.ppf(1 - alpha, df=k - 1))

    # Prueba de Kolmogorov-Smirnov contra U(0,1)
    ks_stat, ks_p = kstest(muestra, "uniform")

    # Dispersión de pares consecutivos
    plt.figure(figsize=(5, 5))
    plt.scatter(muestra[:-1], muestra[1:], s=2, alpha=0.4, color="darkorange")
    plt.title("Pares consecutivos (X_n, X_n+1)")
    plt.xlabel("X_n")
    plt.ylabel("X_n+1")
    plt.tight_layout()
    plt.savefig(carpeta / "rng_dispersion_pares.png", dpi=120)
    plt.close()

    # Autocorrelación para rezagos 1 a 20
    lags = range(1, 21)
    autocorrs = [
        float(np.mean((muestra[:-lag] - media) * (muestra[lag:] - media)) / var)
        for lag in lags
    ]
    plt.figure(figsize=(6, 4))
    plt.bar(lags, autocorrs, color="seagreen")
    plt.axhline(0, color="black", linewidth=0.8)
    banda = 1.96 / np.sqrt(n_prueba)  # banda de confianza del 95 %
    plt.axhline(banda, color="gray", linestyle="--", linewidth=0.8)
    plt.axhline(-banda, color="gray", linestyle="--", linewidth=0.8)
    plt.title("Autocorrelación del LCG")
    plt.xlabel("Lag")
    plt.ylabel("Autocorrelación")
    plt.tight_layout()
    plt.savefig(carpeta / "rng_autocorrelacion.png", dpi=120)
    plt.close()

    return {
        "n": n_prueba, "media": float(media), "varianza": float(var),
        "chi2": chi2_stat, "chi2_critico": chi2_crit, "gl": k - 1,
        "pasa_chi2": chi2_stat < chi2_crit,
        "ks": float(ks_stat), "ks_p": float(ks_p), "pasa_ks": ks_p > alpha,
        "autocorrelaciones": autocorrs, "banda_95": float(banda),
    }


def imprimir_pruebas(r: dict) -> None:
    print("\n PRUEBAS EMPÍRICAS DEL RNG ")
    print(f"Media muestral           : {r['media']:.5f}  (esperado ~0.5)")
    print(f"Varianza muestral        : {r['varianza']:.5f}  (esperado ~0.0833)")
    print(f"Chi-cuadrada observado   : {r['chi2']:.4f}")
    print(f"Chi-cuadrada crítico 95% : {r['chi2_critico']:.4f}  (df={r['gl']})")
    print("PASA" if r["pasa_chi2"] else "NO PASA", "la prueba chi-cuadrada")
    print(f"KS estadístico           : {r['ks']:.5f}")
    print(f"KS p-valor               : {r['ks_p']:.5f}")
    print("PASA" if r["pasa_ks"] else "NO PASA", "la prueba KS (alpha=0.05)")
    print("Autocorrelaciones lag 1-5:", [round(a, 4) for a in r["autocorrelaciones"][:5]])
