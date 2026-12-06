# Clasificación no supervisada de documentos para la radicación en entidades públicas pequeñas de Colombia

Código, resultados y procedimiento de reproducción del Trabajo Fin de Estudios (Máster en Inteligencia Artificial, UNIR) de Diego Alexander Villalba Rozo.

El trabajo es un **piloto experimental sobre datos sintéticos**: compara cinco procedimientos no supervisados (K-Means con TF-IDF, K-Means con LSA, NMF, LDA y LSA+HDBSCAN) para sugerir la serie documental de la TRD a un documento radicado, con asignación de categorías por muestra de un archivista (simulado) y un margen de confianza con umbral calibrado. **No usa documentos reales** ni evalúa usuarios. LSA+HDBSCAN no es BERTopic.

## Estructura

```
codigo_TFE/
├── corpus_sintetico.py   # generador del corpus A y D (documentos sintéticos de una alcaldía)
├── corpus_b.py           # segundo generador independiente (corpus B)
├── nucleo.py             # algoritmos, asignación por muestra, confianza, umbral y métricas
├── experimento.py        # ejecuta un escenario (A, D o B) y un nivel de dificultad
├── medir_recursos.py     # tiempo y memoria en procesos hijos independientes (solo Linux)
├── agregar.py            # une los resultados en CSV
├── tablas.py             # tablas del documento a partir de los resultados
├── figuras.py            # figuras del documento (PNG en figuras/)
├── ejecutar_todo.sh      # ejecuta todo y verifica
├── verificar.py          # compara resultados nuevos con los de referencia
└── resultados/           # resultados de la ejecución usada en el documento
```

## Requisitos

Python 3.13 (probado con 3.13.18) y las librerías de `requirements.txt`:

```
pip install -r requirements.txt
```

La medición de memoria usa el módulo `resource`: funciona en Linux (donde se hizo la ejecución del documento) y en macOS. No funciona en Windows. Se necesitan unas 2 CPU y menos de 1 GB de RAM.

## Reproducción

Desde la carpeta `codigo_TFE/`:

```
mkdir -p resultados
for esc in A D; do for niv in base media alta; do
    python experimento.py $esc $niv
done; done
python experimento.py B base
python medir_recursos.py
python agregar.py
python tablas.py
python figuras.py
```

La ejecución completa (175 corridas con el barrido de m) tardó unos 5 minutos en una máquina de 2 CPU. Los corpus no se distribuyen como archivos: se regeneran de forma determinista con las semillas 0 a 4 (detalle en el Anexo A del documento).

## Ejecución rápida (macOS o Linux)

```
cd codigo_TFE
python3.13 -m venv ../.venv && source ../.venv/bin/activate
pip install -r ../requirements.txt
bash ejecutar_todo.sh
```

El script ejecuta todo el procedimiento y, al final, `verificar.py` compara los resultados nuevos con los de `resultados_referencia/` (copia de los resultados incluidos en el repositorio).

## Qué esperar al reproducir

- Las métricas de calidad (F1, ARI, NMI, confianza) son **idénticas** a las de `resultados/`, porque los corpus y los algoritmos son deterministas con semilla fija.
- Los **tiempos y la memoria** (`recursos.json`) varían según la máquina; los valores del documento corresponden a un Linux con 2 CPU (Xeon 2,10 GHz).

## Limitaciones

Todos los resultados son sobre datos sintéticos; el archivista es simulado y no comete errores; no hay evaluación con usuarios ni con documentos reales.
