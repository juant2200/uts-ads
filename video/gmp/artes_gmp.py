"""Artes fijas 1080x1920 en JPG.  artes_gmp.py CARPETA"""
from anuncio_gmp import *
from PIL import Image
def pie(c, y=1560): c.save(); c.translate(540, y); c.drawRRect(rr(-330, -70, 660, 140, 70), paint(AZ)); text(c, "COTIZA TU ESPACIO", 0, 19, 53, WHITE, 1, "ExtraBold"); c.restore(); w = ink("@globalmedia.rd", 50, "Bold").path.computeTightBounds().width(); icono(c, "insta", 540 - w / 2 - 12, y + 140, 56, CEL, 1, 1.9); text(c, "@globalmedia.rd", 572, y + 158, 50, CEL, 1, "Bold"); text(c, "Pantallas digitales en las estaciones United Petroleum", 540, y + 236, 33, WHITE, 1, "SemiBold")
def a1(c): toma3(c, "fila", 60); sombra(c, 0, 620, 225, True); sombra(c, 1330, 1580, 250); logo_gmp(c, 540, 150, 260); doble(c, "PUBLICIDAD QUE", "IMPULSA TU NEGOCIO", 340, 92, 9, 0, s2=84); pie(c)
def a2(c):
    estacion(c, 6, 420, 640, 1.62, lambda c: creativa(c, 0)); c.drawRect(sk.Rect.MakeWH(W, HH), paint((3, 8, 20), .25)); sombra(c, 0, 1000, 235, True); sombra(c, 500, 1500, 250); logo_gmp(c, 540, 150, 260); doble(c, "NADIE SE SALTA", "TU ANUNCIO.", 350, 104, 9, 0, s2=122)
    for k, (ic, s, d) in enumerate((("taxi", "De 2 a 4 minutos", "frente a la pantalla, mientras llena el tanque"), ("sol", "Encendidas 18 horas al día", "tu marca se ve de día y de noche"), ("gente", "El público que buscas", "turistas, transporte turístico, taxis y la zona"))): y = 690 + 250 * k; tarjeta(c, 80, y, 920, 212, 1, 34); c.drawCircle(196, y + 106, 62, paint(AZ)); icono(c, ic, 196, y + 106, 74); text(c, s, 296, y + 96, 48, WHITE, 1, "Bold", 0); text(c, d, 296, y + 150, 30, GRISC, 1, "Medium", 0)
    pie(c)
if __name__ == "__main__":
    o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True)
    for n, f in (("1-impulsa", a1), ("2-razones", a2)): s = sk.Surface.MakeRaster(sk.ImageInfo.Make(W, HH, sk.kRGBA_8888_ColorType, sk.kPremul_AlphaType)); f(s.getCanvas()); Image.fromarray(s.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)).convert("RGB").save(o / f"gmp-arte-{n}-1080x1920.jpg", quality=95, subsampling=0, dpi=(72, 72))
