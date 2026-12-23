"""Anuncio realista: cuadros 3D (escena3d.py) + interfaz y textos. KEYS = carpeta de cuadros clave."""
import json, os
import cv2
from film import *
import film
from pantallas import foto, velo, estado, F, SO
KEYS = Path(os.environ.get("KEYS", H / "cuadros"))
CORTE = dict(frente=4.0, cero=9.0, equipos=11.8, fin=15.0)
PASO = dict(heroe=3, cero=4, equipos=4)

# ---- 3D: cuadros clave + interpolación por flujo óptico -----------------------
@lru_cache(4)
def clave(e, k): return cv2.imread(str(next(KEYS.glob(f"{e}_{k:04d}.*"))))[:, :, ::-1]
@lru_cache(2)
def flujo(e, a, b):
    g = [cv2.cvtColor(clave(e, k), cv2.COLOR_RGB2GRAY) for k in (a, b)]
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    return d.calc(g[0], g[1], None), d.calc(g[1], g[0], None)
GX, GY = np.meshgrid(np.arange(W, dtype="f4"), np.arange(HH, dtype="f4"))
@lru_cache(2)
def cuadro(e, i):
    s = PASO[e]; a = i // s * s; u = (i - a) / s
    if u == 0: return clave(e, a)
    A, B = clave(e, a), clave(e, a + s); f, g = flujo(e, a, a + s)
    w = lambda im, fl, k: cv2.remap(im, GX - fl[..., 0] * k, GY - fl[..., 1] * k, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(w(A, f, u), 1 - u, w(B, g, 1 - u), u, 0)
def pinta(c, arr, a=1.0, box=(0, 0, W, HH)):
    im = sk.Image.fromarray(np.ascontiguousarray(np.dstack([arr, np.full(arr.shape[:2], 255, "u1")])), sk.kRGBA_8888_ColorType)
    c.drawImageRect(im, sk.Rect.MakeLTRB(*box), SO, paint(WHITE, a))

# ---- Pantalla del teléfono, 720 x 1600 -----------------------------------------
def _fondo(blur):
    s = sk.Surface(720, 1600); c = s.getCanvas(); foto(c, "beach", 720, 1600, .40, .5); velo(c, 720, 1600, .34, .05)
    im = s.makeImageSnapshot()
    if not blur: return im
    s2 = sk.Surface(720, 1600); s2.getCanvas().drawImage(im, 0, 0, SO, sk.Paint(ImageFilter=sk.ImageFilters.Blur(34, 34, sk.TileMode.kClamp))); return s2.makeImageSnapshot()
FONDO, VIDRIO = _fondo(False), _fondo(True)
def vidrio(c, x, y, w, h, r, a=1.0, blanco=.62):
    c.save(); c.clipRRect(rr(x, y, w, h, r), True); c.drawImage(VIDRIO, 0, 0, SO, paint(WHITE, a)); c.drawRect(sk.Rect.MakeXYWH(x, y, w, h), paint(WHITE, blanco * a)); c.restore()

def interfaz(c, t):
    fr = film.FR; n = sum(fr >= x - 1e-6 for x in TICKS); c.drawImage(FONDO, 0, 0); estado(c, 720)
    e = arrive(t, 4.25, 4.7); y = 128 - 60 * (1 - e)
    vidrio(c, 40, y, 640, 340, 48, e, .74)
    text(c, "Te queda por pagar", 360, y + 76, 38, SOFT, e, "Medium")
    b = 1 + .06 * (1 - phase(t, TICKS[n - 1], TICKS[n - 1] + .2)) if n else 1
    c.save(); c.translate(360, y + 208); c.scale(b, b); text(c, rd(PRECIO - CUOTA * n), 0, 0, 96, (8, 128, 60) if n == N else NAVY, e, tn=True); c.restore()
    for k in range(N):
        p = phase(t, TICKS[k], TICKS[k] + .14); x = 84 + k * 46.6
        c.drawRRect(rr(x, y + 262, 38, 16, 8), paint(col((178, 190, 208), SKY, p), e))
    # notificaciones: la más nueva entra arriba y empuja a las demás
    s = sum(arrive(t, x, x + .26) for x in TICKS)
    c.save(); c.clipRect(sk.Rect.MakeXYWH(0, 492, 720, 1108))
    for k in range(n):
        q = arrive(t, TICKS[k], TICKS[k] + .26); pos = s - k - 1
        yy = 508 + max(-1, pos) * 178; a = q * (1 - phase(pos, 4.6, 5.6))
        if a <= 0: continue
        c.save(); c.translate(360, yy + 81); z = mix(.92, 1, q); c.scale(z, z); c.translate(-360, -yy - 81)
        vidrio(c, 40, yy, 640, 162, 40, a, .70)
        c.drawRRect(rr(66, yy + 36, 90, 90, 24), paint(SKY, a)); check(c, 111, yy + 81, 23, phase(t, TICKS[k] + .06, TICKS[k] + .26) if a > .2 else 0, WHITE, 9)
        d, m = FECHAS[k].split()
        text(c, "Nómina", 182, yy + 70, 38, NAVY, a, "Bold", 0); text(c, f"{d} {m.lower()}", 652, yy + 68, 30, SOFT, a, "Medium", 1)
        text(c, f"Cuota {k + 1} de {N}", 182, yy + 118, 34, SOFT, a, "Medium", 0); text(c, "− " + rd(CUOTA), 652, yy + 120, 40, NAVY, a, "Bold", 1, True)
        c.restore()
    c.restore(); c.drawRRect(rr(250, 1570, 220, 8, 4), paint(WHITE, .95))

@lru_cache(1)
def placa():
    im = sk.Image.open(str(next(KEYS.glob("frente_0000.*")))); return im, json.load(open(KEYS / "pantalla.json"))
def escena_frente(c, t):
    im, (l, tp, r, b) = placa(); z = mix(1.17, 1.25, suave(phase(t, 4, 9))) * mix(1.06, 1, arrive(t, 4, 4.5))
    c.save(); c.translate(540, 1105); c.scale(z, z); c.translate(-540, -1010)
    c.drawImageRect(im, sk.Rect.MakeWH(W, HH), SO)
    x, y, w, h = l * W, tp * HH, (r - l) * W, (b - tp) * HH; k = w / 720
    p = sk.Paint(BlendMode=sk.BlendMode.kPlus)
    c.clipRRect(rr(x, y, w, h, .078 / .684 * w), True); c.saveLayer(None, p); c.translate(x, y); c.scale(k, h / 1600); interfaz(c, t); c.restore(); c.restore()
    velo(c, W, HH, .82, 0, 0, .33)
    line(c, "Se descuenta", 300, 100, WHITE, t, 4.15, 8.8); line(c, "de tu nómina", 408, 100, PALE, t, 4.28, 8.8)
def suave(p): return p * p * (3 - 2 * p)

def escena_heroe(c, t, i):
    pinta(c, cuadro("heroe", min(i, 119))); velo(c, W, HH, .86, 0, 0, .40)
    line(c, "Estrena", 330, 128, WHITE, t, -.3, .95); line(c, "celular", 462, 128, WHITE, t, -.3, .95)
    if 1.0 <= t:
        p = settle(t, 1.0, 1.4); c.save(); c.translate(540, 400); z = mix(.8, 1, p); c.scale(z, z); text(c, rd(CUOTA), 0, 0, 208, WHITE, phase(t, 1.0, 1.1)); c.restore()
    line(c, "por quincena", 500, 88, PALE, t, 1.3)
    line(c, f"Ejemplo: equipo de {rd(PRECIO)}", 562, 36, WHITE, t, 1.6, face="Medium")

def escena_cero(c, t, i):
    pinta(c, cuadro("cero", min(i, 83))); velo(c, W, HH, 0, .8, .62, 1)
    line(c, "de interés*", 1330, 146, WHITE, t, 9.3)
    line(c, f"{N} cuotas de {rd(CUOTA)}", 1440, 62, PALE, t, 9.65, face="SemiBold")

def escena_equipos(c, t, i):
    pinta(c, cuadro("equipos", min(i, 99)))
    p = sk.Paint(); p.setShader(sk.GradientShader.MakeLinear([(0, 180), (0, 700)], [sk.Color(255, 255, 255, 150), sk.Color(255, 255, 255, 0)])); c.drawRect(sk.Rect.MakeWH(W, 700), p)
    line(c, "Lo saldas", 340, 122, NAVY, t, 11.95); line(c, "y es tuyo", 466, 122, (0, 96, 168), t, 12.2)
    line(c, "Celular, tablet o laptop", 1500, 70, NAVY, t, 12.7, face="Bold")

BOMB = None
def fondo_fin(c, t=20.0):
    global BOMB
    if BOMB is None:
        s = sk.Surface(W, HH); foto(s.getCanvas(), "light", W, HH, .42, .5, 1.12); im = s.makeImageSnapshot()
        s2 = sk.Surface(W, HH); s2.getCanvas().drawImage(im, 0, 0, SO, sk.Paint(ImageFilter=sk.ImageFilters.Blur(16, 16, sk.TileMode.kClamp))); BOMB = s2.makeImageSnapshot()
    z = 1.12 - .10 * arrive(t, 15, 18.6); c.save(); c.translate(540, 700); c.scale(z, z); c.translate(-540, -700); c.drawImage(BOMB, 0, 0, SO); c.restore()
    c.drawRect(sk.Rect.MakeWH(W, HH), paint((12, 28, 70), .66)); velo(c, W, HH, .1, .7, .3, 1)

def escena_fin(c, t):
    fondo_fin(c, t); p = arrive(t, 15.0, 15.4); w = 800; h = w * LOGO.height() / LOGO.width()
    c.save(); c.translate(540, 480 + 40 * (1 - p)); c.drawImageRect(LOGO, sk.Rect.MakeXYWH(-w / 2, -h / 2, w, h), SO, paint(WHITE, phase(t, 15, 15.16))); c.restore()
    line(c, "¿Tu empresa aún", 800, 86, WHITE, t, 15.5); line(c, "no lo ofrece?", 900, 86, WHITE, t, 15.62)
    if t >= 16: boton(c, 1090, mix(.86, 1, settle(t, 16, 16.45)), phase(t, 16, 16.1))
    line(c, "Santo Domingo y Punta Cana", 1290, 44, PALE, t, 16.4, face="SemiBold")
    for i, s in enumerate(("Para empleados con 6 meses o más en empresas aliadas.", "Sujeto a aprobación. Precio de ejemplo.", "*Salvo disposición expresa de la Gerencia General.")):
        line(c, s, 1390 + 46 * i, 32, PALE, t, 16.6, face="Medium")

def boton(c, y, z=1.0, a=1.0):
    c.save(); c.translate(540, y); c.scale(z, z)
    c.drawRRect(rr(-420, -91, 840, 210, 105), paint((0, 0, 0), .35 * a, MaskFilter=sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, 22)))
    c.drawRRect(rr(-420, -105, 840, 210, 105), paint(WA, a)); c.save(); c.translate(-368, -56); c.scale(4.65, 4.65); WAICON.render(c); c.restore()
    text(c, "Escríbenos por WhatsApp", -222, -28, 42, NAVY, a, "SemiBold", 0); text(c, TELEFONO, -224, 58, 88, NAVY, a, "Bold", 0); c.restore()

def capa(c, a, f):
    if a <= 0: return
    c.saveLayerAlpha(None, int(255 * a)); f(); c.restore()
def dibuja(c, t, i):
    q = lambda k: i - round(CORTE[k] * FPS)
    if q("fin") >= 0:
        escena_fin(c, t); return capa(c, 1 - phase(t, 15, 15.3), lambda: escena_equipos(c, t, 99))
    if q("equipos") >= 0: escena_equipos(c, t, q("equipos")); destello(c, t, 11.8, .30); return
    if q("cero") >= 0: escena_cero(c, t, q("cero")); destello(c, t, 9.0, .24); return
    if q("frente") >= 0:
        escena_frente(c, t); return capa(c, 1 - phase(t, 4, 4.24), lambda: escena_heroe(c, t, 119))
    escena_heroe(c, t, i)
def destello(c, t, a, d):
    k = (1 - phase(t, a, a + d)) ** 2
    if k > 0: c.drawRect(sk.Rect.MakeWH(W, HH), paint((205, 226, 255), .7 * k))

_sup = None
def scene(t, i=0):
    global _sup
    film.FR = i / FPS
    if _sup is None: _sup = sk.Surface.MakeRaster(sk.ImageInfo.Make(W, HH, sk.kRGBA_8888_ColorType, sk.kPremul_AlphaType))
    c = _sup.getCanvas(); c.save(); c.clear(sk.ColorBLACK); dibuja(c, t, i); c.restore()
    return _sup.toarray(colorType=sk.kRGBA_8888_ColorType)[:, :, :3].copy()

if __name__ == "__main__":                   # anuncio.py hoja.png t1 t2 ...
    from PIL import Image
    ts = [float(x) for x in sys.argv[2:]]; n = min(6, len(ts)); sheet = Image.new("RGB", (n * 405, -(-len(ts) // n) * 720))
    for j, t in enumerate(ts): sheet.paste(Image.fromarray(scene(t, round(t * FPS))).resize((405, 720), 1), (j % n * 405, j // n * 720))
    sheet.save(sys.argv[1])
