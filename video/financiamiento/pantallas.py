"""Pantallas de los equipos: fotos reales + interfaz mínima. Uso: pantallas.py carpeta"""
import sys
from film import *
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
F = {k: sk.Image.open(str(next((H / "fotos").glob(k + "*")))) for k in ("beach", "light", "forest", "coffee")}
SO = sk.SamplingOptions(sk.FilterMode.kLinear, sk.MipmapMode.kLinear)

def foto(c, k, w, h, fx=.5, fy=.5, z=1.0):
    """Recorte tipo 'cover', centrado en (fx, fy) de la foto."""
    im = F[k]; s = max(w / im.width(), h / im.height()) * z
    x = min(0, max(w - im.width() * s, w / 2 - fx * im.width() * s)); y = min(0, max(h - im.height() * s, h / 2 - fy * im.height() * s))
    c.drawImageRect(im, sk.Rect.MakeXYWH(x, y, im.width() * s, im.height() * s), SO)

def velo(c, w, h, a0, a1, y0=0.0, y1=1.0):
    p = sk.Paint(); p.setShader(sk.GradientShader.MakeLinear([(0, h * y0), (0, h * y1)], [sk.Color(4, 14, 34, int(a0 * 255)), sk.Color(4, 14, 34, int(a1 * 255))]))
    c.drawRect(sk.Rect.MakeXYWH(0, h * min(y0, y1), w, h * abs(y1 - y0)), p)

def estado(c, w, m=52, isla=False):
    text(c, "8:15", m + 6, 66, 36, WHITE, 1, "SemiBold", 0)
    if isla: c.drawRRect(rr(w / 2 - 98, 28, 196, 56, 28), paint((0, 0, 0)))
    else: c.drawCircle(w / 2, 54, 17, paint((0, 0, 0)))
    x = w - m - 54
    c.drawRRect(rr(x, 41, 50, 25, 8), paint(WHITE, .9, Style=sk.Paint.kStroke_Style, StrokeWidth=3)); c.drawRRect(rr(x + 5, 46, 33, 15, 4), paint(WHITE)); c.drawRRect(rr(x + 53, 49, 4, 9, 2), paint(WHITE, .9))
    for i in range(4): c.drawRRect(rr(x - 62 + i * 11, 65 - 8 - i * 5, 7, 8 + i * 5, 2), paint(WHITE))

def bloqueo(c, w=720, h=1600, reloj=1.0, isla=False):
    foto(c, "beach", w, h, .40, .5); velo(c, w, h, .30, 0, 0, .45); velo(c, w, h, 0, .35, .7, 1)
    estado(c, w, isla=isla)
    text(c, "viernes, 15 de enero", w / 2, 218, 40, WHITE, reloj, "Medium")
    text(c, "8:15", w / 2, 402, 200, WHITE, reloj, "SemiBold")
    c.drawRRect(rr(w / 2 - 110, h - 30, 220, 8, 4), paint(WHITE, .95))

def guarda(n, w, h, f):
    s = sk.Surface(w, h); f(s.getCanvas()); s.makeImageSnapshot().save(f"{OUT}/{n}.png")

def tableta(c):
    foto(c, "coffee", 1200, 1600, .62, .5); velo(c, 1200, 1600, .35, 0, 0, .4)
    text(c, "8:15", 600, 360, 230, WHITE, 1, "SemiBold"); text(c, "viernes, 15 de enero", 600, 140, 46, WHITE, 1, "Medium")

def laptop(c):
    foto(c, "forest", 1920, 1200, .5, .5); velo(c, 1920, 1200, 0, .4, .75, 1)
    c.drawRRect(rr(560, 1090, 800, 86, 26), paint(WHITE, .35))
    for i, k in enumerate(((0, 139, 207), (255, 42, 26), (37, 211, 102), (250, 190, 40), (255, 255, 255), (20, 41, 92), (130, 90, 230), (90, 100, 120))):
        c.drawRRect(rr(596 + i * 92, 1103, 60, 60, 15), paint(k))

def limpia(k, w, h, fx=.5, fy=.5): return lambda c: foto(c, k, w, h, fx, fy)

if __name__ == "__main__":
    guarda("iphone", 720, 1560, lambda c: bloqueo(c, 720, 1560, isla=True)); guarda("plegable", 1600, 1160, limpia("beach", 1600, 1160, .5, .6)); guarda("tele", 1920, 1080, limpia("forest", 1920, 1080))
    guarda("telefono", 720, 1600, bloqueo); guarda("tableta", 1200, 1600, tableta); guarda("laptop", 1920, 1200, laptop)
