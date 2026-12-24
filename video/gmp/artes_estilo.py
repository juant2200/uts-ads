"""Publicaciones de GMP con las escenas de IA y el estilo del video (1080x1350 y 1080x1920): seis generales y una por cliente.  artes_estilo.py CARPETA [hoja_1350.png hoja_1920.png]"""
from anuncio_estilo import *
from PIL import Image
import unicodedata, re
T = 9.0                                                                          # instante con toda la animación ya asentada
CEN = {"dia": (382, 783, 461), "noche": (317, 771, 363)}                          # centro y alto de la pantalla en cada escena
def totem(c, k, alto, x, y, dib, borde=True):
    """Escena con la pantalla de `alto` px centrada en (x, y).  Devuelve cómo pintar solo la pantalla, para que el anuncio quede por encima de los degradados."""
    a, b_, h = CEN[k]; z = max(alto / h, W / 768 if borde else 0); mx = 540 / z; cx = a + (540 - x) / z; cx = min(768 - mx, max(mx, cx)) if borde else cx; cy = b_ + (960 - y) / z; estacion(c, k + LISO, cx, cy, z, dib)
    def solo():
        m = sk.Matrix(); m.setPolyToPoly([sk.Point(0, 0), sk.Point(W, 0), sk.Point(W, HH), sk.Point(0, HH)], [sk.Point(540 + (u - cx) * z, 960 + (v - cy) * z) for u, v in ag.FOTOS[k]]); c.save(); c.concat(m); c.clipRect(sk.Rect.MakeWH(W, HH), True); dib(c); c.restore()
    return solo
ag.FOTOS.update({k + "-liso": ag.FOTOS[k] for k in CEN}); LISO = ""
G2 = lambda H: H > 1500
def marco(c, H, *pant):
    sombra(c, 250 if G2(H) else 170, 640 if G2(H) else 440, 238, True); sombra(c, H - (430 if G2(H) else 330), H - (110 if G2(H) else 90), 246); [f() for f in pant]; logo_gmp(c, 540, 150 if G2(H) else 84, 230 if G2(H) else 176, WHITE, 1)
def titular(c, H, l1, l2, s1, s2):
    if G2(H): doble(c, l1, l2, 326, s1, T, 0, s2=s2)
    else: doble(c, l1, l2, 214, s1 * .78, T, 0, s2=s2 * .78)
def fila(c, H): y = H - (92 if G2(H) else 62); c.drawRect(sk.Rect.MakeXYWH(84, y - 62, 912, 2), paint(WHITE, .25)); text(c, "Cotiza tu espacio", 84, y, 36, WHITE, 1, "Bold", 0); q = "@globalmedia.rd"; w = ink(q, 36, "Bold").path.computeTightBounds().width(); text(c, q, 996 - w, y, 36, CEL, 1, "Bold", 0)
def zona(H): return (800, 935) if G2(H) else (640, 700)                           # alto y centro de la pantalla
base = lambda H: H - (232 if G2(H) else 188)                                      # línea de apoyo, sobre el pie
def simple(k, l1, l2, s1, s2, dib, pie, f=1.0):
    def g(c, H): h, y = zona(H); p = totem(c, k, h * f, 540, y, dib); marco(c, H, p); titular(c, H, l1, l2, s1, s2); pie(c, H); fila(c, H)
    return g
def pildoras(*L, fila2=False):
    def g(c, H):
        y = base(H); s = 42 if G2(H) else 37
        if fila2: pastilla(c, L[0][0], 540, y - s * 2.5, T, 0, s, True, L[0][1]); pastilla(c, L[1][0], 540, y, T, 0, s, False, L[1][1])
        elif len(L) == 1: pastilla(c, L[0][0], 540, y, T, 0, s, True, L[0][1])
        else:
            w = [ink(q, s, "Bold").path.computeTightBounds().width() + s * 1.7 + (s * 1.6 if ic else 0) for q, ic in L]; x = 540 - (sum(w) + 28) / 2
            for n, (q, ic) in enumerate(L): pastilla(c, q, x + w[n] / 2, y, T, 0, s, n == 0, ic); x += w[n] + 28
    return g
def doble_escena(l1, l2, s1, s2, d1, d2, pie):
    """Dos estaciones a la vez, de día y de noche."""
    def g(c, H):
        h, y = (730, 925) if G2(H) else (610, 690); m = sk.Path(); m.moveTo(600, 0); m.lineTo(1300, 0); m.lineTo(1300, H); m.lineTo(480, H); m.close(); p = totem(c, "dia", h, 275, y, d1, False); c.save(); c.clipPath(m, True); q = totem(c, "noche", h, 805, y, d2, False); c.restore()
        for w, a in ((30, .25), (10, .6), (4, 1)): c.drawLine(600, 0, 480, H, paint(CEL if w > 4 else WHITE, a, StrokeWidth=w, MaskFilter=sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, w / 3)))
        marco(c, H, p, q); titular(c, H, l1, l2, s1, s2); pie(c, H); fila(c, H)
    return g
def lista(c, H):
    y = base(H) - (76 if G2(H) else 58); s = 36 if G2(H) else 33
    for k, q in enumerate(("Wendy's · Vistacana · United Petroleum", "United Mobile · Imagine · Cargex · GOR", "Sunrise Village · Lendian · JJMS")): text(c, q, 540, y + k * s * 1.36, s, WHITE, 1, "SemiBold")
def cliente_(n):
    nom, d = CLI[n]; k = "dia" if n < 5 else "noche"
    def g(c, H):
        h, y = (890, 962) if G2(H) else (800, 752); p = totem(c, k, h, 540, y, lambda c: arte(c, d)); marco(c, H, p); m = ink(nom, 100, "ExtraBold").path.computeTightBounds().width(); q = 1 if G2(H) else .76; s = min(112 * q, 100 * 920 / m); y = 300 if G2(H) else 188
        text(c, "NUESTRO CLIENTE", 540, y, 56 * q, WHITE, 1, "ExtraBold"); text(c, nom, 540, y + 14 * q + s * 1.0, s, CEL, 1, "ExtraBold"); fila(c, H)
    return g
A = lambda n: (lambda c: arte(c, n)); M_ = lambda c: creativa(c, 0, T)
clave = lambda s: re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", s.lower().replace("'", "")).encode("ascii", "ignore").decode()).strip("-")
PUB = [("gmp-1-impulsa", simple("noche", "PUBLICIDAD QUE", "IMPULSA TU NEGOCIO", 104, 86, M_, pildoras(("5 pantallas en United Petroleum", "lugar")), .9)),
       ("gmp-2-frente-a-la-pantalla", simple("dia", "TU CLIENTE ESTÁ FRENTE", "A LA PANTALLA", 74, 116, A("wendys"), pildoras(("De 2 a 4 minutos por visita", None)))),
       ("gmp-3-24-horas", doble_escena("ENCENDIDAS", "24 HORAS AL DÍA", 116, 104, M_, M_, pildoras(("De día", "sol"), ("y de noche", "luna")))),
       ("gmp-4-estaciones", doble_escena("5 PANTALLAS EN", "UNITED PETROLEUM", 104, 94, A("united-petroleum"), A("um-credito"), pildoras(("4 en Punta Cana", "lugar"), ("1 en El Higüero, Santo Domingo", "lugar"), fila2=True))),
       ("gmp-5-razones", simple("noche", "NADIE SE SALTA", "TU ANUNCIO.", 106, 122, A("um-credito"), pildoras(("Sin scroll", None), ("Sin botón de saltar", None)))),
       ("gmp-6-clientes", doble_escena("ELLOS YA ESTÁN EN", "NUESTRAS PANTALLAS", 92, 82, A("wendys"), A("vistacana"), lista))]
NOM = {"IMAGINE": "imagine-punta-cana"}
PUB += [("clientes/gmp-cliente-" + NOM.get(x[0], clave(x[0])), cliente_(n)) for n, x in enumerate(CLI)]
def pinta(f, H): global LISO; LISO = "" if G2(H) else "-liso"; s = sk.Surface.MakeRaster(sk.ImageInfo.Make(W, H, sk.kRGBA_8888_ColorType, sk.kPremul_AlphaType)); c = s.getCanvas(); c.clear(sk.ColorBLACK); f(c, H); return Image.fromarray(s.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)).convert("RGB")
if __name__ == "__main__":
    o = Path(sys.argv[1]); (o / "clientes").mkdir(parents=True, exist_ok=True); hojas = {H: Image.new("RGB", (8 * 300, 2 * (H * 292 // 1080 + 8))) for H in (1350, 1920)}
    for n, (nom, f) in enumerate(PUB):
        for H, hoja in hojas.items(): im = pinta(f, H); im.save(o / f"{nom}-1080x{H}.jpg", quality=95, subsampling=0, dpi=(72, 72)); q = im.resize((292, H * 292 // 1080), 1); hoja.paste(q, (n % 8 * 300, n // 8 * (q.height + 8)))
    pinta(lambda c, H: creativa(c, 0), 1920).save(o / "gmp-tu-marca-aqui-1080x1920.jpg", quality=95, subsampling=0, dpi=(72, 72))          # el diseño suelto, para las pantallas
    [h.save(p) for h, p in zip(hojas.values(), sys.argv[2:])]
