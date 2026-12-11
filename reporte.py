"""Reporte final en la terminal y en salida/reporte_resultados.md."""

from pathlib import Path


def _barra(p: float) -> str:
    return "█" * int(p * 30)


def imprimir_reporte(ctx: dict) -> None:
    n = ctx["nombres"]
    mc = ctx["mc"]
    print("\n  PREDICCIÓN DEL ÚLTIMO DÍA OCULTO")
    print(f"\nActivo         : {ctx['activo']}")
    print(f"Fecha evaluada : {ctx['fecha_real']}")
    print(f"Precio actual  : {mc.precio_actual:.2f}  (último día de entrenamiento)")
    print("\n Estado del mercado ")
    print(f"Estado actual   : {n[mc.estado_actual]}")
    print(f"Estado predicho : {n[mc.estado_pred]}  "
          f"(ocurrió en {mc.conteo_estados[mc.estado_pred]:,} / {ctx['n_sim']:,} simulaciones)")
    print(f"Estado real     : {n[ctx['estado_real']]}")
    print(f"Acierto estado  : {'CORRECTO' if mc.estado_pred == ctx['estado_real'] else 'INCORRECTO'}")
    print("\n Precio de Cierre (Close) ")
    print(f"Real            : {ctx['precio_real']:.2f}")
    print(f"Predicción      : {mc.precio_pred:.2f}")
    print(f"Error (%)       : {ctx['error']:.4f} %")
    print("\n Distribución de probabilidades predichas ")
    for i, nombre in n.items():
        print(f"  {nombre:8}: {mc.dist_estados[i]*100:5.1f}%  {_barra(mc.dist_estados[i])}")
    m = ctx["modelo"]
    print("\n Umbrales utilizados ")
    print(f"  Bajista  si rendimiento < {m.p33*100:.4f}%")
    print(f"  Neutral  si {m.p33*100:.4f}% ≤ rendimiento ≤ {m.p67*100:.4f}%")
    print(f"  Alcista  si rendimiento > {m.p67*100:.4f}%")
    print("\n Distribución estacionaria (largo plazo) ")
    for i, nombre in n.items():
        print(f"  {nombre:8}: {ctx['estacionaria'][i]*100:5.1f}%")


def escribir_markdown(ctx: dict, ruta: Path) -> None:
    """Guarda un reporte en Markdown con los números de esta ejecución."""
    n, mc, m, r = ctx["nombres"], ctx["mc"], ctx["modelo"], ctx["rng"]
    filas_p = "\n".join(
        f"| **{n[i]}** | " + " | ".join(f"{x:.4f}" for x in m.matriz[i]) + " |" for i in range(3)
    )
    filas_c = "\n".join(
        f"| **{n[i]}** | " + " | ".join(str(x) for x in m.conteo[i]) + f" | {sum(m.conteo[i])} |"
        for i in range(3)
    )
    texto = f"""# Resultados de la ejecución — {ctx['activo']}

* Periodo de datos: {ctx['fecha_inicio']} a {ctx['fecha_real']} ({ctx['n_dias']} días hábiles)
* Días de entrenamiento: {ctx['n_dias'] - 1}; rendimientos: {len(m.estados)}
* Día oculto (evaluación): {ctx['fecha_real']}

## Pruebas empíricas del generador LCG (n = {r['n']:,})

| Prueba | Valor | Referencia | Resultado |
|---|---|---|---|
| Media | {r['media']:.5f} | 0.5 | |
| Varianza | {r['varianza']:.5f} | 0.08333 | |
| Chi-cuadrada ({r['gl']} gl) | {r['chi2']:.4f} | crítico {r['chi2_critico']:.4f} | {'Pasa' if r['pasa_chi2'] else 'No pasa'} |
| Kolmogorov-Smirnov | D = {r['ks']:.5f} | p = {r['ks_p']:.5f} | {'Pasa' if r['pasa_ks'] else 'No pasa'} |
| Autocorrelación lag 1 | {r['autocorrelaciones'][0]:.4f} | ±{r['banda_95']:.4f} | |

## Umbrales de los estados

* Bajista: rendimiento < {m.p33*100:.4f} %
* Neutral: {m.p33*100:.4f} % ≤ rendimiento ≤ {m.p67*100:.4f} %
* Alcista: rendimiento > {m.p67*100:.4f} %

## Matriz de conteos

| Origen \\ Destino | Bajista | Neutral | Alcista | Total |
|---|---|---|---|---|
{filas_c}

## Matriz de transición estimada

| Origen \\ Destino | Bajista | Neutral | Alcista |
|---|---|---|---|
{filas_p}

## Rendimiento medio por estado

| Estado | Rendimiento medio | Distribución estacionaria |
|---|---|---|
""" + "\n".join(
        f"| {n[i]} | {m.rend_medio[i]*100:.4f} % | {ctx['estacionaria'][i]*100:.2f} % |" for i in range(3)
    ) + f"""

## Predicción del día oculto

| Concepto | Valor |
|---|---|
| Precio del último día de entrenamiento | {mc.precio_actual:.2f} USD |
| Estado actual | {n[mc.estado_actual]} |
| Distribución simulada | Bajista {mc.dist_estados[0]*100:.1f} %, Neutral {mc.dist_estados[1]*100:.1f} %, Alcista {mc.dist_estados[2]*100:.1f} % |
| Estado predicho (moda) | {n[mc.estado_pred]} |
| Estado real | {n[ctx['estado_real']]} |
| Acierto de estado | {'Correcto' if mc.estado_pred == ctx['estado_real'] else 'Incorrecto'} |
| Precio predicho | {mc.precio_pred:.2f} USD |
| Precio real | {ctx['precio_real']:.2f} USD |
| Error porcentual | {ctx['error']:.4f} % |

## Figuras

![Precio histórico](figuras/precio_historico.png)

![Matriz de transición](figuras/markov_matriz_transicion.png)

![Distribución simulada](figuras/mc_distribucion_estados.png)

![Serie de estados](figuras/markov_serie_estados.png)

![Histograma LCG](figuras/rng_histograma.png)

![Pares consecutivos](figuras/rng_dispersion_pares.png)

![Autocorrelación](figuras/rng_autocorrelacion.png)
"""
    ruta.write_text(texto, encoding="utf-8")
