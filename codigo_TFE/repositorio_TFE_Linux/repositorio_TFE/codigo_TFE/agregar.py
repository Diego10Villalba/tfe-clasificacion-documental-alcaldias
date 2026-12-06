# -*- coding: utf-8 -*-
"""Agrega resultados/e_*.json y recursos.json en resultados/resumen.json y tablas CSV."""
import json, os, numpy as np, pandas as pd
AQUI = os.path.dirname(os.path.abspath(__file__))
NIV = ["base", "media", "alta"]
MET = ["kmeans_tfidf", "kmeans_lsa_sil", "nmf", "lda", "hdbscan_lsa"]

def cargar():
    R = {}
    for esc in ("A", "D"):
        for n in NIV:
            R[(esc, n)] = json.load(open(os.path.join(AQUI, "resultados", f"e_{esc}_{n}.json")))
    R[("B", "-")] = json.load(open(os.path.join(AQUI, "resultados", "e_B.json")))
    return R

def tabla_principal(R):
    filas = []
    for (esc, niv), r in R.items():
        for c in r["corridas"]:
            for mkey, b in c["barrido_m"].items():
                for test, v in b.items():
                    if isinstance(v, dict) and "f1_macro" in v:
                        filas.append(dict(escenario=esc, nivel=niv, test=test, metodo=c["metodo"], semilla=c["seed"], m=mkey,
                                          examinados=b["examinados"], tau=b["tau"], n_clusters=c["n_clusters"], n_ruido=c["n_ruido"],
                                          **{k: v[k] for k in ("f1_macro", "accuracy", "ari", "nmi", "cobertura", "precision_aceptados", "auroc")}))
    return pd.DataFrame(filas)

if __name__ == "__main__":
    R = cargar(); df = tabla_principal(R)
    df.to_csv(os.path.join(AQUI, "resultados", "todas_las_corridas.csv"), index=False)
    p5 = df[df.m == "5"]
    res = p5.groupby(["escenario", "nivel", "test", "metodo"]).agg(
        f1_media=("f1_macro", "mean"), f1_sd=("f1_macro", "std"), acc=("accuracy", "mean"), ari=("ari", "mean"), nmi=("nmi", "mean"),
        cobertura=("cobertura", "mean"), precision_aceptados=("precision_aceptados", "mean"), auroc=("auroc", "mean"),
        tau=("tau", "mean"), n_clusters=("n_clusters", "mean"), examinados=("examinados", "mean")).reset_index()
    res.to_csv(os.path.join(AQUI, "resultados", "resumen.csv"), index=False)
    print(res.round(4).to_string())
