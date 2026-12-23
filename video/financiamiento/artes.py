"""Tres artes fijos 1080x1920 en JPG con los mismos equipos y componentes del anuncio.  Uso: artes.py carpeta"""
from PIL import Image
from anuncio import *
F = 9                                        # reloj ya terminado: todo en su sitio
APR = "Para empleados con 6 meses o más en empresas aliadas."
def pie(c, legal, claro):
    boton(c, 1640, .92, 1)
    for i, s in enumerate(legal): text(c, s, 540, 1786 + 40 * i, 29, GRIS if claro else (190, 200, 218), 1, "Medium")
def precio(c):
    fondo(c, False, "tv", 0, 1.1); logo(c, False, 96, 300); titulo(c, "Estrena celular.", 400, 124, F, 0); pinta(c, "iphones", 59, 540, 800, .86)
    text(c, rd(CUOTA), 540, 1330, 176, WHITE); text(c, "por quincena", 540, 1424, 76, WHITE, 1, "SemiBold")
    pie(c, [f"Ejemplo: equipo de {rd(PRECIO)} en {N} quincenas. El monto varía.", APR + " Sujeto a aprobación.", "Imágenes ilustrativas."], False)
def cero(c):
    fondo(c, False, "duo", 0, 1.1); logo(c, False, 96, 300); titulo(c, "Tu próximo equipo con", 440, 84, F, 0); P = ink("0%", 640, "Bold").path; c.save(); c.translate(540, 1010)
    p = paint(WHITE); m = sk.Matrix(); m.setScale(1.1, .8); m.postTranslate(-640, -800); p.setShader(tex("portal").makeShader(sk.TileMode.kMirror, sk.TileMode.kMirror, SO, m)); c.drawPath(P, p); c.drawPath(P, paint(WHITE, .30, Style=sk.Paint.kStroke_Style, StrokeWidth=2)); c.restore()
    titulo(c, "de interés*", 1200, 160, F, 0); chip(c, f"{N} cuotas, directo de tu nómina", 540, 1350, F, 0, False, 48); pie(c, [APR, "Sujeto a aprobación. *Salvo disposición expresa de la Gerencia General."], False)
def equipos(c):
    fondo(c, True, "duo"); logo(c, True, 70, 260); titulo(c, "Tú eliges.", 280, 140, F, 0, gr=AZUL); c.save(); c.translate(540, 0); c.scale(.92, .92); c.translate(-540, -150); bento(c, F, 0); c.restore()
    pie(c, ["Pagas por nómina en 12 quincenas. Sujeto a aprobación.", "Imágenes ilustrativas. Las marcas son de sus respectivos dueños."], True)
for i, f in enumerate((precio, cero, equipos), 1):
    s = sk.Surface.MakeRaster(sk.ImageInfo.Make(W, HH, sk.kRGBA_8888_ColorType, sk.kPremul_AlphaType)); f(s.getCanvas())
    Image.fromarray(s.toarray(colorType=sk.kRGBA_8888_ColorType)[:, :, :3]).save(f"{sys.argv[1]}/uts-arte-{i}-{f.__name__}-1080x1920.jpg", quality=94, subsampling=0, dpi=(72, 72))
