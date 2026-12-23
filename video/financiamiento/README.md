# Video: financiamiento por nómina

`out/` tiene el video (MP4, 1080x1920, 30 fps, 20 s) y tres artes (JPG, 1080x1920).

Para cambiar precio de ejemplo, teléfono o fechas, edita el bloque "Textos y datos editables" de `film.py`; los titulares están en el mismo archivo y los artes en `artes.py`.

```bash
pip install -r requirements.txt && ./render.sh out
```

## Créditos
- Música y efectos: originales, sintetizados en `audio.py`.
- Logo: extraído del banner de United Mobile (`logo.py`).
- `vendor/`: módulos de [Cinetic Studio](https://github.com/Leonxlnx/cinetic), licencia MIT (`vendor/LICENSE.txt`).
- Tipografía: Inter, SIL Open Font License 1.1.
- Condiciones: tomadas de `index.html`. El equipo de RD$ 24,000 es un ejemplo ilustrativo; celular y laptop son dibujos genéricos.
