"""Tres artes fijos 1080x1920 en JPG, con la misma gráfica del video."""
import sys
from PIL import Image
from film import *

def logo(c, y, w):
    h = w * LOGO.height() / LOGO.width()
    c.drawImageRect(LOGO, sk.Rect.MakeXYWH(540 - w / 2, y, w, h), sk.SamplingOptions(sk.FilterMode.kLinear, sk.MipmapMode.kLinear), paint(WHITE))

def cierre(c, legal, y=1610):
    c.save(); c.translate(540, y); c.scale(.92, .92)
    c.drawRRect(rr(-420, -105, 840, 210, 105), paint(WA))
    c.save(); c.translate(-368, -56); c.scale(4.65, 4.65); WAICON.render(c); c.restore()
    text(c, "Escríbenos por WhatsApp", -222, -28, 42, NAVY, 1, "SemiBold", 0)
    text(c, TELEFONO, -224, 58, 88, NAVY, 1, "Bold", 0); c.restore()
    for i, s in enumerate(legal): text(c, s, 540, y + 160 + 42 * i, 30, PALE, 1, "Medium")

APR = ["Para empleados con 6 meses o más en empresas aliadas."]
INT = "Sujeto a aprobación. *Salvo disposición expresa de la Gerencia General."

def quincenas(c):
    arcs(c, 0, 0, W, HH, NAVY, ARC); logo(c, 110, 430)
    text(c, "Tu próximo celular", 540, 400, 104, WHITE); text(c, "en 12 quincenas", 540, 515, 104, PALE)
    c.save(); c.translate(540, 1015); c.scale(.67, .67); c.translate(-PX, -PY)
    for k in range(N): piece(c, k, slot(k, 30), 14)
    c.restore(); cierre(c, APR + ["Sujeto a aprobación."])

def cero(c):
    c.drawRect(sk.Rect.MakeWH(W, HH), paint(BLUE)); logo_y = 110
    c.drawRect(sk.Rect.MakeWH(W, 340), paint(NAVY)); logo(c, 85, 470)
    text(c, "0", 296, 950, 620, WHITE); text(c, "%", 762, 930, 560, PALE)
    text(c, "de interés*", 540, 1120, 128, WHITE)
    text(c, "Descontado de tu nómina", 540, 1265, 62, WHITE, 1, "SemiBold")
    text(c, "en 12 cuotas quincenales", 540, 1345, 62, WHITE, 1, "SemiBold")
    c.drawRect(sk.Rect.MakeXYWH(0, 1460, W, 460), paint(NAVY)); cierre(c, APR + [INT], 1610)

def pasos(c):
    arcs(c, 0, 0, W, HH, NAVY, ARC); logo(c, 110, 430)
    text(c, "Llévate tu equipo", 540, 400, 104, WHITE); text(c, "sin ir al banco", 540, 515, 104, PALE)
    for i, (a, b) in enumerate((("Escoge tu equipo", "Celular, tablet o laptop"),
                                ("Recursos Humanos valida", "Con 6 meses o más en la empresa"),
                                ("Se descuenta de tu nómina", "12 cuotas quincenales, 0% interés*"))):
        y = 630 + i * 270
        c.drawRRect(rr(85, y, 910, 235, 34), paint(WHITE)); c.drawCircle(195, y + 117, 62, paint(SKY))
        text(c, str(i + 1), 195, y + 144, 76, WHITE)
        text(c, a, 295, y + 108, 52, NAVY, 1, "Bold", 0); text(c, b, 295, y + 170, 38, SOFT, 1, "Medium", 0)
    cierre(c, APR + [INT], 1590)

for i, f in enumerate((quincenas, cero, pasos), 1):
    s = sk.Surface.MakeRaster(sk.ImageInfo.Make(W, HH, sk.kRGBA_8888_ColorType, sk.kPremul_AlphaType)); f(s.getCanvas())
    Image.fromarray(s.toarray(colorType=sk.kRGBA_8888_ColorType)[:, :, :3]).save(f"{sys.argv[1]}/uts-arte-{i}-{f.__name__}-1080x1920.jpg", quality=95, subsampling=0, dpi=(72, 72))
