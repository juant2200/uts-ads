"""Publicaciones de GMP con las fotos reales (1080x1350 y 1080x1920): seis generales y una por cliente.  artes_reales.py CARPETA [hoja.png]"""
from anuncio_real import *
from PIL import Image
import unicodedata, re
BAJO = {"cargex": 1100, "imagine": 956, "sunrise": 977, "lendian": 938, "jjms": 909, 5: 831, 4: 803, 6: 752}          # borde inferior de la pantalla en cada foto
def foto_fija(c, H, k, cx, dib=None, hasta=1150):
    """Foto entera en 1920; en 1350 se recorta en alto con la pantalla completa a la vista."""
    im = foto(k); w, h = im.width() / 2, im.height() / 2; z = max(W / (w - 10), H / h); arriba = 0 if H > 1500 else min(max(0, BAJO[k] * z - hasta), h * z - H); mx = 540 / z
    c.save(); c.translate(0, -arriba); estacion(c, k, min(w - 5 - mx, max(mx + 5, cx)), 960 / z, z, dib); c.restore()
def cierre(c, H, y0): p = sk.Paint(); p.setShader(sk.GradientShader.MakeLinear([(0, y0), (0, H)], [sk.Color(2, 5, 12, 0), sk.Color(2, 5, 12, 205), sk.Color(2, 5, 12, 242)], [0, .5, 1])); c.drawRect(sk.Rect.MakeWH(W, HH), p)
def fila(c, H): c.drawRect(sk.Rect.MakeXYWH(84, H - 116, 912, 2), paint(WHITE, .25)); text(c, "Cotiza tu espacio", 84, H - 58, 34, WHITE, 1, "SemiBold", 0); w = ink("@globalmedia.rd", 34, "SemiBold").path.computeTightBounds().width(); text(c, "@globalmedia.rd", 996 - w, H - 58, 34, CEL, 1, "SemiBold", 0)
def general(k, cx, l1, l2, subs):
    def f(c, H): foto_fija(c, H, k, cx, None, 868); n = len(subs); y = H - 150 - 54 * n; cierre(c, H, y - (420 if H > 1500 else 290)); H < 1500 and pie_firme(c, y - 285, y - 190, 205, H); c.drawRect(sk.Rect.MakeXYWH(84, y - 218, 88, 5), paint(CEL)); text(c, l1, 84, y - 116, 82, WHITE, 1, "SemiBold", 0); text(c, l2, 84, y - 22, 82, CEL, 1, "SemiBold", 0); [text(c, s, 84, y + 44 + 52 * j, 37, (222, 230, 242), 1, "Medium", 0) for j, s in enumerate(subs)]; fila(c, H)
    return f
def cliente_(n):
    nom, k, cx, d = CLI[n]
    def f(c, H):
        foto_fija(c, H, k, cx, (lambda c: arte_cliente(c, d)) if d else None); m = ink(nom, 84, "SemiBold").path.computeTightBounds().width()
        if H > 1500: k == "cargex" and pie_firme(c, 1430, 1640); cierre(c, H, H - 470); text(c, "Nuestro cliente", 84, H - 240, 36, CEL, 1, "SemiBold", 0); text(c, nom, 84, H - 152, min(84, 84 * 900 / m), WHITE, 1, "SemiBold", 0); fila(c, H)
        else: cierre(c, H, H - 210); q = "@globalmedia.rd"; text(c, nom, 60, H - 48, min(56, 84 * 610 / m), WHITE, 1, "SemiBold", 0); text(c, q, 1020 - ink(q, 34, "SemiBold").path.computeTightBounds().width(), H - 50, 34, CEL, 1, "SemiBold", 0)
    return f
clave = lambda s: re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", s.lower().replace("'", "")).encode("ascii", "ignore").decode()).strip("-")
PUB = [("gmp-1-impulsa", general(5, 420, "Publicidad que", "impulsa tu negocio.", ("5 pantallas en estaciones United Petroleum",))), ("gmp-2-frente-a-la-pantalla", general(6, 420, "Tu cliente está", "frente a la pantalla.", ("De 2 a 4 minutos, mientras llena el tanque",))), ("gmp-3-24-horas", general("lendian", 450, "Encendidas", "24 horas al día.", ("Tu marca se ve de día y de noche",))),
       ("gmp-4-estaciones", general(4, 400, "5 pantallas en", "United Petroleum.", ("4 en Punta Cana", "1 en El Higüero, Santo Domingo"))), ("gmp-5-razones", general("sunrise", 440, "Nadie se salta", "tu anuncio.", ("Sin scroll y sin botón de saltar",))), ("gmp-6-clientes", general("jjms", 450, "Ellos ya están", "en nuestras pantallas.", ("Cargex · Wendy's · Vistacana · GOR · JJMS", "Sunrise Village · Lendian · United Mobile")))]
PUB += [("clientes/gmp-cliente-" + clave(x[0]), cliente_(n)) for n, x in enumerate(CLI)]
def arte(f, H): s = sk.Surface.MakeRaster(sk.ImageInfo.Make(W, H, sk.kRGBA_8888_ColorType, sk.kPremul_AlphaType)); c = s.getCanvas(); c.clear(sk.ColorBLACK); f(c, H); return Image.fromarray(s.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)).convert("RGB")
if __name__ == "__main__":
    o = Path(sys.argv[1]); (o / "clientes").mkdir(parents=True, exist_ok=True); hoja = Image.new("RGB", (8 * 300, 2 * 900))
    for n, (nom, f) in enumerate(PUB):
        for H, y in ((1350, 0), (1920, 370)): im = arte(f, H); im.save(o / f"{nom}-1080x{H}.jpg", quality=95, subsampling=0, dpi=(72, 72)); hoja.paste(im.resize((292, H * 292 // 1080)), (n % 8 * 300, n // 8 * 900 + y))
    if len(sys.argv) > 2: hoja.save(sys.argv[2])
