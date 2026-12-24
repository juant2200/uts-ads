#!/usr/bin/env bash
# Anuncio de Global Media Partners.  Uso: [KEYS=cuadros GTX=texturas PYTHON=python3] ./render.sh [salida]   (requisitos: ../financiamiento/requirements.txt, ffmpeg, fluidsynth)
set -euo pipefail
cd "$(dirname "$0")"; OUT="$(realpath -m "${1:-out}")"; PY="${PYTHON:-python3}"; export GTX KEYS="${KEYS:-$PWD/cuadros}"; GTX="${GTX:-$PWD/texturas}"; W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT; mkdir -p "$OUT"
[ -f "$GTX/logo.png" ] || "$PY" base.py "$GTX"
for e in heroe fila; do [ -f "$KEYS/$e.json" ] || "$PY" totem3d.py $e "$GTX" "$KEYS" 0 89 --esquinas > /dev/null; "$PY" totem3d.py $e "$GTX" "$KEYS" 0 89 --res 56 --spp 10 > /dev/null; done      # se salta los cuadros que ya existen
for k in 0 1 2 3; do
  "$PY" -c "import anuncio_gmp as a,stage;stage.render(a.scene,'$W/$k.mp4',30,1080,1920,30,a.samples,.5,14,$((k*225)),$((k*225+225)),threads=1)" & pids[$k]=$!
done
for p in "${pids[@]}"; do wait "$p"; done
printf "file '%s'\n" "$W"/{0,1,2,3}.mp4 > "$W/l.txt"
"$PY" audio_gmp.py "$W/a0.wav"
ffmpeg -v error -y -i "$W/a0.wav" -af "loudnorm=I=-15:TP=-3:LRA=11,aresample=192000,alimiter=limit=0.7:level=false:attack=2:release=60,aresample=48000" "$W/a.wav"
ffmpeg -v error -y -f concat -safe 0 -i "$W/l.txt" -i "$W/a.wav" -map 0:v -map 1:a \
  -c:v libx264 -preset slow -crf 16 -maxrate 14M -bufsize 20M -profile:v high -level 4.1 -pix_fmt yuv420p -r 30 \
  -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -ar 48000 -c:a aac -b:a 256k -movflags +faststart "$OUT/gmp-anuncio-1080x1920-30fps.mp4"
"$PY" artes_gmp.py "$OUT"
