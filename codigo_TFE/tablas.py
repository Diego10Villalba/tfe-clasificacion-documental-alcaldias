# -*- coding: utf-8 -*-
"""Agrega los resultados de resultados/*.json en las tablas numericas citadas en la memoria
(resultados/tablas_memoria.json). Uso: python tablas.py"""
import json, os, glob
import numpy as np, pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(AQUI, "resultados")
df = pd.read_csv(os.path.join(RES, "todas_las_corridas.csv"))
METODOS = ["kmeans_tfidf", "kmeans_lsa_sil", "nmf", "lda", "hdbscan_lsa"]
NIVELES = ["base", "media", "alta"]

def ms(g, col):
    return float(g[col].mean()), float(g[col].std(ddof=1))

def sel(esc, nivel, test, metodo, m="5"):
    q = df[(df.escenario == esc) & (df.nivel == nivel) & (df.test == test) & (df.metodo == metodo) & (df.m.astype(str) == str(m))]
    return q

T = {}
# 1) F1 (media, sd entre semillas) por metodo y nivel; A propio, m=5
T["f1_A"] = {me: {n: ms(sel("A", n, "propio", me), "f1_macro") for n in NIVELES} for me in METODOS}
for col in ["accuracy", "ari", "nmi"]:
    T[col + "_A"] = {me: {n: ms(sel("A", n, "propio", me), col) for n in NIVELES} for me in METODOS}
# 2) barrido de m
ms_list = ["1", "2", "3", "5", "10", "20", "todos"]
T["barrido_m"] = {n: {me: {m: ms(sel("A", n, "propio", me, m), "f1_macro")[0] for m in ms_list} for me in METODOS} for n in NIVELES}
T["examinados_m5"] = {me: float(sel("A", "alta", "propio", me)["examinados"].mean()) for me in METODOS}
# 3) k, ruido
T["k_ruido"] = {n: {me: {"k": float(sel("A", n, "propio", me)["n_clusters"].mean()),
                          "ruido": float(sel("A", n, "propio", me)["n_ruido"].mean()),
                          "k_min": int(sel("A", n, "propio", me)["n_clusters"].min()),
                          "k_max": int(sel("A", n, "propio", me)["n_clusters"].max())} for me in METODOS} for n in NIVELES}
# 4) dependencia de plantillas
T["plantillas"] = {}
for n in NIVELES:
    T["plantillas"][n] = {}
    for me in METODOS:
        T["plantillas"][n][me] = {
            "A_propio": ms(sel("A", n, "propio", me), "f1_macro"),
            "A_a_B": ms(sel("A", n, "B", me), "f1_macro"),
            "D_propio": ms(sel("D", n, "propio", me), "f1_macro"),
            "D_pool1": ms(sel("D", n, "pool1", me), "f1_macro"),
            "B_propio": ms(sel("B", "-", "propio", me), "f1_macro"),
        }
# 5) confianza/umbral
def conf(esc, nivel, test, me):
    g = sel(esc, nivel, test, me)
    fin = g[np.isfinite(g.tau)]
    return {"tau_med": float(fin.tau.median()) if len(fin) else None, "n_tau_inf": int((~np.isfinite(g.tau)).sum()),
            "cob": float(g.cobertura.mean()), "prec": float(g.precision_aceptados.mean()) if g.precision_aceptados.notna().any() else None,
            "auroc": float(g.auroc.mean())}
T["confianza"] = {}
for key, (esc, niv, test) in {"A_alta_propio": ("A", "alta", "propio"), "A_alta_B": ("A", "alta", "B"), "A_media_propio": ("A", "media", "propio"),
                              "D_alta_pool1": ("D", "alta", "pool1"), "D_alta_propio": ("D", "alta", "propio"),
                              "D_base_pool1": ("D", "base", "pool1")}.items():
    T["confianza"][key] = {me: conf(esc, niv, test, me) for me in METODOS}
# 6) por serie y confusion (desde JSON)
def cargar(esc, niv):
    return json.load(open(os.path.join(RES, f"e_{esc}_{niv}.json" if esc != "B" else "e_B.json")))
def por_serie(esc, niv, test, me):
    r = cargar(esc, niv); acc = []
    for c in r["corridas"]:
        if c["metodo"] == me:
            acc.append(c["barrido_m"]["5"][test]["f1_por_serie"])
    return np.mean(acc, axis=0).tolist()
T["por_serie"] = {}
for me in ["kmeans_tfidf", "nmf"]:
    T["por_serie"][me] = {
        "A_base": por_serie("A", "base", "propio", me), "A_media": por_serie("A", "media", "propio", me),
        "A_alta": por_serie("A", "alta", "propio", me), "A_alta_B": por_serie("A", "alta", "B", me),
        "D_alta_pool1": por_serie("D", "alta", "pool1", me), "D_base_pool1": por_serie("D", "base", "pool1", me)}
def confusion(esc, niv, test, me, seed=0):
    r = cargar(esc, niv)
    for c in r["corridas"]:
        if c["metodo"] == me and c["seed"] == seed:
            return c["barrido_m"]["5"][test]["confusion"]
T["confusion"] = {"A_alta_kmeans": confusion("A", "alta", "propio", "kmeans_tfidf"), "A_alta_nmf": confusion("A", "alta", "propio", "nmf"),
                  "D_alta_pool1_kmeans": confusion("D", "alta", "pool1", "kmeans_tfidf"), "A_media_nmf": confusion("A", "media", "propio", "nmf")}
# margenes
def margenes(esc, niv, test, me):
    r = cargar(esc, niv); ok = []; er = []
    for c in r["corridas"]:
        if c["metodo"] == me:
            b = c["barrido_m"]["5"][test]; ok.append(b["margen_ok_media"]); er.append(b["margen_err_media"])
    return float(np.mean(ok)), float(np.mean(er))
T["margenes"] = {f"{esc}_{niv}_{test}_{me}": margenes(esc, niv, test, me)
                 for esc, niv, test in [("A", "alta", "propio"), ("D", "alta", "pool1")] for me in ["kmeans_tfidf", "nmf", "kmeans_lsa_sil"]}
# IC95 bootstrap (semilla 0)
def ic(esc, niv, test, me):
    r = cargar(esc, niv)
    for c in r["corridas"]:
        if c["metodo"] == me and c["seed"] == 0:
            return c["barrido_m"]["5"][test].get("ic95_f1")
T["ic95"] = {niv: {me: ic("A", niv, "propio", me) for me in METODOS} for niv in NIVELES}
T["ic95_D_pool1"] = {niv: {me: ic("D", niv, "pool1", me) for me in METODOS} for niv in NIVELES}
# pureza de grupos (alta, semilla 0)
def pureza(me):
    r = cargar("A", "alta")
    for c in r["corridas"]:
        if c["metodo"] == me and c["seed"] == 0:
            return c["pureza_clusters"], c["tamano_clusters"]
T["pureza_alta"] = {me: pureza(me) for me in METODOS}
# tiempos de ajuste del experimento (sin aislar proceso)
# 7) recursos (mediana de 3 repeticiones psutil)
rec = pd.DataFrame(json.load(open(os.path.join(RES, "recursos.json"))))
R = {}
for me in METODOS:
    g = rec[(rec.metodo == me) & (rec.modo == "psutil")]
    gt = rec[(rec.metodo == me) & (rec.modo == "tracemalloc")]
    R[me] = {c: float(g[c].median()) for c in ["rss_base_mb", "rss_pico_psutil_mb", "ru_maxrss_mb", "t_vectorizacion", "t_lsa", "t_modelo", "t_asignacion",
                                             "t_calibracion", "t_entrenamiento_total", "t_clasificacion_300", "ms_por_documento",
                                             "t_clas_vectorizacion", "t_clas_lsa", "t_clas_afinidad"]}
    R[me]["n_psutil"] = int(len(g))
    R[me]["tracemalloc_mb"] = float(gt.tracemalloc_pico_mb.median()) if len(gt) else None
    R[me]["t_entrenamiento_tracemalloc"] = float(gt.t_entrenamiento_total.median()) if len(gt) else None
T["recursos"] = R
json.dump(T, open(os.path.join(RES, "tablas_memoria.json"), "w"), indent=1, ensure_ascii=False)
print("ok", os.path.join(RES, "tablas_memoria.json"))
