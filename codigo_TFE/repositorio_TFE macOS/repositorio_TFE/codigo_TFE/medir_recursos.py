# -*- coding: utf-8 -*-
"""
Medicion de tiempo y memoria REAL del proceso (corrige la medicion con tracemalloc).

Uso:  python medir_recursos.py [METODO ...]            (por defecto, los cinco metodos)

Para cada metodo y repeticion se lanza un PROCESO HIJO NUEVO que:
  1. importa las librerias y genera el corpus A (nivel alta, 1000 docs) -> NO se cronometra
     y su memoria se registra como linea base (rss_base_mb);
  2. cronometra con time.perf_counter, por etapas:
        vectorizacion (TF-IDF o conteos, ajuste)   | lsa (ajuste, solo kmeans_lsa_sil y hdbscan_lsa)
        modelo (ajuste del estimador; incluye la busqueda de k por silueta en kmeans_lsa_sil)
        asignacion (muestra del archivista, m=5)   | calibracion (afinidad del conjunto de calibracion + umbral)
     entrenamiento_total = vectorizacion + lsa + modelo + asignacion   (preparacion + modelo)
     modelo_solo         = modelo
  3. cronometra la clasificacion de los 300 documentos de prueba, que INCLUYE vectorizar (transform),
     proyectar con LSA, calcular afinidades, puntajes por serie y margen.
El PROCESO PADRE muestrea el RSS del hijo (psutil, memory_info().rss) cada 2 ms y guarda el maximo;
el hijo informa ademas resource.getrusage(RUSAGE_SELF).ru_maxrss. Una repeticion extra se ejecuta
bajo /usr/bin/time -v (Maximum resident set size) y otra con tracemalloc para comparar.
"""
import sys, os, json, time, subprocess, threading, re, shutil, statistics

AQUI = os.path.dirname(os.path.abspath(__file__))


def hijo(metodo, nivel, usar_tracemalloc):
    import resource, psutil, numpy as np
    sys.path.insert(0, AQUI)
    import corpus_sintetico as cs
    from sklearn.model_selection import train_test_split
    from nucleo import Modelo, asignar_categorias, puntajes_serie, predecir, umbral
    d, y = cs.generar(100, seed=42, **cs.NIVELES[nivel]); y = np.array(y)
    dtr, dte, ytr, yte = train_test_split(d, y, test_size=0.3, random_state=7, stratify=y)
    dca, yca = cs.generar(20, seed=123, **cs.NIVELES[nivel]); yca = np.array(yca)
    p = psutil.Process()
    rss_base = p.memory_info().rss / 2**20
    if usar_tracemalloc:
        import tracemalloc; tracemalloc.start()
    pc = time.perf_counter
    mo = Modelo(metodo, 0).fit(dtr)
    t0 = pc(); cmap, _ = asignar_categorias(mo.labels_, ytr, 5, np.random.default_rng(0)); t_asig = pc() - t0
    t0 = pc(); Aca = mo.afinidad(dca); pc_, muc = predecir(puntajes_serie(Aca, cmap)); tau = umbral(muc, pc_ == yca); t_cal = pc() - t0
    t0 = pc(); A = mo.afinidad(dte); pred, mu = predecir(puntajes_serie(A, cmap)); t_clas = pc() - t0
    r = dict(metodo=metodo, nivel=nivel, rss_base_mb=rss_base, rss_final_mb=p.memory_info().rss / 2**20,
             ru_maxrss_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (2**20 if sys.platform == "darwin" else 1024),  # macOS: bytes; Linux: KiB
             t_vectorizacion=mo.t["vectorizacion"], t_lsa=mo.t["lsa"], t_modelo=mo.t["modelo"],
             t_asignacion=t_asig, t_calibracion=t_cal,
             t_entrenamiento_total=mo.t["vectorizacion"] + mo.t["lsa"] + mo.t["modelo"] + t_asig,
             t_clasificacion_300=t_clas, ms_por_documento=1000 * t_clas / len(dte),
             t_clas_vectorizacion=mo.tp["vectorizacion"], t_clas_lsa=mo.tp["lsa"], t_clas_afinidad=mo.tp["afinidad"],
             f1_control=float((pred == yte).mean()))
    if usar_tracemalloc:
        r["tracemalloc_pico_mb"] = tracemalloc.get_traced_memory()[1] / 2**20
    print("JSON" + json.dumps(r))


def lanzar(metodo, nivel, modo):
    import psutil
    cmd = [sys.executable, os.path.abspath(__file__), "--hijo", metodo, nivel] + (["--tracemalloc"] if modo == "tracemalloc" else [])
    if modo == "gnutime":
        cmd = ["/usr/bin/time", "-v"] + cmd
    env = dict(os.environ, PYTHONPATH=AQUI)
    pr = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)
    pico = 0.0
    if modo != "gnutime":
        proc = psutil.Process(pr.pid)
        while pr.poll() is None:
            try:
                pico = max(pico, proc.memory_info().rss / 2**20)
            except psutil.Error:
                break
            time.sleep(0.002)
    out, err = pr.communicate()
    reg = json.loads([l for l in out.splitlines() if l.startswith("JSON")][-1][4:])
    if modo == "gnutime":
        m = re.search(r"Maximum resident set size \(kbytes\): (\d+)", err)
        reg["gnu_time_maxrss_mb"] = int(m.group(1)) / 1024 if m else None
    else:
        reg["rss_pico_psutil_mb"] = pico
    reg["modo"] = modo
    return reg


def main(metodos, nivel="alta", reps=3):
    res = []
    for mt in metodos:
        for i in range(reps):
            res.append(lanzar(mt, nivel, "psutil")); print(mt, i, round(res[-1]["rss_pico_psutil_mb"]), "MB", round(res[-1]["t_entrenamiento_total"], 2), "s", flush=True)
        res.append(lanzar(mt, nivel, "tracemalloc"))
        if sys.platform.startswith("linux") and os.path.exists("/usr/bin/time"):
            try: res.append(lanzar(mt, nivel, "gnutime"))
            except Exception as e: print("gnutime no disponible:", e)
    json.dump(res, open(os.path.join(AQUI, "resultados", "recursos.json"), "w"), indent=1)
    return res


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--hijo":
        hijo(sys.argv[2], sys.argv[3], "--tracemalloc" in sys.argv)
    else:
        from nucleo import METODOS
        main(sys.argv[1:] or METODOS)
