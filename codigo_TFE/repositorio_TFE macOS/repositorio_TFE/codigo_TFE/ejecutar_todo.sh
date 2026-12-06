#!/usr/bin/env bash
# Ejecuta todo el procedimiento y compara con los resultados de referencia.
# Uso (desde la carpeta codigo_TFE, con el entorno virtual activado):  bash ejecutar_todo.sh
set -e
cd "$(dirname "$0")"
INICIO=$(date +%s)

# Guarda los resultados incluidos en el repositorio como referencia (solo la primera vez)
if [ ! -d resultados_referencia ]; then cp -R resultados resultados_referencia; fi
mkdir -p resultados

for esc in A D; do
  for niv in base media alta; do
    echo "== Escenario $esc, nivel $niv =="
    python experimento.py $esc $niv
  done
done
echo "== Escenario B =="
python experimento.py B base
echo "== Tiempo y memoria =="
python medir_recursos.py
echo "== Agregacion, tablas y figuras =="
python agregar.py
python tablas.py
python figuras.py
echo "== Verificacion =="
python verificar.py
echo "Terminado en $(( $(date +%s) - INICIO )) segundos."
