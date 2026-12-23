#!/usr/bin/env bash
# Renderiza los cuadros clave 3D (unos 45 min con 4 núcleos). Uso: cuadros3d.sh TEXTURAS SALIDA
set -e; cd "$(dirname "$0")"; PY="${PYTHON:-python3}"
"$PY" escena3d.py frente "$1" "$2" 0 --spp 48
"$PY" escena3d.py heroe "$1" "$2" $(seq 0 3 120) --spp 16
"$PY" escena3d.py equipos "$1" "$2" $(seq 0 4 100) --spp 16
"$PY" escena3d.py cero "$1" "$2" $(seq 0 4 84) --spp 16
