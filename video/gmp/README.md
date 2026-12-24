# Anuncio de Global Media Partners (GMP)

Video vertical de 24 s (1080x1920, 30 fps, MP4) y cinco publicaciones JPG en 1080x1350 y 1080x1920, con el estilo de @globalmedia.rd. Las pantallas aparecen siempre en su lugar real: la isla del dispensador, en estaciones United Petroleum (Punta Cana y El Higüero).

| Archivo | Qué hace |
|---|---|
| `base.py` | Logo GMP en vector (redibujado de las referencias), colores, iconos y anuncios de muestra |
| `totem3d.py` | Isla de estación con dispensador y pantalla en 3D (Blender/Cycles): escenas `heroe` y `fila` |
| `anuncio_gmp.py` | Montaje: escenas, textos y transiciones |
| `audio_gmp.py` | Música original, con los instrumentos de `../financiamiento/audio.py` |
| `artes_gmp.py` | Publicaciones fijas en dos formatos |
| `render.sh` | Genera todo en `out/` |

Las fotos `assets/estacion-*.webp` son material de GMP. Poppins y Michroma tienen licencia OFL.
Los datos (2 a 4 minutos, tipo de público) salen de la publicación «¿Por qué anunciarte en pantallas?» de GMP. Esa publicación dice 18 horas al día; aquí se usa 24 por indicación del cliente.
