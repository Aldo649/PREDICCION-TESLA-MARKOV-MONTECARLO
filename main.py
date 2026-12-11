"""Predicción del precio de cierre de Tesla (TSLA) para el último día
observado, usando una cadena de Markov de 3 estados y simulación Monte Carlo
con un generador congruencial lineal propio.

Uso:
    python main.py                  # usa data/TSLA.csv; si no existe, lo descarga
    python main.py --descargar      # fuerza una descarga nueva desde Yahoo Finance
    python main.py --fin 2026-06-13 # descarga hasta una fecha fija (reproducible)
    python main.py --mostrar        # además abre las gráficas en ventanas
"""

import argparse
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "src"))

import matplotlib  # noqa: E402


def leer_argumentos():
    p = argparse.ArgumentParser(description="Cadena de Markov + Monte Carlo para Tesla")
    p.add_argument("--descargar", action="store_true", help="descargar datos nuevos aunque exista el CSV")
    p.add_argument("--csv", type=Path, default=None, help="usar otro archivo CSV con columnas Date y Close")
    p.add_argument("--inicio", default=None, help="fecha inicial de descarga (AAAA-MM-DD)")
    p.add_argument("--fin", default=None, help="fecha final de descarga, no incluida (AAAA-MM-DD)")
    p.add_argument("--n-sim", type=int, default=None, help="número de simulaciones (por defecto 10,000)")
    p.add_argument("--mostrar", action="store_true", help="mostrar las gráficas en pantalla")
    return p.parse_args()


def main() -> int:
    args = leer_argumentos()
    if not args.mostrar:
        matplotlib.use("Agg")  # genera las imágenes sin abrir ventanas
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    import matplotlib.pyplot as plt

    from markov_tesla import config as cfg
    from markov_tesla import graficas
    from markov_tesla.datos import cargar_csv, descargar_datos, limpiar_datos, ocultar_ultimo_dia
    from markov_tesla.markov import (ajustar_modelo, calcular_rendimientos,
                                     distribucion_estacionaria, imprimir_modelo)
    from markov_tesla.montecarlo import error_porcentual, monte_carlo_markov
    from markov_tesla.pruebas_rng import imprimir_pruebas, pruebas_empiricas_rng
    from markov_tesla.reporte import escribir_markdown, imprimir_reporte
    from markov_tesla.rng import GeneradorLCG

    cfg.CARPETA_FIGURAS.mkdir(parents=True, exist_ok=True)
    n_sim = args.n_sim or cfg.N_SIMULACIONES
    inicio = args.inicio or cfg.FECHA_INICIO

    # 1. DATOS
    if args.csv:
        datos = cargar_csv(args.csv)
    elif args.descargar or not cfg.ARCHIVO_DATOS.exists():
        datos = descargar_datos(cfg.TICKER, inicio, args.fin, cfg.ARCHIVO_DATOS)
    else:
        datos = cargar_csv(cfg.ARCHIVO_DATOS)
    datos = limpiar_datos(datos)
    datos_entrena, ultima_fila = ocultar_ultimo_dia(datos)
    fecha_real = ultima_fila["Date"].date()
    precio_real = float(ultima_fila["Close"])

    # 2. GENERADORES: uno para la simulación y un "espejo" para las pruebas
    gen_principal = GeneradorLCG(cfg.SEMILLA)
    gen_prueba = GeneradorLCG(cfg.SEMILLA)
    res_rng = pruebas_empiricas_rng(gen_prueba, 10_000, cfg.CARPETA_FIGURAS)
    imprimir_pruebas(res_rng)

    # 3. CADENA DE MARKOV
    cierres = datos_entrena["Close"].tolist()
    rendimientos = calcular_rendimientos(cierres)
    modelo = ajustar_modelo(rendimientos)
    print()
    imprimir_modelo(modelo, cfg.NOMBRES_ESTADOS)
    estacionaria = distribucion_estacionaria(modelo.matriz)

    # 4. MONTE CARLO
    mc = monte_carlo_markov(modelo, cierres, rendimientos, gen_principal, n_sim)

    # 5. EVALUACIÓN CONTRA EL DÍA OCULTO
    estado_real = modelo.clasificar((precio_real - cierres[-1]) / cierres[-1])
    ctx = {
        "activo": cfg.NOMBRE_ACTIVO, "nombres": cfg.NOMBRES_ESTADOS, "n_sim": n_sim,
        "fecha_inicio": datos["Date"].iloc[0].date(), "fecha_real": fecha_real,
        "n_dias": len(datos), "precio_real": precio_real, "estado_real": estado_real,
        "error": error_porcentual(precio_real, mc.precio_pred), "mc": mc,
        "modelo": modelo, "estacionaria": estacionaria, "rng": res_rng,
    }
    imprimir_reporte(ctx)

    # 6. GRÁFICAS Y REPORTE
    f = cfg.CARPETA_FIGURAS
    graficas.precio_historico(datos_entrena["Date"], cierres, ultima_fila["Date"], precio_real,
                              cfg.NOMBRE_ACTIVO, f)
    graficas.matriz_transicion(modelo.matriz, cfg.TICKER, f)
    graficas.distribucion_estados(mc.dist_estados, f)
    graficas.serie_estados(datos_entrena["Date"].iloc[1:].tolist(), modelo.estados, cfg.TICKER, f)
    escribir_markdown(ctx, cfg.CARPETA_SALIDA / "reporte_resultados.md")
    print(f"\nGráficas guardadas en: {f}")
    print(f"Reporte guardado en : {cfg.CARPETA_SALIDA / 'reporte_resultados.md'}")

    if args.mostrar:
        for nombre in sorted(f.glob("*.png")):
            img = plt.imread(nombre)
            plt.figure(figsize=(8, 5))
            plt.imshow(img)
            plt.axis("off")
            plt.title(nombre.name)
        plt.show()
    return 0


if __name__ == "__main__":
    sys.exit(main())
