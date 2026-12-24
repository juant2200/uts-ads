# Video: financiamiento por nómina

`out/` tiene el video (MP4, 1080x1920, 30 fps, 30 s) y tres artes (JPG, 1080x1920).

- Cuota, número de cuotas, teléfono y fechas: `film.py`, bloque "Textos y datos editables".
- Tomas, titulares y cortes: `anuncio.py`. Artes: `artes.py`. Música: `audio.py`.
- Equipos 3D animados: `equipos3d.py`. Wallpapers y luz de estudio: `fondos.py`.

Cambiar textos o montos no exige repetir el 3D si se conserva la carpeta de cuadros (no se guarda en git).

```bash
pip install -r requirements.txt
./cuadros3d.sh "$PWD/texturas" "$PWD/cuadros"   # 3D: unos 30 min con 4 núcleos
./render.sh out
```

## Créditos
- Wallpapers: originales, generados en `fondos.py`.
- Equipos 3D: modelos ilustrativos propios inspirados en cada línea, sin logotipos ni fotos de los fabricantes. iPhone, iPad, MacBook, Galaxy, Samsung, Hyundai y TCL son marcas de sus dueños.
- Música y efectos: originales, en `audio.py` (`audio.py salida.wav fiesta` o `calle`). Requiere `apt install fluidsynth fluid-soundfont-gm`; instrumentos FluidR3 GM de Frank Wen, licencia MIT.
- Logo: extraído del banner de United Mobile (`logo.py`).
- `vendor/`: módulos de [Cinetic Studio](https://github.com/Leonxlnx/cinetic), licencia MIT (`vendor/LICENSE.txt`).
- Tipografía: Inter, SIL Open Font License 1.1.
- Condiciones: tomadas de `index.html`. El equipo de RD$ 35,000 es un ejemplo ilustrativo: 11 cuotas de RD$ 2,917 y una última de RD$ 2,913.
