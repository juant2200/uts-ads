"""Tres artes fijos 1080x1920 en JPG con los mismos renders del anuncio.  Uso: artes.py carpeta"""
from PIL import Image
from anuncio import *

def logo(c, y, w):
    h = w * LOGO.height() / LOGO.width(); c.drawImageRect(LOGO, sk.Rect.MakeXYWH(540 - w / 2, y, w, h), SO)
def placa_logo(c): c.drawRect(sk.Rect.MakeWH(W, 230), paint(NEGRO)); logo(c, 42, 410)
def pie(c, legal, claro):
    boton(c, 1660, .9)
    for i, s in enumerate(legal): text(c, s, 540, 1802 + 38 * i, 29, GRIS if claro else PALE, 1, "Medium")
def t(c, s, y, size, color=WHITE, grad=None, face="Bold"): golpe(c, s, y, size, 9, 0, color=color, grad=grad, z0=1, face=face)
APR = "Para empleados con 6 meses o más en empresas aliadas."

def precio(c):
    fondo(c, True); placa_logo(c); t(c, "Estrena celular.", 390, 92, TINTA); t(c, rd(CUOTA), 590, 200, grad=AZUL); t(c, "por quincena.", 700, 96, TINTA)
    pinta(c, "a15", x=330, y=1150, z=.62, sombra=.28); pinta(c, "a17", x=750, y=1150, z=.62, sombra=.28)
    pie(c, [f"Ejemplo: equipo de {rd(PRECIO)} en {N} quincenas; el monto varía.", APR, "Sujeto a aprobación. Imágenes ilustrativas."], True)
def cero(c):
    fondo(c, False); logo(c, 130, 460); t(c, "Tu próximo equipo con", 540, 76); t(c, "0%", 1050, 590, grad=HIELO)
    t(c, "de interés*", 1230, 156); t(c, f"{N} cuotas, directo de tu nómina.", 1350, 60, PALE, face="SemiBold")
    pie(c, [APR, "Sujeto a aprobación. *Salvo disposición expresa de la Gerencia General."], False)
def equipos(c):
    fondo(c, True); placa_logo(c); t(c, "Tú eliges.", 400, 150, grad=AZUL); t(c, "iPhone · Galaxy · MacBook · iPad", 490, 56, TINTA, face="SemiBold"); t(c, "Audífonos · Smart TV", 565, 56, TINTA, face="SemiBold")
    for e, x, y, z in (("tele", 540, 870, 1.0), ("lap", 600, 1140, .80), ("tab", 215, 1160, .46), ("ip18", 890, 1200, .56), ("s26", 720, 1230, .56), ("buds", 440, 1340, .50)): pinta(c, e, x=x, y=y, z=z, sombra=.26)
    pie(c, ["Pagas por nómina en 12 quincenas. Sujeto a aprobación.", "Imágenes ilustrativas. Las marcas son de sus respectivos dueños."], True)

for i, f in enumerate((precio, cero, equipos), 1):
    s = sk.Surface.MakeRaster(sk.ImageInfo.Make(W, HH, sk.kRGBA_8888_ColorType, sk.kPremul_AlphaType)); f(s.getCanvas())
    Image.fromarray(s.toarray(colorType=sk.kRGBA_8888_ColorType)[:, :, :3]).save(f"{sys.argv[1]}/uts-arte-{i}-{f.__name__}-1080x1920.jpg", quality=94, subsampling=0, dpi=(72, 72))
