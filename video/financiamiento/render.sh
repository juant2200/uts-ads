#!/usr/bin/env bash
# Usa los cuadros 3D de cuadros/ (se regeneran con cuadros3d.sh).
# Uso: ./render.sh [carpeta_salida]   (requiere ffmpeg y: pip install -r requirements.txt)
set -euo pipefail
cd "$(dirname "$0")"; OUT="$(realpath -m "${1:-out}")"; PY="${PYTHON:-python3}"; W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT; mkdir -p "$OUT"
for k in 0 1 2 3; do
  "$PY" -c "import film,stage,anuncio as a;stage.render(a.scene,'$W/$k.mp4',24,1080,1920,30,a.samples,.5,14,$((k*180)),$((k*180+180)),threads=1)" & pids[$k]=$!
done
for p in "${pids[@]}"; do wait "$p"; done
printf "file '%s'\n" "$W"/{0,1,2,3}.mp4 > "$W/l.txt"
"$PY" audio.py "$W/a0.wav"
ffmpeg -v error -y -i "$W/a0.wav" -af "loudnorm=I=-15:TP=-3:LRA=11,aresample=192000,alimiter=limit=0.7:level=false:attack=2:release=60,aresample=48000" "$W/a.wav"
ffmpeg -v error -y -f concat -safe 0 -i "$W/l.txt" -i "$W/a.wav" -map 0:v -map 1:a \
  -c:v libx264 -preset slow -crf 16 -maxrate 14M -bufsize 20M -profile:v high -level 4.1 -pix_fmt yuv420p -r 30 \
  -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -ar 48000 -c:a aac -b:a 256k -movflags +faststart "$OUT/uts-financiamiento-1080x1920-30fps.mp4"
"$PY" artes.py "$OUT"
