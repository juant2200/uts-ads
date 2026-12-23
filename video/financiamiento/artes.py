"""Tres artes fijos 1080x1920 en JPG con los mismos renders del anuncio.  Uso: artes.py carpeta"""
from PIL import Image
from anuncio import *

def logo(c, y, w):
    h = w * LOGO.height() / LOGO.width(); c.drawImageRect(LOGO, sk.Rect.MakeXYWH(540 - w / 2, y, w, h), SO)
def pie(c, legal, y=1660, color=WHITE):
    boton(c, y, .9)
    for i, s in enumerate(legal): text(c, s, 540, y + 146 + 40 * i, 30, color, 1, "Medium")
APR = "Para empleados con 6 meses o más en empresas aliadas."

def precio(c):
    pinta(c, cuadro("heroe", 117)); velo(c, W, HH, .92, 0, 0, .42); velo(c, W, HH, 0, .94, .72, .9); velo(c, W, HH, .94, .94, .9, 1); logo(c, 70, 330)
    text(c, "Estrena celular por", 540, 292, 74, WHITE); text(c, rd(CUOTA), 540, 460, 196, WHITE); text(c, "por quincena", 540, 556, 84, PALE)
    pie(c, [f"Ejemplo: equipo de {rd(PRECIO)} en {N} quincenas. Sujeto a aprobación.", APR])
def cero(c):
    pinta(c, cuadro("cero", 48)); velo(c, W, HH, 0, .85, .6, .9); velo(c, W, HH, .85, .85, .9, 1); logo(c, 110, 460)
    text(c, "Tu próximo equipo con", 540, 520, 78, WHITE)
    text(c, "de interés*", 540, 1320, 146, WHITE); text(c, f"{N} cuotas, directo de tu nómina", 540, 1430, 60, PALE, 1, "SemiBold")
    pie(c, [APR, "Sujeto a aprobación. *Salvo disposición expresa de la Gerencia General."])
def equipos(c):
    pinta(c, cuadro("equipos", 48)); p = sk.Paint(); p.setShader(sk.GradientShader.MakeLinear([(0, 200), (0, 720)], [sk.Color(255, 255, 255, 160), sk.Color(255, 255, 255, 0)])); c.drawRect(sk.Rect.MakeWH(W, 720), p)
    c.drawRect(sk.Rect.MakeWH(W, 250), paint(NAVY)); logo(c, 48, 420)
    text(c, "Celular, tablet o laptop", 540, 410, 86, NAVY); text(c, "sin ir al banco", 540, 520, 104, (0, 96, 168))
    velo(c, W, HH, 0, .9, .7, .86); velo(c, W, HH, .9, .9, .86, 1)
    text(c, "Pagas por nómina en 12 quincenas", 540, 1490, 58, WHITE); pie(c, [APR, "Sujeto a aprobación."])

for i, f in enumerate((precio, cero, equipos), 1):
    s = sk.Surface.MakeRaster(sk.ImageInfo.Make(W, HH, sk.kRGBA_8888_ColorType, sk.kPremul_AlphaType)); f(s.getCanvas())
    Image.fromarray(s.toarray(colorType=sk.kRGBA_8888_ColorType)[:, :, :3]).save(f"{sys.argv[1]}/uts-arte-{i}-{f.__name__}-1080x1920.jpg", quality=94, subsampling=0, dpi=(72, 72))
