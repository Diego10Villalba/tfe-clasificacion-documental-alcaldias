# -*- coding: utf-8 -*-
"""
Experimentos del piloto. Uso:
    python experimento.py ESCENARIO NIVEL [semillas]     ESCENARIO in {A, D, B}; NIVEL in {base, media, alta}
Escenarios
  A: entrenar y evaluar en el corpus A (plantillas compartidas) + transferencia al corpus B (otras plantillas)
  D: entrenar con la mitad de las frases/asuntos de A (pool 0) y evaluar con la otra mitad (pool 1, DISJUNTA)
  B: entrenar y evaluar dentro del corpus B (referencia: B es aprendible por si mismo)
Resultados: resultados/e_<ESCENARIO>_<NIVEL>.json
"""
import sys, json, time, warnings
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score, confusion_matrix
import corpus_sintetico as cs
from corpus_b import generar_b
from nucleo import *

warnings.filterwarnings("ignore")
SEEDS = [0, 1, 2, 3, 4]
MS = [1, 2, 3, 5, 10, 20, None]       # documentos examinados por cluster (None = todos)
M_PRINCIPAL = 5
SPLIT_SEED = 7


def datos(escenario, nivel):
    niv = cs.NIVELES[nivel]
    if escenario == "A":
        d, y = cs.generar(100, seed=42, **niv)
        dca, yca = cs.generar(20, seed=123, **niv)
        tests_extra = {"B": generar_b(100, seed=11)}
    elif escenario == "D":
        d, y = cs.generar(100, seed=99, pool=0, **niv)
        dca, yca = cs.generar(20, seed=123, pool=0, **niv)
        tests_extra = {"pool1": cs.generar(30, seed=100, pool=1, **niv)}
    elif escenario == "B":
        d, y = generar_b(100, seed=11)
        dca, yca = generar_b(20, seed=124)
        tests_extra = {}
    dtr, dte, ytr, yte = train_test_split(d, y, test_size=0.3, random_state=SPLIT_SEED, stratify=y)
    tests = {"propio": (dte, np.array(yte))}
    tests.update({k: (v[0], np.array(v[1])) for k, v in tests_extra.items()})
    return dtr, np.array(ytr), (dca, np.array(yca)), tests


def ic_bootstrap(y, pred, n=1000, seed=0):
    rng = np.random.default_rng(seed); v = []
    for _ in range(n):
        i = rng.integers(0, len(y), len(y))
        v.append(f1_score(y[i], pred[i], average="macro", labels=list(range(N_SERIES)), zero_division=0))
    return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]


def corrida(metodo, seed, dtr, ytr, calib, tests):
    t0 = time.perf_counter()
    mo = Modelo(metodo, seed).fit(dtr)
    dca, yca = calib
    Aca = mo.afinidad(dca)
    A_t = {k: mo.afinidad(v[0]) for k, v in tests.items()}
    out = dict(metodo=metodo, seed=seed, n_clusters=mo.n_clusters, n_ruido=mo.n_ruido,
               t_fit=mo.t, k_elegido=(mo.n_clusters if metodo == "kmeans_lsa_sil" else None))
    if metodo == "kmeans_lsa_sil":
        out["silueta"] = mo.sil
    out["tamano_clusters"] = [int((mo.labels_ == c).sum()) for c in sorted(set(mo.labels_) - {-1})]
    # pureza real de cada cluster (solo para diagnostico, el sistema real no la conoce)
    out["pureza_clusters"] = [float(np.bincount(ytr[mo.labels_ == c]).max() / (mo.labels_ == c).sum())
                              for c in sorted(set(mo.labels_) - {-1})]
    out["barrido_m"] = {}
    for m in MS:
        rng = np.random.default_rng([seed, 1000 if m is None else m])
        cmap, n_exam = asignar_categorias(mo.labels_, ytr, m, rng)
        pc, muc = predecir(puntajes_serie(Aca, cmap))
        tau = umbral(muc, pc == yca)
        r = dict(examinados=n_exam, tau=tau, n_series_cubiertas=len(set(cmap.values())))
        for k, (dte, yte) in tests.items():
            pt, mut = predecir(puntajes_serie(A_t[k], cmap))
            cl = A_t[k].argmax(1)
            met = metricas(yte, cl, pt)
            r[k] = dict(**met, **evalua_umbral(mut, pt == yte, tau))
            if m == M_PRINCIPAL:
                r[k]["f1_por_serie"] = [float(x) for x in f1_score(yte, pt, average=None, labels=list(range(N_SERIES)), zero_division=0)]
                r[k]["confusion"] = confusion_matrix(yte, pt, labels=list(range(N_SERIES))).tolist()
                r[k]["margen_ok_media"] = float(mut[pt == yte].mean()); r[k]["margen_err_media"] = float(mut[pt != yte].mean()) if (pt != yte).any() else None
                if seed == 0:
                    r[k]["ic95_f1"] = ic_bootstrap(yte, pt)
        r["cmap"] = {str(c): s for c, s in cmap.items()}
        out["barrido_m"]["todos" if m is None else str(m)] = r
    out["segundos_corrida"] = time.perf_counter() - t0
    return out


def main(escenario, nivel, seeds=SEEDS):
    dtr, ytr, calib, tests = datos(escenario, nivel)
    res = dict(escenario=escenario, nivel=nivel, n_train=len(dtr), n_calib=len(calib[0]),
               n_test={k: len(v[0]) for k, v in tests.items()}, corridas=[])
    for metodo in METODOS:
        for s in seeds:
            res["corridas"].append(corrida(metodo, s, dtr, ytr, calib, tests))
            print(escenario, nivel, metodo, s, "%.1fs" % res["corridas"][-1]["segundos_corrida"], flush=True)
    nombre = "e_B.json" if escenario == "B" else f"e_{escenario}_{nivel}.json"   # B no tiene niveles de dificultad
    json.dump(res, open(f"resultados/{nombre}", "w"), indent=1)


if __name__ == "__main__":
    esc, niv = sys.argv[1], sys.argv[2]
    seeds = [int(x) for x in sys.argv[3:]] or SEEDS
    main(esc, niv, seeds)
