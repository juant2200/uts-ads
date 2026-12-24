"""Marca GMP (logo vectorial, Poppins, colores) y creatividades para las pantallas.  base.py CARPETA genera las texturas del 3D."""
import subprocess, sys
from functools import lru_cache
from pathlib import Path
G = Path(__file__).parent; sys.path.insert(0, str(G.parent / "financiamiento"))
import anuncio as b
import film
from anuncio import *                        # componentes, titulares animados y transiciones del otro anuncio
AZ, CEL, NOCHE, GRISC = (0, 138, 255), (66, 176, 255), (3, 7, 16), (176, 190, 212)
@lru_cache(4096)
def ink(s, size, face="Bold", al=.5, tn=False):
    f = {"ExtraBold": "ExtraBold", "Bold": "Bold", "SemiBold": "SemiBold", "Medium": "Medium", "Michroma": "Michroma"}[face]
    return film.lt.shape(str(G / "assets" / ("Michroma-Regular.ttf" if f == "Michroma" else f"Poppins-{f}.ttf")), s, tracking=-.012 if size > 50 else 0).place(size, 0, 0, align=al)
film.ink = b.ink = ink

def _gmp():
    p = sk.Path(); p.setFillType(sk.PathFillType.kWinding)
    p.moveTo(458, 58); p.lineTo(325, 58); p.cubicTo(262, 58, 222, 112, 222, 180); p.cubicTo(222, 248, 262, 302, 325, 302); p.lineTo(458, 302); p.lineTo(458, 160); p.lineTo(342, 160); p.lineTo(342, 215); p.lineTo(404, 215); p.lineTo(404, 243)
    p.lineTo(343, 243); p.cubicTo(306, 243, 285, 216, 285, 180); p.cubicTo(285, 144, 306, 118, 343, 118); p.lineTo(458, 118); p.close()
    m = [(473, 58), (541, 58), (616, 206), (697, 58), (763, 58), (763, 302), (702, 302), (702, 180), (640, 302), (595, 302), (533, 180), (533, 302), (473, 302)]
    p.moveTo(*m[0]); [p.lineTo(*q) for q in m[1:]]; p.close()
    p.moveTo(780, 58); p.lineTo(910, 58); p.cubicTo(962, 58, 995, 92, 995, 143); p.cubicTo(995, 194, 962, 228, 910, 228); p.lineTo(839, 228); p.lineTo(839, 302); p.lineTo(780, 302); p.lineTo(780, 170); p.lineTo(906, 170); p.cubicTo(923, 170, 932, 160, 932, 144); p.cubicTo(932, 128, 923, 118, 906, 118); p.lineTo(780, 118); p.close()
    q = sk.Path(ink("GLOBAL MEDIA PARTNERS", 60, "Michroma").path); r = q.computeTightBounds(); k = 1093 / r.width(); n = sk.Matrix(); n.setTranslate(-r.left(), -r.top()); n.postScale(k, k); n.postTranslate(62, 362); q.transform(n); p.addPath(q); return p
GMP = _gmp(); GB = GMP.computeTightBounds()
def logo_gmp(c, x, y, w, color=WHITE, a=1.0, desf=0.0):
    k = w / GB.width(); p = paint(color, a)
    if desf > .4: p.setImageFilter(sk.ImageFilters.Blur(desf / k, desf / k))
    c.save(); c.translate(x, y); c.scale(k, k); c.translate(-GB.centerX(), -GB.centerY()); c.drawPath(GMP, p); c.restore()

ICONO = dict(                                # trazos en caja de 24
    marca="M12 2l2.9 6.3 6.9.8-5.1 4.7 1.4 6.8L12 17.2 5.9 20.6l1.4-6.8L2.2 9.1l6.9-.8z", rest="M7 2v8M4 2v5a3 3 0 006 0V2M7 10v12M17 2c-2.5 1-3.5 4-3.5 7 0 2 1 3 3.500 3v10",
    hotel="M3 21V5M3 16h18v5M21 16v-3a3 3 0 00-3-3h-7v6M7 9.500a1.500 1.500 0 100 3 1.500 1.500 0 000-3", tienda="M5 8h14l1 13H4zM8.500 11V6.500a3.500 3.500 0 017 0V11",
    turista="M4 8h16v12H4zM9 8V4h6v4M9 8v12M15 8v12", bus="M4 5h16v12H4zM4 11h16M12 5v6M7 17v3M17 17v3M7 14h.5M16.500 14h.5", taxi="M3 17v-4l2.500-6h13L21 13v4zM3 13h18M9 7V4h6v3M6 17v2.500M18 17v2.500M6.500 15h1M16.500 15h1",
    gente="M8 11a3 3 0 100-6 3 3 0 000 6M2.500 20c0-4 2.500-6 5.500-6s5.500 2 5.500 6M16.500 11a2.500 2.500 0 100-5M16 14c3 0 5.500 2 5.500 5.500", sol="M12 8a4 4 0 100 8 4 4 0 000-8M12 2v2.500M12 19.500V22M2 12h2.500M19.500 12H22M5 5l1.700 1.700M17.300 17.300L19 19M19 5l-1.700 1.700M6.700 17.300L5 19",
    luna="M20 14.500A8.500 8.500 0 019.500 4 8.500 8.500 0 1020 14.500z", lugar="M12 22s7-6.500 7-12.500a7 7 0 00-14 0C5 15.500 12 22 12 22zM12 7a2.600 2.600 0 100 5.200 2.600 2.600 0 000-5.200", palma="M12 21c0-5 .5-8 1.500-11M13.500 10c-2-3-6-3.500-8.500-1M13.500 10c-3 0-5.500 2-5.500 5M13.500 10c2.500-2 5.500-1.500 7 1.500M13.500 10c.5-3 3-5 6-4.500M13.500 10c-.5-3-2.500-5-5-5.500M6 21h12", bomba="M5 21V5a2 2 0 012-2h6a2 2 0 012 2v16M3.500 21h13M7.500 6.500h5v4h-5zM15 12h1.500a1.500 1.500 0 011.500 1.500V17a1.500 1.500 0 003 0V9l-3-3", casa="M3 11.500L12 4l9 7.500M5.500 10v10h13V10M10 20v-6h4v6", movil="M8 2.500h8a2 2 0 012 2v15a2 2 0 01-2 2H8a2 2 0 01-2-2v-15a2 2 0 012-2zM10.500 18.500h3", reloj="M12 3a9 9 0 100 18 9 9 0 000-18M12 7.500V12l3 2", insta="M7 2.500h10A4.500 4.500 0 0121.500 7v10a4.500 4.500 0 01-4.500 4.500H7A4.500 4.500 0 012.500 17V7A4.500 4.500 0 017 2.500zM12 7.800a4.200 4.200 0 100 8.400 4.200 4.200 0 000-8.400M17.400 6.500h.1")
@lru_cache(256)
def _svg(k, color, w):
    x = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24"><path d="{ICONO[k]}" fill="none" stroke="rgb{tuple(int(v) for v in color)}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    d = sk.SVGDOM.MakeFromStream(sk.MemoryStream(x.encode())); d.setContainerSize(sk.Size(24, 24)); return d
def icono(c, k, x, y, s, color=WHITE, a=1.0, w=1.7):
    if a <= 0: return
    c.save(); c.translate(x - s / 2, y - s / 2); c.scale(s / 24, s / 24)
    if a < 1: c.saveLayerAlpha(sk.Rect.MakeWH(24, 24), int(255 * a))
    _svg(k, tuple(color), w).render(c)
    if a < 1: c.restore()
    c.restore()

TEMAS = (("marca", "TU MARCA", "AQUÍ", [(0, 40, 130), (0, 128, 255), (90, 210, 255)]), ("rest", "TU", "RESTAURANTE", [(120, 14, 30), (240, 70, 40), (255, 176, 60)]),
         ("hotel", "TU", "HOTEL", [(0, 66, 84), (0, 160, 160), (150, 236, 200)]), ("tienda", "TU", "TIENDA", [(60, 16, 120), (150, 60, 240), (255, 130, 210)]))
def creativa(c, k, t=1.0):
    """Anuncio de muestra 1080x1920 para las pantallas: facetas en movimiento, icono y titular."""
    ic, l1, l2, g = TEMAS[k]; p = sk.Paint(); p.setShader(sk.GradientShader.MakeLinear([(0, 0), (1080, 1920)], [sk.Color(*x) for x in g])); c.drawRect(sk.Rect.MakeWH(W, HH), p); r = np.random.default_rng(k + 3)
    for n in range(26):
        x, y, s = r.uniform(-100, 1180), r.uniform(-100, 2020), r.uniform(200, 520); a = r.uniform(0, 6.28); q = sk.Path(); f = 26 * np.sin(t * 1.3 + n)
        for j in range(3): w = a + j * 2.09; (q.lineTo if j else q.moveTo)(x + f + s * np.cos(w), y + s * np.sin(w))
        q.close(); c.drawPath(q, paint(WHITE if n % 2 else g[0], .10))
    c.drawCircle(540, 640, 250 + 8 * np.sin(t * 4), paint(WHITE, .16)); c.drawCircle(540, 640, 205, paint(WHITE)); icono(c, ic, 540, 640, 230, g[0], 1, 1.8)
    text(c, l1, 540, 1096, 170 if len(l1) > 4 else 130, WHITE, 1, "ExtraBold"); text(c, l2, 540, 1318, 200 if len(l2) < 8 else 126, WHITE, 1, "ExtraBold"); c.drawRRect(rr(290, 1440, 500, 108, 54), paint(WHITE)); text(c, "se ve aquí", 540, 1512, 56, g[0], 1, "Bold")
def guarda(w, h, f, ruta, claro=None):
    s = sk.Surface.MakeRaster(sk.ImageInfo.Make(w, h, sk.kRGBA_8888_ColorType, sk.kPremul_AlphaType)); c = s.getCanvas(); c.clear(sk.Color(*claro) if claro else sk.Color(0, 0, 0, 0)); f(c); s.makeImageSnapshot().save(ruta)
if __name__ == "__main__":
    o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); guarda(1200, 420, lambda c: logo_gmp(c, 600, 210, 1080), str(o / "logo.png"))
    def med(k): return lambda c: (c.scale(.5, .5), creativa(c, k))
    for k in range(4): guarda(540, 960, med(k), str(o / f"tema{k}.png"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "9.2", "-i", str(G.parent / "financiamiento/out/uts-financiamiento-1080x1920-30fps.mp4"), "-frames:v", "96", "-vf", "scale=540:960", "-start_number", "0", str(o / "um_%04d.png")], check=True)
