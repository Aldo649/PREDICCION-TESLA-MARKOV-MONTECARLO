"""Gráficas del modelo. Todas se guardan en salida/figuras/."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

COLORES = ["#e74c3c", "#f39c12", "#27ae60"]  # Bajista, Neutral, Alcista
NOMBRES = ["Bajista", "Neutral", "Alcista"]


def precio_historico(fechas, cierres, fecha_oculta, precio_oculto, titulo, carpeta: Path):
    plt.figure(figsize=(10, 4))
    plt.plot(fechas, cierres, color="#2c3e50", linewidth=1, label="Close (entrenamiento)")
    plt.scatter([fecha_oculta], [precio_oculto], color="#e74c3c", zorder=3,
                label="Último día (oculto)")
    plt.title(f"Precio de cierre diario — {titulo}")
    plt.ylabel("USD")
    plt.legend()
    plt.tight_layout()
    plt.savefig(carpeta / "precio_historico.png", dpi=120)
    plt.close()


def matriz_transicion(matriz, titulo, carpeta: Path):
    mat = np.array(matriz)
    fig, ax = plt.subplots(figsize=(6, 4))
    im = ax.imshow(mat, cmap="YlOrRd", vmin=0, vmax=1)
    ax.set_xticks([0, 1, 2])
    ax.set_yticks([0, 1, 2])
    ax.set_xticklabels(NOMBRES)
    ax.set_yticklabels(NOMBRES)
    ax.set_xlabel("Estado siguiente (t+1)")
    ax.set_ylabel("Estado actual (t)")
    ax.set_title(f"Matriz de transición — {titulo}")
    for i in range(3):
        for j in range(3):
            ax.text(j, i, f"{mat[i, j]:.3f}", ha="center", va="center", fontsize=11,
                    color="black" if mat[i, j] < 0.6 else "white")
    plt.colorbar(im, ax=ax, label="Probabilidad")
    plt.tight_layout()
    plt.savefig(carpeta / "markov_matriz_transicion.png", dpi=120)
    plt.close()


def distribucion_estados(dist, carpeta: Path):
    frec = [d * 100 for d in dist]
    plt.figure(figsize=(6, 4))
    barras = plt.bar(NOMBRES, frec, color=COLORES, edgecolor="black")
    for b, f in zip(barras, frec):
        plt.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.5, f"{f:.1f}%",
                 ha="center", va="bottom", fontsize=11)
    plt.title("Distribución de estados simulados (Monte Carlo)")
    plt.ylabel("Frecuencia (%)")
    plt.ylim(0, max(frec) + 8)
    plt.tight_layout()
    plt.savefig(carpeta / "mc_distribucion_estados.png", dpi=120)
    plt.close()


def serie_estados(fechas, estados, titulo, carpeta: Path):
    plt.figure(figsize=(12, 3))
    plt.scatter(fechas, estados, c=[COLORES[e] for e in estados], s=8, alpha=0.7)
    plt.yticks([0, 1, 2], NOMBRES)
    plt.title(f"Secuencia histórica de estados — {titulo}")
    plt.xlabel("Fecha")
    plt.tight_layout()
    plt.savefig(carpeta / "markov_serie_estados.png", dpi=120)
    plt.close()
