# Anuncio de Global Media Partners (GMP)

Video vertical de 34 s (1080x1920, 30 fps, MP4) y seis publicaciones JPG en 1080x1350 y 1080x1920, con el estilo de @globalmedia.rd. Las pantallas aparecen siempre en su lugar real: la isla del dispensador, en estaciones United Petroleum (Punta Cana y El Higüero).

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

## Logos de clientes

Poner el PNG sin fondo en `assets/logos/` con el nombre `grupo-puntacana.png`, `wendys.png` o `vista-cana.png` y correr `render.sh`: reemplaza al nombre en letras en el video y en las publicaciones. `united-petroleum.png` se sacó de una foto pequeña; conviene cambiarlo por el original.

## Clientes

`clientes.py CARPETA_FOTOS` saca de las fotos reales los anuncios y logos originales de los clientes y los deja en `assets/clientes/`. El orden y el encuadre de cada uno están en `CLIENTES` (`anuncio_gmp.py`).

Pantallas: 5 en estaciones United Petroleum, 4 en Punta Cana y 1 en El Higüero, Santo Domingo.

`artes_clientes.py out/clientes` crea una publicación por cliente en 1080x1350 y 1080x1920.

## Versión con fotos reales (la vigente)

`render_real.sh` saca el video y las publicaciones con `anuncio_real.py` y `artes_reales.py`: fotos de las estaciones a pantalla completa, sin escenas 3D. Las fotos se mejoran con Real-ESRGAN (`mejora_ia.py` las deja en `assets/ia/`; después se corre `corrige_foto4.py`, que pone el anuncio bien escrito en la foto 4).
