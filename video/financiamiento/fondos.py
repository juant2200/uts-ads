"""Wallpapers abstractos propios (capas de ondas) y mapa de luces de estudio.  Uso: fondos.py CARPETA"""
import sys
import cv2, numpy as np
import skia as sk
from film import text, paint, rr, WHITE
OUT = sys.argv[1] if len(sys.argv) > 1 else "."

PALETAS = dict(  # del fondo hacia el frente
    atardecer=[(24, 10, 60), (86, 22, 120), (196, 38, 120), (255, 92, 70), (255, 164, 74), (255, 220, 160)],
    oceano=[(4, 14, 48), (8, 44, 130), (0, 104, 230), (40, 170, 255), (140, 222, 255), (232, 248, 255)],
    violeta=[(14, 8, 44), (50, 24, 130), (104, 60, 230), (170, 110, 255), (232, 168, 255), (255, 226, 246)],
    aurora=[(4, 20, 40), (0, 70, 110), (0, 150, 160), (70, 214, 160), (190, 244, 150), (250, 255, 214)])
def ondas(w, h, pal, semilla=1, ang=-28, n=9, esc=1.0):
    """Capas de seda superpuestas: borde iluminado, cuerpo en degradado y sombra sobre la capa de atrás."""
    g = np.random.default_rng(semilla); P = (np.array(PALETAS[pal], "f4") / 255) ** 2.2
    y, x = np.mgrid[0:h, 0:w].astype("f4"); L = np.hypot(w, h); x = (x - w / 2) / L; y = (y - h / 2) / L
    a = np.radians(ang); u, v = x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a); u, v = u * esc, v * esc
    tono = lambda k: np.stack([np.interp(k, np.linspace(0, 1, len(P)), P[:, c]) for c in range(3)], -1).astype("f4")
    im = tono(np.clip(.10 + .25 * (v + .5), 0, 1))
    for k in range(n):
        q = k / (n - 1); f1, f2 = g.uniform(3, 6), g.uniform(7, 12); p1, p2 = g.uniform(0, 6.28, 2)
        borde = -.42 + .86 * q + .085 * np.sin(u * f1 + p1) + .030 * np.sin(u * f2 + p2)
        d = v - borde; m = np.clip(d * L / esc / 1.5 + .5, 0, 1)[..., None]
        im *= 1 - .55 * np.exp(-np.maximum(-d, 0) / .05)[..., None] * (1 - m)
        cuerpo = tono(np.clip(.12 + .80 * q + .30 * np.sin(u * 3.2 + p2) * .5 - d * 1.5, 0, 1))
        luz = np.exp(-np.maximum(d, 0) / .012)[..., None] * (.35 + .65 * np.clip(np.sin(u * 4 + p1), 0, 1))[..., None]
        im = im * (1 - m) + (cuerpo * (.72 + .5 * np.exp(-np.maximum(d, 0) / .10))[..., None] + .32 * luz) * m
    im = np.clip(im, 0, 1) ** (1 / 2.2) * 255 + g.normal(0, .8, (h, w, 1))
    return np.clip(im, 0, 255).astype("u1")

def lienzo(arr):
    s = sk.Surface(arr.shape[1], arr.shape[0]); c = s.getCanvas()
    c.drawImage(sk.Image.fromarray(np.ascontiguousarray(np.dstack([arr, np.full(arr.shape[:2], 255, "u1")])), sk.kRGBA_8888_ColorType), 0, 0); return s, c
def estado(c, w, isla):
    text(c, "9:41", 62, 72, 36, WHITE, 1, "SemiBold", 0); x = w - 110
    if isla: c.drawRRect(rr(w / 2 - 92, 30, 184, 54, 27), paint((0, 0, 0)))
    else: c.drawCircle(w / 2, 56, 15, paint((0, 0, 0)))
    c.drawRRect(rr(x, 47, 46, 23, 7), paint(WHITE, .9, Style=sk.Paint.kStroke_Style, StrokeWidth=2.5)); c.drawRRect(rr(x + 5, 52, 33, 13, 3.5), paint(WHITE))
    for i in range(4): c.drawRRect(rr(x - 56 + i * 10, 62 - i * 5, 6, 8 + i * 5, 2), paint(WHITE))
def bloqueo(w, h, pal, sem, isla):
    s, c = lienzo(ondas(w, h, pal, sem)); estado(c, w, isla)
    text(c, "viernes, 15 de enero", w / 2, 208, 38, WHITE, .95, "Medium"); text(c, "9:41", w / 2, 380, 188, WHITE, .96, "SemiBold")
    c.drawRRect(rr(w / 2 - 105, h - 28, 210, 7, 3.5), paint(WHITE, .95)); return s
def escritorio():
    s, c = lienzo(ondas(1920, 1200, "violeta", 8, -14)); c.drawRect(sk.Rect.MakeWH(1920, 40), paint(WHITE, .16))
    c.drawRRect(rr(600, 1096, 720, 80, 24), paint(WHITE, .28)); c.drawRRect(rr(600, 1096, 720, 80, 24), paint(WHITE, .45, Style=sk.Paint.kStroke_Style, StrokeWidth=1.5))
    for i, (a, b) in enumerate((((90, 200, 250), (0, 122, 255)), ((100, 230, 140), (30, 180, 90)), ((255, 190, 90), (255, 120, 40)), ((255, 130, 150), (250, 50, 90)), ((190, 150, 255), (110, 80, 240)), ((250, 250, 252), (205, 208, 216)), ((90, 94, 106), (34, 36, 44)), ((255, 226, 110), (250, 180, 20)))):
        p = sk.Paint(AntiAlias=True); p.setShader(sk.GradientShader.MakeLinear([(0, 1108), (0, 1164)], [sk.Color(*a), sk.Color(*b)])); c.drawRRect(rr(628 + i * 85, 1108, 56, 56, 14), p)
    return s

def estudio(base):
    """Panorama HDR: cajas de luz suaves sobre un ciclo oscuro o claro."""
    H, W = 512, 1024; v, u = np.mgrid[0:H, 0:W].astype("f4"); az = u / W * 360 - 180; el = 90 - v / H * 180
    im = np.full((H, W, 3), base, "f4") * (0.55 + .45 * np.clip((el + 90) / 180, 0, 1))[..., None]
    caja = lambda a0, e0, wa, he, k, col, s=5: (1 / (1 + np.exp((np.abs((az - a0 + 180) % 360 - 180) - wa) / s)) / (1 + np.exp((np.abs(el - e0) - he) / s)))[..., None] * k * np.array(col, "f4")
    for a in ((-62, 22, 13, 42, 9, (1, .98, .95)), (58, 12, 7, 52, 7, (.88, .94, 1)), (0, 74, 60, 9, 6, (1, 1, 1)), (150, 20, 22, 34, 8, (1, .97, .93)), (-140, 5, 8, 50, 6, (.86, .92, 1)), (0, -60, 70, 10, .8, (.8, .88, 1))): im += caja(*a)
    return im
if __name__ == "__main__":
    g = lambda n, s: s.makeImageSnapshot().save(f"{OUT}/{n}.png")
    g("iphone", bloqueo(720, 1540, "atardecer", 3, True)); g("galaxy", bloqueo(720, 1540, "oceano", 5, False)); g("mac", escritorio())
    for n, a in (("ipad", (1200, 1600, "aurora", 4, -30)), ("duo", (1700, 1200, "oceano", 11, -22)), ("tv", (1920, 1080, "atardecer", 21, -16)), ("portal", (1080, 1920, "oceano", 5, -28))): cv2.imwrite(f"{OUT}/{n}.png", ondas(*a)[:, :, ::-1])
    cv2.imwrite(f"{OUT}/oscuro.hdr", estudio(.05)[:, :, ::-1]); cv2.imwrite(f"{OUT}/claro.hdr", estudio(.42)[:, :, ::-1])
