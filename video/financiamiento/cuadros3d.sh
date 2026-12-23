#!/usr/bin/env bash
# Renderiza los cuadros 3D (unos 20 min con 4 núcleos). Uso: cuadros3d.sh TEXTURAS SALIDA
set -e; cd "$(dirname "$0")"; PY="${PYTHON:-python3}"
for e in tel frontal tab lap; do "$PY" escena3d.py $e "$1" "$2" 0 --spp 48 --res 125; done
"$PY" escena3d.py giro "$1" "$2" $(seq 0 38) $(seq 42 4 62) --spp 20 --res 80
"$PY" escena3d.py lente "$1" "$2" $(seq 0 29) --spp 20 --res 70
"$PY" escena3d.py canto "$1" "$2" $(seq 0 29) --spp 20 --res 70
"$PY" escena3d.py fila "$1" "$2" $(seq 0 2 60) --spp 24 --res 80
