"""Publicaciones fijas de GMP: cada una en 1080x1350 (Instagram) y 1080x1920 (pantallas e historias).  artes_gmp.py CARPETA [hoja.png]"""
from anuncio_gmp import *
from PIL import Image
def pie(c, H):
    """Franja negra con el botón y la cuenta, como en las publicaciones de GMP."""
    y = H - 190; c.drawRect(sk.Rect.MakeXYWH(0, y, W, 190), paint((2, 3, 6))); c.drawRect(sk.Rect.MakeXYWH(0, y, W, 4), paint(AZ)); c.drawRRect(rr(60, y + 50, 420, 94, 47), paint(AZ)); text(c, "COTIZA TU ESPACIO", 270, y + 110, 36, WHITE, 1, "ExtraBold")
    text(c, "Estaciones United Petroleum", 520, y + 64, 32, WHITE, 1, "Bold", 0); text(c, "Punta Cana  ·  El Higüero", 520, y + 106, 30, GRISC, 1, "Medium", 0); text(c, "@globalmedia.rd", 520, y + 152, 36, CEL, 1, "Bold", 0)
def base_foto(c, H, k, tema, cx, cy, z, yc): c.save(); c.translate(0, yc - 960); estacion(c, k, cx, cy, z, (lambda c: creativa(c, tema)) if tema is not None else None); c.restore()
def cab(c, H, l1, l2, s1, s2, sub=None, hasta=None):
    a = H > 1500; y = 330 if a else 250; sombra(c, y - 40, y + (hasta or (470 if a else 330)), 255, True); logo_gmp(c, 540, 140 if a else 100, 250 if a else 220); doble(c, l1, l2, y, s1, 9, 0, s2=s2)
    if sub: text(c, sub, 540, y + s2 * 1.12 + 66, 32, WHITE, 1, "Medium")
def p1(c, H): c.save(); c.translate(0, 60 if H > 1500 else -330); toma3(c, "fila", 88, 1.12); en_quad(c, quad3("fila", 88, 0, 1.12), lambda c: creativa(c, 0)); en_quad(c, quad3("fila", 88, 1, 1.12), lambda c: creativa(c, 1)); c.restore(); cab(c, H, "PUBLICIDAD QUE", "IMPULSA TU NEGOCIO", 90, 82)
def p2(c, H): a = H > 1500; base_foto(c, H, 5, 0, 425 if a else 484, 610, 1.62 if a else 1.13, 1110 if a else 790); cab(c, H, "TU CLIENTE ESTÁ", "FRENTE A LA PANTALLA", 88, 76, "Mientras llena el tanque, tiene de 2 a 4 minutos para verla.")
def p3(c, H): a = H > 1500; base_foto(c, H, 6, 2, 470, 690, 1.62 if a else 1.24, 1120 if a else 800); cab(c, H, "ENCENDIDAS", "24 HORAS AL DÍA", 104, 100, "Tu marca se ve de día y de noche.")
def p4(c, H):
    a = H > 1500; base_foto(c, H, 4, 1, 400 if a else 438, 650, 1.62 if a else 1.24, 1130 if a else 745); cab(c, H, "ESTAMOS EN", "UNITED PETROLEUM", 96, 90); y = H - 280; sombra(c, H - 620, H - 260, 210); pastilla(c, "Punta Cana", 306, y, 9, 0, 46, True, "lugar"); pastilla(c, "El Higüero", 774, y, 9, 0, 46, True, "lugar")
def p5(c, H):
    a = H > 1500; base_foto(c, H, 6, 0, 480, 640, 1.62, 960 if a else 700); c.drawRect(sk.Rect.MakeWH(W, HH), paint((3, 8, 20), .45)); cab(c, H, "NADIE SE SALTA", "TU ANUNCIO.", 100 if a else 92, 118 if a else 104); y0, dy, h = (700, 250, 212) if a else (460, 224, 196)
    for k, (ic, s, d) in enumerate((("reloj", "De 2 a 4 minutos", "frente a la pantalla, mientras llena el tanque"), ("sol", "Encendidas 24 horas al día", "tu marca se ve de día y de noche"), ("gente", "El público que buscas", "turistas, transporte turístico, taxis y la zona"))): y = y0 + dy * k; m = y + h / 2; tarjeta(c, 80, y, 920, h, 1, 34); c.drawCircle(196, m, 62, paint(AZ)); icono(c, ic, 196, m, 74); text(c, s, 296, m - 10, 48, WHITE, 1, "Bold", 0); text(c, d, 296, m + 44, 30, GRISC, 1, "Medium", 0)
def tarjeta_cliente(c, k, x, y, w, h):
    key, nom, ls, ic, g = CLIENTES[k]; L = logo_cliente(key); osc = key == "united-mobile"; c.drawRRect(rr(x, y, w, h, 28), paint((8, 12, 26) if osc else WHITE)); c.drawRRect(rr(x + 1, y + 1, w - 2, h - 2, 27), paint(CEL, .9, Style=sk.Paint.kStroke_Style, StrokeWidth=2)); mx, my = x + w / 2, y + h / 2
    if L is not None: z = min(w * .78 / L.width(), h * .62 / L.height()); logo_en(c, L, mx, my, L.width() * z)
    else: s = min(h * .30, h * .30 * w * .84 / ink(nom, h * .30, "ExtraBold").path.computeTightBounds().width()); text(c, nom, mx, my + s * .34, s, g[0], 1, "ExtraBold")
def lista(c):
    """Los cinco clientes dentro de la pantalla."""
    p = sk.Paint(); p.setShader(sk.GradientShader.MakeLinear([(0, 0), (1080, 1920)], [sk.Color(0, 30, 100), sk.Color(0, 112, 230), sk.Color(70, 190, 255)])); c.drawRect(sk.Rect.MakeWH(W, HH), p); r = np.random.default_rng(3)
    for n in range(22): x, y, q, a = r.uniform(-100, 1180), r.uniform(-100, 2020), r.uniform(220, 560), r.uniform(0, 6.28); v = sk.Path(); [(v.lineTo if m else v.moveTo)(x + q * np.cos(a + m * 2.09), y + q * np.sin(a + m * 2.09)) for m in range(3)]; v.close(); c.drawPath(v, paint(WHITE, .07))
    for k in range(5): tarjeta_cliente(c, k, 90, 110 + 345 * k, 900, 310)
def p6(c, H):
    a = H > 1500; cx, cy, z, yc = (425, 610, 1.62, 1110) if a else (484, 610, 1.20, 800); c.save(); c.translate(0, yc - 960); estacion(c, 5, cx, cy, z, lista); c.restore(); cab(c, H, "NUESTROS CLIENTES", "EN NUESTRAS PANTALLAS", 84, 72, hasta=250 if a else 215)
PUB = (("1-impulsa", p1), ("2-frente-a-la-pantalla", p2), ("3-24-horas", p3), ("4-estaciones", p4), ("5-razones", p5), ("6-clientes", p6))
def arte(f, H): s = sk.Surface.MakeRaster(sk.ImageInfo.Make(W, H, sk.kRGBA_8888_ColorType, sk.kPremul_AlphaType)); c = s.getCanvas(); c.clear(sk.ColorBLACK); f(c, H); pie(c, H); return Image.fromarray(s.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)).convert("RGB")
if __name__ == "__main__":
    o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); hoja = Image.new("RGB", (6 * 440, 1340))
    for n, (nom, f) in enumerate(PUB):
        for H, y in ((1350, 0), (1920, 555)): im = arte(f, H); im.save(o / f"gmp-{nom}-1080x{H}.jpg", quality=95, subsampling=0, dpi=(72, 72)); hoja.paste(im.resize((432, H * 432 // 1080)), (n * 440, y))
    if len(sys.argv) > 2: hoja.save(sys.argv[2])
