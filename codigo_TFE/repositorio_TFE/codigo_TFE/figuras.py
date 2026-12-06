# -*- coding: utf-8 -*-
"""
Figuras del TFE (matplotlib). Cada funcion devuelve la figura; guardar con fig.savefig(...).
Lee los JSON de resultados/ generados por experimento.py y medir_recursos.py.
"""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.ticker import FuncFormatter

AQUI = os.path.dirname(os.path.abspath(__file__))
NIVELES = ["base", "media", "alta"]
METODOS = ["kmeans_tfidf", "kmeans_lsa_sil", "nmf", "lda", "hdbscan_lsa"]
NOMBRE = {"kmeans_tfidf": "K-Means (TF-IDF)", "kmeans_lsa_sil": "K-Means (LSA, k por silueta)",
          "nmf": "NMF (TF-IDF)", "lda": "LDA (conteos)", "hdbscan_lsa": "LSA + HDBSCAN"}
COL = {"kmeans_tfidf": "#0072B2", "kmeans_lsa_sil": "#56B4E9", "nmf": "#009E73", "lda": "#E69F00", "hdbscan_lsa": "#CC79A7"}
MARK = {"kmeans_tfidf": "o", "kmeans_lsa_sil": "s", "nmf": "^", "lda": "D", "hdbscan_lsa": "v"}
SERIES = ["PQRSD", "CERT.", "ACTOS", "CONTR.", "HACIENDA", "PLANEAC.", "TALENTO", "SOCIAL", "CONCEJO", "CONTROL"]
GRIS = "#6b6b6b"


def estilo(base=9):
    plt.rcParams.update({"font.size": base, "axes.labelsize": base, "axes.titlesize": base, "axes.titleweight": "normal",
                         "axes.titlelocation": "left", "legend.fontsize": base - 1.5, "legend.frameon": False,
                         "xtick.labelsize": base - 1, "ytick.labelsize": base - 1, "axes.spines.top": False,
                         "axes.spines.right": False, "xtick.direction": "out", "ytick.direction": "out",
                         "savefig.dpi": 300, "savefig.bbox": "tight", "pdf.fonttype": 42, "font.family": "DejaVu Sans"})


def coma(v, _=None):
    return f"{v:.2f}".replace(".", ",")


def cargar():
    R = {}
    for esc in ("A", "D"):
        for n in NIVELES:
            R[(esc, n)] = json.load(open(os.path.join(AQUI, "resultados", f"e_{esc}_{n}.json")))
    R[("B", "-")] = json.load(open(os.path.join(AQUI, "resultados", "e_B.json")))
    return R


def serie(R, esc, niv, met, test, campo, m="5"):
    v = [c["barrido_m"][m][test][campo] for c in R[(esc, niv)]["corridas"] if c["metodo"] == met]
    return np.array(v, dtype=float)


def f1_niveles(R):
    estilo(); fig, ax = plt.subplots(figsize=(6.2, 3.3))
    x = np.arange(3)
    for i, m in enumerate(METODOS):
        mu = [serie(R, "A", n, m, "propio", "f1_macro").mean() for n in NIVELES]
        sd = [serie(R, "A", n, m, "propio", "f1_macro").std(ddof=1) for n in NIVELES]
        ax.errorbar(x + (i - 2) * 0.03, mu, yerr=sd, color=COL[m], marker=MARK[m], ms=5, lw=1.4, capsize=2, label=NOMBRE[m])
    ax.axhline(0.85, color=GRIS, ls="--", lw=1)
    ax.text(2.18, 0.85, "umbral 0,85", va="center", ha="left", color=GRIS, fontsize=7.5)
    ax.set_xticks(x); ax.set_xticklabels(["base", "media", "alta"]); ax.set_xlim(-0.2, 2.65)
    ax.set_xlabel("Nivel de dificultad del corpus sintético A"); ax.set_ylabel("F1-macro en prueba (media ± d.t., 5 semillas)")
    ax.yaxis.set_major_formatter(FuncFormatter(coma)); ax.set_ylim(0, 1.05)
    ax.legend(loc="lower left", ncol=1, fontsize=7.5)
    ax.set_title("El F1 cae con la dificultad y de forma distinta según el algoritmo")
    return fig


def generalizacion(R):
    estilo(); fig, axs = plt.subplots(1, 3, figsize=(6.4, 3.0), sharey=True)
    cfg = [("A", "propio", "Mismas plantillas\n(corpus A)"), ("A", "B", "Otro generador\n(corpus B)"), ("D", "pool1", "Frases disjuntas\n(corpus A, mitades)")]
    x = np.arange(3)
    for ax, (esc, test, tit) in zip(axs, cfg):
        for i, m in enumerate(METODOS):
            mu = [serie(R, esc, n, m, test, "f1_macro").mean() for n in NIVELES]
            ax.plot(x, mu, color=COL[m], marker=MARK[m], ms=4.5, lw=1.3)
        ax.axhline(0.85, color=GRIS, ls="--", lw=0.8)
        ax.set_xticks(x); ax.set_xticklabels(["base", "media", "alta"], fontsize=7.5); ax.set_xlim(-0.3, 2.3)
        ax.set_title(tit, fontsize=8)
        ax.yaxis.set_major_formatter(FuncFormatter(coma)); ax.set_ylim(0, 1.05)
    axs[0].set_ylabel("F1-macro (media de 5 semillas)")
    axs[1].set_xlabel("Nivel de dificultad del corpus de entrenamiento")
    h = [plt.Line2D([], [], color=COL[m], marker=MARK[m], ms=4.5, lw=1.3, label=NOMBRE[m]) for m in METODOS]
    fig.legend(handles=h, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.16), fontsize=7.5)
    return fig


def barrido_m(R):
    estilo(); fig, axs = plt.subplots(1, 3, figsize=(6.4, 2.9), sharey=True)
    ms = ["1", "2", "3", "5", "10", "20", "todos"]
    x = np.arange(len(ms))
    for ax, n in zip(axs, NIVELES):
        for m in METODOS:
            mu = [serie(R, "A", n, m, "propio", "f1_macro", mm).mean() for mm in ms]
            ax.plot(x, mu, color=COL[m], marker=MARK[m], ms=4, lw=1.2)
        ax.set_xticks(x); ax.set_xticklabels(ms, fontsize=7.5); ax.set_title(f"Nivel {n}", fontsize=8)
        ax.yaxis.set_major_formatter(FuncFormatter(coma)); ax.set_ylim(0, 1.05)
    axs[0].set_ylabel("F1-macro en prueba")
    axs[1].set_xlabel("Documentos examinados por el archivista en cada cluster (m)")
    h = [plt.Line2D([], [], color=COL[m], marker=MARK[m], ms=4, lw=1.2, label=NOMBRE[m]) for m in METODOS]
    fig.legend(handles=h, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.17), fontsize=7.5)
    return fig


def _conf(ax, M, titulo):
    M = np.array(M); P = M / M.sum(1, keepdims=True).clip(1)
    ax.imshow(P, cmap="Blues", vmin=0, vmax=1)
    for i in range(10):
        for j in range(10):
            if M[i, j]:
                ax.text(j, i, str(M[i, j]), ha="center", va="center", fontsize=7.5, color="white" if P[i, j] > 0.55 else "black")
    ax.set_xticks(range(10)); ax.set_yticks(range(10))
    ax.set_xticklabels(SERIES, rotation=60, ha="right", fontsize=7.5); ax.set_yticklabels(SERIES, fontsize=7.5)
    ax.set_xlabel("Serie sugerida"); ax.set_title(titulo, fontsize=8)
    for s in ax.spines.values(): s.set_visible(False)


def confusion(R, metodo="kmeans_tfidf", semilla=0):
    estilo(); fig, axs = plt.subplots(1, 2, figsize=(6.6, 3.5))
    c = [c for c in R[("A", "alta")]["corridas"] if c["metodo"] == metodo and c["seed"] == semilla][0]
    _conf(axs[0], c["barrido_m"]["5"]["propio"]["confusion"], "Mismas plantillas (A, nivel alto)")
    c = [c for c in R[("D", "alta")]["corridas"] if c["metodo"] == metodo and c["seed"] == semilla][0]
    _conf(axs[1], c["barrido_m"]["5"]["pool1"]["confusion"], "Frases disjuntas (D, nivel alto)")
    axs[0].set_ylabel("Serie real")
    fig.tight_layout(); return fig


def riesgo(R):
    estilo(); fig, axs = plt.subplots(1, 3, figsize=(6.5, 2.7), sharey=True)
    y = np.arange(len(METODOS))[::-1]
    pares = [("A", "alta", "propio", "A (mismas plantillas)", "o", "#0072B2"), ("D", "alta", "pool1", "D (frases disjuntas)", "s", "#D55E00")]
    for ax, campo, tit in zip(axs, ["auroc", "cobertura", "precision_aceptados"],
                              ["AUROC de la confianza", "Cobertura (aceptados)", "Precisión de aceptados"]):
        for esc, niv, test, lab, mk, col in pares:
            vals = [np.nanmean(serie(R, esc, niv, m, test, campo)) if not np.all(np.isnan(serie(R, esc, niv, m, test, campo))) else np.nan for m in METODOS]
            ax.plot(vals, y, mk, color=col, ms=5, label=lab, ls="none")
        if campo == "precision_aceptados":
            ax.axvline(0.95, color=GRIS, ls="--", lw=0.8)
        ax.set_xlim(0, 1.05); ax.set_title(tit, fontsize=8); ax.xaxis.set_major_formatter(FuncFormatter(coma))
        ax.tick_params(axis="x", labelsize=7.5)
    axs[0].set_yticks(y); axs[0].set_yticklabels([NOMBRE[m] for m in METODOS], fontsize=7.5)
    axs[0].legend(loc="lower left", fontsize=7.5, bbox_to_anchor=(0.0, -0.45), ncol=2)
    return fig


def recursos():
    estilo(); rec = json.load(open(os.path.join(AQUI, "resultados", "recursos.json")))
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 3.3), gridspec_kw={"width_ratios": [1.25, 1]})
    et = [("t_vectorizacion", "Vectorización", "#999999"), ("t_lsa", "LSA", "#56B4E9"), ("t_modelo", "Ajuste del modelo", "#0072B2"), ("t_asignacion", "Asignación (muestra)", "#E69F00")]
    y = np.arange(len(METODOS))[::-1]
    left = np.zeros(len(METODOS))
    for k, lab, col in et:
        v = np.array([np.median([r[k] for r in rec if r["metodo"] == m and r["modo"] == "psutil"]) for m in METODOS])
        axs[0].barh(y, v, left=left, color=col, label=lab, height=0.6); left += v
    axs[0].set_yticks(y); axs[0].set_yticklabels([NOMBRE[m] for m in METODOS], fontsize=7.5)
    axs[0].set_xlabel("Entrenamiento total (s)")
    axs[0].xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
    axs[0].legend(fontsize=7.5, loc="upper center", ncol=2, bbox_to_anchor=(0.45, -0.22))
    for yy, tot in zip(y, left): axs[0].text(tot + 0.03, yy, f"{tot:.2f}".replace(".", ","), va="center", fontsize=7.5)
    axs[0].set_xlim(0, left.max() * 1.2)
    base = np.array([np.median([r["rss_base_mb"] for r in rec if r["metodo"] == m and r["modo"] == "psutil"]) for m in METODOS])
    pico = np.array([np.median([r["rss_pico_psutil_mb"] for r in rec if r["metodo"] == m and r["modo"] == "psutil"]) for m in METODOS])
    axs[1].barh(y, base, color="#bbbbbb", height=0.6, label="Línea base: intérprete,\nlibrerías y corpus")
    axs[1].barh(y, pico - base, left=base, color="#009E73", height=0.6, label="Incremento del pipeline")
    for yy, p in zip(y, pico): axs[1].text(p + 3, yy, f"{p:.0f}", va="center", fontsize=7.5)
    axs[1].set_yticks(y); axs[1].set_yticklabels([]); axs[1].set_xlim(0, 235)
    axs[1].set_xlabel("RSS máximo del proceso (MB)")
    axs[1].legend(fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.22))
    fig.tight_layout(); return fig


def caja(ax, x, y, w, h, texto, solido=True, fc="#DCEFE8", fs=7.5):
    """Caja redondeada con texto: trazo continuo y relleno si esta implementada; punteada y blanca si solo esta disenada."""
    if solido:
        parche = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.005,rounding_size=0.015", fc=fc, ec="#2b2b2b", lw=1)
    else:
        parche = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.005,rounding_size=0.015", fc="white", ec=GRIS, lw=1, ls=(0, (4, 2)))
    ax.add_patch(parche)
    ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", fontsize=fs, color="#2b2b2b" if solido else GRIS)


def flecha(ax, x0, y0, x1, y1):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=9, lw=1, color="#2b2b2b"))


def procedimiento():
    estilo(); fig, ax = plt.subplots(figsize=(6.6, 4.3)); ax.set_xlim(-0.02, 1.02); ax.set_ylim(0, 1.0); ax.axis("off")
    ax.text(0.0, 0.99, "a) Procedimiento EXPERIMENTAL (lo que se ejecutó)", fontsize=8.5, fontweight="bold", va="top")
    w = 0.17; gap = (1 - 5 * w) / 4; xs = [i * (w + gap) for i in range(5)]; h = 0.24; y = 0.62
    t1 = ["Corpus sintético:\n700 entrenam.\n200 calibración\n300 prueba", "Vectorización\nTF-IDF o conteos\n(+ LSA, 100 dim.)", "Modelo no\nsupervisado:\nclusters sin\netiquetas",
          "Archivista\nSIMULADO:\netiqueta m=5\ndocs por cluster", "Serie sugerida\n+ margen μ;\nmétricas con\netiquetas reales"]
    for x, t in zip(xs, t1): caja(ax, x, y, w, h, t, True, fs=7.5)
    for a, b in zip(xs[:-1], xs[1:]): flecha(ax, a + w, y + h / 2, b, y + h / 2)
    ax.text(0.0, 0.50, "b) Operación REAL propuesta (no implementada en este trabajo)", fontsize=8.5, fontweight="bold", va="top")
    t2 = ["Documento\nradicado\n(sin etiqueta)", "OCR y limpieza\ndel texto", "Vectorización y\nmodelo ya\nentrenado", "Categoría del\ncluster fijada\npor el archivista", "μ ≥ τ: sugerir\nμ < τ: revisión\nhumana"]
    y2 = 0.14
    for i, (x, t) in enumerate(zip(xs, t2)): caja(ax, x, y2, w, h, t, solido=(i == 2), fc="#DCEFE8", fs=7.5)
    for a, b in zip(xs[:-1], xs[1:]): flecha(ax, a + w, y2 + h / 2, b, y2 + h / 2)
    ax.text(0.0, 0.05, "Verde sólido: componente implementado y evaluado. Punteado: diseñado, no implementado.", fontsize=7.5, color=GRIS, va="top")
    return fig


def arquitectura():
    estilo(); fig, ax = plt.subplots(figsize=(6.6, 4.6)); ax.set_xlim(-0.02, 1.02); ax.set_ylim(-0.12, 1.06); ax.axis("off")
    capas = [
        ("Ingreso", 0.84, [("Radicación\n(formulario web)", False), ("Escaneo y\nOCR", False), ("Normalización\ndel texto", True)]),
        ("Inteligencia\nartificial", 0.60, [("Vectorización\nTF-IDF / LSA", True), ("Modelo no\nsupervisado\n(K-Means, NMF)", True), ("Confianza μ y\numbral τ calibrado", True)]),
        ("Validación\nhumana", 0.36, [("Cola de revisión\n(μ < τ)", False), ("Muestra por cluster\npara el archivista", False), ("Confirmar o corregir\nserie TRD", False)]),
        ("Datos y\ngobierno", 0.12, [("Base de datos\nde metadatos", False), ("Repositorio de\ndocumentos", False), ("TRD, auditoría\ny trazabilidad", False)]),
    ]
    for nom, y, cajas in capas:
        ax.text(0.0, y + 0.085, nom, fontsize=8, fontweight="bold", va="center")
        for i, (t, impl) in enumerate(cajas):
            caja(ax, 0.17 + i * 0.28, y, 0.25, 0.17, t, impl, fs=7.5)
    for y0, y1 in [(0.84, 0.77), (0.60, 0.53), (0.36, 0.29)]:
        flecha(ax, 0.5, y0, 0.5, y1)
    ax.add_patch(FancyBboxPatch((0.0, -0.1), 0.035, 0.04, boxstyle="round,pad=0.003", fc="#DCEFE8", ec="#2b2b2b", lw=1))
    ax.text(0.05, -0.08, "Implementado y evaluado", fontsize=7.5, va="center")
    ax.add_patch(FancyBboxPatch((0.45, -0.1), 0.035, 0.04, boxstyle="round,pad=0.003", fc="white", ec=GRIS, lw=1, ls=(0, (4, 2))))
    ax.text(0.50, -0.08, "Diseñado, no implementado", fontsize=7.5, va="center")
    return fig

if __name__ == "__main__":
    # Genera todas las figuras del trabajo en la carpeta figuras/
    carpeta = os.path.join(AQUI, "figuras")
    os.makedirs(carpeta, exist_ok=True)
    R = cargar()
    figs = {
        "fig_f1_niveles": f1_niveles(R),
        "fig_generalizacion": generalizacion(R),
        "fig_m": barrido_m(R),
        "fig_confusion": confusion(R),
        "fig_riesgo_cobertura": riesgo(R),
        "fig_recursos": recursos(),
        "fig_procedimiento": procedimiento(),
        "fig_arquitectura": arquitectura(),
    }
    for nombre, fig in figs.items():
        fig.savefig(os.path.join(carpeta, nombre + ".png"))
        plt.close(fig)
        print("guardada", nombre + ".png")
