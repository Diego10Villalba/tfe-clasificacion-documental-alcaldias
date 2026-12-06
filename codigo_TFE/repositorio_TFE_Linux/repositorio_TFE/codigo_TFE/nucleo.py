# -*- coding: utf-8 -*-
"""
Nucleo del piloto: modelos no supervisados + asignacion de categorias por muestra
del archivista + confianza comun (margen relativo) + umbral calibrado + metricas.
Todos los modelos exponen la misma interfaz:
    m = Modelo(metodo, seed); m.fit(docs); m.afinidad(docs) -> matriz (n_docs x n_clusters) >= 0
"""
import time
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.decomposition import TruncatedSVD, NMF, LatentDirichletAllocation
from sklearn.preprocessing import Normalizer
from sklearn.cluster import KMeans, HDBSCAN
from sklearn.metrics import (adjusted_rand_score, normalized_mutual_info_score, f1_score,
                             accuracy_score, silhouette_score, roc_auc_score, confusion_matrix)
from sklearn.metrics.pairwise import euclidean_distances

METODOS = ["kmeans_tfidf", "kmeans_lsa_sil", "nmf", "lda", "hdbscan_lsa"]
K_ORACULO = 10          # numero de series de la TRD simulada (solo para kmeans_tfidf, nmf y lda)
LSA_DIM = 100
RANGO_K = range(4, 21)  # busqueda de k por silueta (kmeans_lsa_sil)
N_SERIES = 10


def _tfidf():
    return TfidfVectorizer(sublinear_tf=True, ngram_range=(1, 2), min_df=3, max_df=0.6, strip_accents="unicode")


def _conteos():
    return CountVectorizer(ngram_range=(1, 1), min_df=3, max_df=0.6, strip_accents="unicode")


class Modelo:
    def __init__(self, metodo, seed=0):
        assert metodo in METODOS
        self.metodo, self.seed = metodo, seed
        self.t = {}      # tiempos de entrenamiento por etapa (s)
        self.tp = {}     # tiempos de inferencia por etapa (s)

    # ---------------- ajuste ----------------
    def fit(self, docs):
        pc = time.perf_counter
        t0 = pc()
        self.vec = _conteos() if self.metodo == "lda" else _tfidf()
        X = self.vec.fit_transform(docs)
        self.t["vectorizacion"] = pc() - t0
        self.t["lsa"] = 0.0
        F = X
        if self.metodo in ("kmeans_lsa_sil", "hdbscan_lsa"):
            t0 = pc()
            self.svd = TruncatedSVD(n_components=min(LSA_DIM, X.shape[1] - 1), random_state=self.seed)
            self.norm = Normalizer(copy=False)
            F = self.norm.fit_transform(self.svd.fit_transform(X))
            self.t["lsa"] = pc() - t0
        t0 = pc()
        if self.metodo == "kmeans_tfidf":
            self.km = KMeans(n_clusters=K_ORACULO, n_init=10, random_state=self.seed).fit(F)
            self.C = self.km.cluster_centers_; self.labels_ = self.km.labels_
        elif self.metodo == "kmeans_lsa_sil":
            mejor, mejor_s = None, -2
            self.sil = {}
            for k in RANGO_K:
                km = KMeans(n_clusters=k, n_init=5, random_state=self.seed).fit(F)
                s = silhouette_score(F, km.labels_)
                self.sil[k] = float(s)
                if s > mejor_s: mejor, mejor_s = km, s
            self.km = mejor; self.C = mejor.cluster_centers_; self.labels_ = mejor.labels_
        elif self.metodo == "nmf":
            self.nmf = NMF(n_components=K_ORACULO, init="nndsvda", max_iter=500, random_state=self.seed)
            W = self.nmf.fit_transform(F); self.labels_ = W.argmax(1)
        elif self.metodo == "lda":
            self.lda = LatentDirichletAllocation(n_components=K_ORACULO, learning_method="batch",
                                                 max_iter=30, random_state=self.seed)
            W = self.lda.fit_transform(F); self.labels_ = W.argmax(1)
        elif self.metodo == "hdbscan_lsa":
            h = HDBSCAN(min_cluster_size=15, copy=True).fit(F)
            self.labels_ = h.labels_
            ids = sorted(set(self.labels_) - {-1})
            self.ids_hdb = ids
            self.C = np.vstack([F[self.labels_ == c].mean(0) for c in ids]) if ids else np.zeros((1, F.shape[1]))
            # reindexar para que los clusters sean 0..K-1 y el ruido siga siendo -1
            remap = {c: i for i, c in enumerate(ids)}
            self.labels_ = np.array([remap.get(c, -1) for c in self.labels_])
        self.t["modelo"] = pc() - t0
        self.n_clusters = int(len(set(self.labels_) - {-1}))
        self.n_ruido = int((self.labels_ == -1).sum())
        return self

    # ---------------- inferencia ----------------
    def _features(self, docs):
        pc = time.perf_counter
        t0 = pc(); X = self.vec.transform(docs); self.tp["vectorizacion"] = pc() - t0
        self.tp["lsa"] = 0.0
        if self.metodo in ("kmeans_lsa_sil", "hdbscan_lsa"):
            t0 = pc(); X = self.norm.transform(self.svd.transform(X)); self.tp["lsa"] = pc() - t0
        return X

    def afinidad(self, docs):
        """Afinidad no negativa de cada documento con cada cluster.
        K-Means: 1 - d^2/2 (recortada a 0); NMF: pesos W; LDA: mezcla de topicos;
        HDBSCAN: coseno con el centroide. Las escalas NO son comparables entre algoritmos."""
        F = self._features(docs)
        pc = time.perf_counter; t0 = pc()
        if self.metodo in ("kmeans_tfidf", "kmeans_lsa_sil"):
            A = np.clip(1.0 - euclidean_distances(F, self.C, squared=True) / 2.0, 0, None)
        elif self.metodo == "nmf":
            A = self.nmf.transform(F)
        elif self.metodo == "lda":
            A = self.lda.transform(F)
        else:
            Fd = F if isinstance(F, np.ndarray) else F.toarray()
            nc = np.linalg.norm(self.C, axis=1) + 1e-12
            A = np.clip(Fd @ self.C.T / nc, 0, None)
        self.tp["afinidad"] = pc() - t0
        return np.asarray(A)


# ---------------- asignacion cluster -> categoria (archivista) ----------------
def asignar_categorias(labels_tr, y_tr, m, rng):
    """Simula al archivista: examina m documentos al azar de cada cluster y asigna la
    serie mayoritaria de ESA muestra. m=None -> examina todos (cota superior, no realista).
    Devuelve (dict cluster->serie, n_documentos_examinados)."""
    cmap, n_exam = {}, 0
    y_tr = np.asarray(y_tr)
    for c in sorted(set(labels_tr) - {-1}):
        idx = np.where(labels_tr == c)[0]
        if m is not None and len(idx) > m:
            idx = rng.choice(idx, size=m, replace=False)
        n_exam += len(idx)
        vals, cnt = np.unique(y_tr[idx], return_counts=True)
        cmap[int(c)] = int(vals[cnt.argmax()])
    return cmap, n_exam


def puntajes_serie(A, cmap, n_series=N_SERIES):
    S = np.zeros((A.shape[0], n_series))
    for c, s in cmap.items():
        S[:, s] = np.maximum(S[:, s], A[:, c])
    return S


def predecir(S):
    """Serie sugerida y confianza = margen relativo entre las dos series con mayor puntaje:
    mu = (a1 - a2) / (a1 + a2). Es adimensional y esta en [0,1] para cualquier algoritmo."""
    o = np.sort(S, axis=1)[:, ::-1]
    a1, a2 = o[:, 0], o[:, 1]
    mu = (a1 - a2) / (a1 + a2 + 1e-12)
    pred = S.argmax(1)
    pred[S.max(1) <= 0] = -1       # sin afinidad con ninguna serie -> sin sugerencia
    return pred, mu


def umbral(mu, ok, objetivo=0.95, min_n=20):
    """Menor tau (mayor cobertura) tal que los documentos con mu >= tau tienen precision >= objetivo
    y al menos min_n documentos aceptados. Se calcula en un conjunto de CALIBRACION separado.
    Devuelve np.inf si no existe (el sistema enviaria todo a revision)."""
    o = np.argsort(-mu, kind="stable")
    mu_s, ok_s = mu[o], np.asarray(ok)[o].astype(float)
    prec = np.cumsum(ok_s) / np.arange(1, len(ok_s) + 1)
    cand = [i for i in range(min_n - 1, len(ok_s)) if prec[i] >= objetivo and (i + 1 == len(ok_s) or mu_s[i] > mu_s[i + 1])]
    return float(mu_s[cand[-1]]) if cand else float("inf")


def evalua_umbral(mu, ok, tau):
    ok = np.asarray(ok).astype(bool)
    acept = mu >= tau
    cob = float(acept.mean())
    prec = float(ok[acept].mean()) if acept.any() else float("nan")
    try:
        auroc = float(roc_auc_score(ok, mu)) if 0 < ok.sum() < len(ok) else float("nan")
    except ValueError:
        auroc = float("nan")
    return dict(cobertura=cob, precision_aceptados=prec, auroc=auroc,
                revision=float(1 - cob), errores_en_revision=float((~ok & ~acept).sum() / max((~ok).sum(), 1)))


def metricas(y, cl_pred, pred):
    y = np.asarray(y)
    return dict(f1_macro=float(f1_score(y, pred, average="macro", labels=list(range(N_SERIES)), zero_division=0)),
                accuracy=float(accuracy_score(y, pred)),
                ari=float(adjusted_rand_score(y, cl_pred)),
                nmi=float(normalized_mutual_info_score(y, cl_pred)))
