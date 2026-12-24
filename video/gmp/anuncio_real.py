"""Anuncio de GMP con las fotos reales de las estaciones: foto entera, texto fino abajo, sin 3D ni efectos.  34 s, 1080x1920, 30 fps.  Prueba: anuncio_real.py hoja.png t1 t2 ..."""
from anuncio_gmp import *
import anuncio_gmp as ag
def plano(c, k, u, cx0, cx1=None, z0=1.0, z1=1.05, dib=None, y=.5):
    """Foto a pantalla completa con cámara lenta; nunca deja ver el borde (ni la raya verde que traen algunas fotos)."""
    im = foto(k); w, h = im.width() / 2, im.height() / 2; base = max(W / (w - 10), HH / h); z = base * mix(z0, z1, u); mx, my = 540 / z, 960 / z; estacion(c, k, min(w - 5 - mx, max(mx + 5, mix(cx0, cx0 if cx1 is None else cx1, u))), min(h - my, max(my, h * y)), z, dib)
def pie_suave(c, y0=1180, a=236): p = sk.Paint(); p.setShader(sk.GradientShader.MakeLinear([(0, y0), (0, HH)], [sk.Color(2, 5, 12, 0), sk.Color(2, 5, 12, int(a * .82)), sk.Color(2, 5, 12, a)], [0, .52, 1])); c.drawRect(sk.Rect.MakeWH(W, HH), p)
def pie_firme(c, y0, y1, a=238, H=HH): p = sk.Paint(); p.setShader(sk.GradientShader.MakeLinear([(0, y0), (0, y1)], [sk.Color(2, 5, 12, 0), sk.Color(2, 5, 12, a)])); c.drawRect(sk.Rect.MakeXYWH(0, y0, W, H - y0), p)
def linea(c, s, y, size, t, a, col=WHITE, face="SemiBold", x=84):
    o = phase(t, a, a + .28); q = arrive(t, a, a + .5)
    if o > 0: text(c, s, x, y + 26 * (1 - q), size, col, o, face, 0)
def raya(c, y, t, a, w=88): k = arrive(t, a, a + .5); k > 0 and c.drawRect(sk.Rect.MakeXYWH(84, y, w * k, 5), paint(CEL))
def frase(c, t, l1, l2, sub=None, size=92):
    pie_suave(c); raya(c, 1512, t, .12); linea(c, l1, 1622, size, t, .15); linea(c, l2, 1622 + size * 1.14, size, t, .28, CEL)
    if sub: linea(c, sub, 1622 + size * 1.14 + 74, 40, t, .5, (214, 224, 238), "Medium")
sv = lambda t, d: suave(phase(t, 0, d))
def r_tanque(c, t, i): plano(c, 6, sv(t, 2.7), 480, 360, 1.0, 1.10); frase(c, t, "Tu cliente llena", "el tanque…")
def r_mira(c, t, i): plano(c, "sunrise", sv(t, 3.2), 450, 440, 1.0, 1.10); frase(c, t, "…y mira", "tu anuncio.", "De 2 a 4 minutos frente a la pantalla")
def r_aqui(c, t, i): plano(c, 4, sv(t, 2.7), 480, 360, 1.12, 1.0); frase(c, t, "En la pantalla", "del dispensador.", "Estaciones United Petroleum")
def r_salta(c, t, i): plano(c, 5, sv(t, 3.2), 440, 410, 1.0, 1.10); frase(c, t, "Nadie se salta", "tu anuncio.", "Sin scroll y sin botón de saltar")
def r_horas(c, t, i):
    plano(c, "jjms", sv(t, 2.7), 450, 450, 1.0, 1.06); o = suave(phase(t, .95, 1.45))
    if o > 0: c.saveLayer(sk.Rect.MakeWH(W, HH), paint(NEGRO, o)); plano(c, "lendian", sv(t, 2.7), 450, 450, 1.0, 1.06); c.restore()
    frase(c, t, "Encendidas", "24 horas al día.", "De día y de noche")
def r_publico(c, t, i): plano(c, 6, sv(t, 2.7), 420, 560, 1.12, 1.04); frase(c, t, "El público", "que buscas.", "Turistas, taxis, transporte turístico y la zona")
# nombre, foto, centro x, diseño que se monta (None = la foto real ya trae el anuncio)
CLI = (("Cargex", "cargex", 455, None), ("Wendy's", "imagine", 470, "wendys"), ("Sunrise Village", "sunrise", 445, None), ("Vistacana", 5, 410, "vistacana"), ("Metales Lendian", "lendian", 440, None), ("GOR Golf Cart Ride", 5, 410, "gor"), ("JJMS Multiservice", "jjms", 450, None), ("United Petroleum", "lendian", 440, "united-petroleum"), ("Imagine Punta Cana", "imagine", 470, None), ("United Mobile", 5, 410, None))
def r_clientes(c, t, i):
    """Un cliente por segundo; la foto entra deslizándose y se queda quieta."""
    n = min(9, int(t / DC)); u = t - n * DC; f = lambda n, u: (lambda nom, k, cx, d: plano(c, k, u, cx, cx, 1.0, 1.02, (lambda c: arte_cliente(c, d)) if d else None))(*CLI[n]); e = expo(min(1, u / .24)) if n else 1
    def tapa(k): CLI[k][1] == "cargex" and pie_firme(c, 1430, 1640)          # que el nombre no se monte sobre el letrero
    if e < 1: c.save(); c.translate(-W * e, 0); f(n - 1, u + DC); tapa(n - 1); c.restore()
    c.save(); c.translate(W * (1 - e), 0); f(n, u); tapa(n); c.restore()
    pie_suave(c, 1300); nom = CLI[n][0]; linea(c, "Nuestros clientes", 1690, 40, t, .1, CEL); linea(c, nom, 1784, min(88, 88 * 900 / ink(nom, 88, "SemiBold").path.computeTightBounds().width()), u, .06); g = 912 / 10
    for k in range(10): x = 84 + g * k; c.drawRect(sk.Rect.MakeXYWH(x, 1838, g - 10, 4), paint(WHITE, .28)); v = phase(t, k * DC, (k + 1) * DC); v and c.drawRect(sk.Rect.MakeXYWH(x, 1838, (g - 10) * v, 4), paint(CEL))
def r_marca(c, t, i): plano(c, 4, sv(t, 3.2), 360, 420, 1.0, 1.05); pie_suave(c, 1080); raya(c, 1420, t, .12); linea(c, "5 pantallas en", 1530, 92, t, .15); linea(c, "United Petroleum", 1635, 92, t, .28, CEL); linea(c, "4 en Punta Cana", 1730, 44, t, .55, WHITE, "Medium"); linea(c, "1 en El Higüero, Santo Domingo", 1792, 44, t, .7, WHITE, "Medium")
def r_fin(c, t, i):
    plano(c, 6, sv(t, 5), 480, 420, 1.0, 1.05); c.drawRect(sk.Rect.MakeWH(W, HH), paint((2, 6, 16), .80)); logo_gmp(c, 540, 560, 560); L = (("Publicidad que", 850, 84, WHITE, .4), ("impulsa tu negocio.", 948, 84, CEL, .52))
    def cen(s, y, size, a, col=WHITE, face="SemiBold"): o = phase(t, a, a + .28); o > 0 and text(c, s, 540, y + 24 * (1 - arrive(t, a, a + .5)), size, col, o, face)
    for s, y, z, col, a in L: cen(s, y, z, a, col)
    o = phase(t, .9, 1.15)
    if o > 0: c.drawRRect(rr(230, 1062, 620, 128, 64), paint(AZ, o)); text(c, "Cotiza tu espacio", 540, 1143, 50, WHITE, o, "SemiBold")
    cen("@globalmedia.rd", 1290, 54, 1.15, CEL); cen("5 pantallas en estaciones United Petroleum", 1420, 38, 1.4, WHITE, "Medium"); cen("4 en Punta Cana  ·  1 en El Higüero, Santo Domingo", 1476, 34, 1.5, (190, 204, 224), "Medium")
    for k, s in enumerate(("Cargex  ·  Wendy's  ·  Sunrise Village  ·  Vistacana", "Metales Lendian  ·  GOR  ·  JJMS  ·  United Petroleum", "Imagine  ·  United Mobile  ·  Grupo Puntacana")): cen(s, 1690 + 46 * k, 30, 1.8 + .06 * k, (170, 186, 210), "Medium")
b.TOMAS = ((0, r_tanque, False, ""), (2.5, r_mira, False, "izq"), (5.5, r_aqui, False, "izq"), (8, r_salta, False, "izq"), (11, r_horas, False, "izq"), (13.5, r_publico, False, "sube"), (16, r_clientes, False, "izq"), (26, r_marca, False, "izq"), (29, r_fin, False, "sube"))
b.s_fin = r_fin; b.logo = lambda *a, **k: None          # el logo ya está en cada pantalla
def samples(t): return 14 if 16.9 <= t < 26 and (t - 16 + .02) % DC < .28 else b.samples(t)
if __name__ == "__main__":
    from PIL import Image
    ts = [float(x) for x in sys.argv[2:]]; n = min(7, len(ts)); sheet = Image.new("RGB", (n * 360, -(-len(ts) // n) * 640))
    for j, t in enumerate(ts): sheet.paste(Image.fromarray(scene(t, round(t * 30))).resize((360, 640), 1), (j % n * 360, j // n * 640))
    sheet.save(sys.argv[1])
