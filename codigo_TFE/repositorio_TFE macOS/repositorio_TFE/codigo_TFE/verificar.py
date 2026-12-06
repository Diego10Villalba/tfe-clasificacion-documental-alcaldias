# -*- coding: utf-8 -*-
"""Compara los resultados recien generados (resultados/) con los de referencia (resultados_referencia/).

Uso:  python verificar.py
Las metricas de calidad deben coincidir. Los tiempos y la memoria (recursos.json) dependen de la maquina y no se comparan.
"""
import os, sys
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
ref = os.path.join(AQUI, "resultados_referencia", "todas_las_corridas.csv")
nuevo = os.path.join(AQUI, "resultados", "todas_las_corridas.csv")
for f in (ref, nuevo):
    if not os.path.exists(f):
        sys.exit("No se encuentra " + f)
a, b = pd.read_csv(ref), pd.read_csv(nuevo)
if a.shape != b.shape or list(a.columns) != list(b.columns):
    sys.exit(f"DIFERENTE: forma {a.shape} frente a {b.shape}, o columnas distintas")
num = a.select_dtypes("number").columns
txt = [c for c in a.columns if c not in num]
a = a.sort_values(txt + list(num[:2])).reset_index(drop=True)
b = b.sort_values(txt + list(num[:2])).reset_index(drop=True)
dif = (a[num] - b[num]).abs().max()
dif = dif[dif > 1e-6]
if dif.empty:
    print(f"OK: las {len(a)} filas de resultados coinciden con la referencia (tolerancia 1e-6).")
else:
    print("Hay diferencias numericas (maximo absoluto por columna):")
    print(dif.to_string())
    print("Pequenas diferencias (< 0,01) pueden venir de la libreria numerica de la maquina (por ejemplo, Apple Silicon).")
