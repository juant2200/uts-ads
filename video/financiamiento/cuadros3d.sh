#!/usr/bin/env bash
# Regenera los cuadros 3D animados.  Uso: PYTHON=... ./cuadros3d.sh TEXTURAS CUADROS   (salta los que ya existen)
set -uo pipefail
cd "$(dirname "$0")"; T="${1:-texturas}"; K="${2:-cuadros}"; PY="${PYTHON:-python3}"; mkdir -p "$T" "$K"
[ -f "$T/portal.png" ] || "$PY" fondos.py "$T"
e() { "$PY" equipos3d.py "$1" "$T" "$K" 0 "$2" --res "${3:-64}" --spp "${4:-8}"; }
( e macros 59 70; e iphones 59; e buds 29; e tv 29 ) & ( e giro 59; e duo 44; e galaxy 44; e galaxya 29; e mac 44 ) & wait
