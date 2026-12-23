#!/usr/bin/env bash
# Renderiza los cuadros 3D (unos 30 min con 4 núcleos). Uso: cuadros3d.sh TEXTURAS SALIDA
set -e; cd "$(dirname "$0")"; PY="${PYTHON:-python3}"; T="$1"; O="$2"
productos() { for e in ip18 ip17 ip16 duo s26 s25 a17 a15 a10 buds tele tab lap; do "$PY" escena3d.py $e "$T" "$O" 0 --spp 40; done; "$PY" escena3d.py frontal "$T" "$O" 0 --spp 48 --res 125; }
tomas() { "$PY" escena3d.py lente "$T" "$O" $(seq 0 29) --spp 20 --res 70; "$PY" escena3d.py giro "$T" "$O" $(seq 0 38) $(seq 42 4 62) --spp 20 --res 75; "$PY" escena3d.py canto "$T" "$O" $(seq 0 29) --spp 20 --res 70; }
productos & a=$!; tomas & b=$!; wait $a; wait $b
