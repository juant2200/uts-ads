"""Tres artes fijos 1080x1920 en JPG con los mismos renders del anuncio.  Uso: artes.py carpeta"""
from PIL import Image
from anuncio import *

def logo(c, y, w):
    h = w * LOGO.height() / LOGO.width(); c.drawImageRect(LOGO, sk.Rect.MakeXYWH(540 - w / 2, y, w, h), SO)
def placa_logo(c): c.drawRect(sk.Rect.MakeWH(W, 230), paint(NEGRO)); logo(c, 42, 410)
def pie(c, legal, claro):
    boton(c, 1660, .9)
    for i, s in enumerate(legal): text(c, s, 540, 1806 + 40 * i, 30, GRIS if claro else PALE, 1, "Medium")
def t(c, s, y, size, color=WHITE, grad=None, face="Bold"): golpe(c, s, y, size, 9, 0, color=color, grad=grad, z0=1, face=face)
APR = "Para empleados con 6 meses o más en empresas aliadas."

def precio(c):
    fondo(c, True); placa_logo(c); t(c, "Estrena celular.", 390, 92, TINTA); t(c, rd(CUOTA), 590, 200, grad=AZUL); t(c, "por quincena.", 700, 96, TINTA)
    pinta(c, "tel", y=1130, z=.72, sombra=.28)
    pie(c, [f"Ejemplo: equipo de {rd(PRECIO)} en {N} quincenas. Sujeto a aprobación.", APR], True)
def cero(c):
    fondo(c, False); logo(c, 130, 460); t(c, "Tu próximo equipo con", 540, 76); t(c, "0%", 1050, 590, grad=HIELO)
    t(c, "de interés*", 1230, 156); t(c, f"{N} cuotas, directo de tu nómina.", 1350, 60, PALE, face="SemiBold")
    pie(c, [APR, "Sujeto a aprobación. *Salvo disposición expresa de la Gerencia General."], False)
def equipos(c):
    fondo(c, True); placa_logo(c); t(c, "Celular. Tablet. Laptop.", 390, 84, TINTA); t(c, "Tú eliges.", 540, 150, grad=AZUL)
    for e, x, y, z in (("lap", 530, 960, 1.12), ("tab", 285, 1120, .62), ("tel", 815, 1145, .72)): pinta(c, e, x=x, y=y, z=z, sombra=.26)
    pie(c, ["Pagas por nómina en 12 quincenas. Sujeto a aprobación.", APR], True)

for i, f in enumerate((precio, cero, equipos), 1):
    s = sk.Surface.MakeRaster(sk.ImageInfo.Make(W, HH, sk.kRGBA_8888_ColorType, sk.kPremul_AlphaType)); f(s.getCanvas())
    Image.fromarray(s.toarray(colorType=sk.kRGBA_8888_ColorType)[:, :, :3]).save(f"{sys.argv[1]}/uts-arte-{i}-{f.__name__}-1080x1920.jpg", quality=94, subsampling=0, dpi=(72, 72))
