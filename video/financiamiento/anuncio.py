"""Anuncio: tomas 3D (escena3d.py) + interfaz y textos, con cortes al pulso (120 bpm). KEYS = carpeta de cuadros."""
import json, os
import cv2
from film import *
import film
from pantallas import foto, velo, estado, F, SO
KEYS = Path(os.environ.get("KEYS", H / "cuadros"))
CLARO, TINTA, GRIS, NEGRO = (245, 245, 247), (18, 22, 34), (98, 104, 118), (0, 0, 0)
AZUL = [(0, 136, 255), (38, 92, 255), (112, 72, 246)]; HIELO = [(255, 255, 255), (150, 205, 255), (30, 134, 255)]

# ---- 3D: cuadros renderizados; los que faltan se interpolan por flujo óptico ----
LISTA = lru_cache(9)(lambda e: sorted(int(p.stem[-4:]) for p in KEYS.glob(e + "_*.png")))
@lru_cache(6)
def clave(e, k): return cv2.cvtColor(cv2.imread(str(KEYS / f"{e}_{k:04d}.png"), cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA)
@lru_cache(2)
def flujo(e, a, b):
    g = [cv2.cvtColor(clave(e, k)[..., :3], cv2.COLOR_RGB2GRAY) for k in (a, b)]
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    return d.calc(g[0], g[1], None), d.calc(g[1], g[0], None)
@lru_cache(3)
def cuadro(e, i):
    ks = LISTA(e); i = max(ks[0], min(i, ks[-1])); a = max(k for k in ks if k <= i); b = min(k for k in ks if k >= i)
    if a == b: r = clave(e, a)
    else:
        u = (i - a) / (b - a); A, B = clave(e, a), clave(e, b); f, g = flujo(e, a, b); h, w = A.shape[:2]
        gx, gy = np.meshgrid(np.arange(w, dtype="f4"), np.arange(h, dtype="f4"))
        m = lambda im, fl, k: cv2.remap(im, gx - fl[..., 0] * k, gy - fl[..., 1] * k, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        r = cv2.addWeighted(m(A, f, u), 1 - u, m(B, g, 1 - u), u, 0)
    return sk.Image.fromarray(np.ascontiguousarray(r), sk.kRGBA_8888_ColorType).withDefaultMipmaps()
def pinta(c, e, i=0, x=540, y=960, z=1.0, a=1.0, sombra=0.0):
    p = paint(NEGRO, a)
    if sombra: p.setImageFilter(sk.ImageFilters.DropShadow(0, 46, 40, 40, sk.Color(20, 30, 60, int(255 * sombra))))
    c.drawImageRect(cuadro(e, i), sk.Rect.MakeXYWH(x - 540 * z, y - 960 * z, W * z, HH * z), SO, p)
def suave(p): return p * p * (3 - 2 * p)

# ---- Tipografía cinética ---------------------------------------------------------
def golpe(c, s, y, size, t, a, b=99, color=WHITE, x=540, z0=1.35, face="Bold", d=.34, grad=None):
    """La palabra cae desde grande y desenfocada, sigue creciendo apenas y sale de un tirón."""
    if not a <= t < b: return
    p = arrive(t, a, a + d); q = phase(t, b - .1, b) if b < 99 else 0
    z = mix(z0, 1, p) * (1 + .012 * min(t - a, 3)) * (1 + .10 * q * q); desf = 16 * (1 - phase(t, a, a + .16)) ** 2 + 12 * q * q
    pa = paint(color, phase(t, a, a + .1) * (1 - q)); path = ink(s, size, face).path
    if grad:
        r = path.computeTightBounds(); pa.setShader(sk.GradientShader.MakeLinear([(r.left(), r.top()), (r.right(), r.bottom())], [sk.Color(*g) for g in grad]))
    if desf > .4: pa.setImageFilter(sk.ImageFilters.Blur(desf, desf))
    k = size * .35; c.save(); c.translate(x, y - k); c.scale(z, z); c.translate(0, k); c.drawPath(path, pa); c.restore()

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
    c.save(); c.translate(360, y + 208); c.scale(b, b); text(c, rd(max(0, PRECIO - CUOTA * n)), 0, 0, 96, (8, 128, 60) if n == N else NAVY, e, tn=True); c.restore()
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
        text(c, f"Cuota {k + 1} de {N}", 182, yy + 118, 31, SOFT, a, "Medium", 0); text(c, "− " + rd(cuota(k)), 652, yy + 120, 37, NAVY, a, "Bold", 1, True)
        c.restore()
    c.restore(); c.drawRRect(rr(250, 1570, 220, 8, 4), paint(WHITE, .95))

def fondo(c, claro):
    c.clear(sk.Color(*(CLARO if claro else NEGRO)))
    p = sk.Paint(); cs = [sk.Color(255, 255, 255, 255), sk.Color(255, 255, 255, 0)] if claro else [sk.Color(16, 44, 110, 120), sk.Color(16, 44, 110, 0)]
    p.setShader(sk.GradientShader.MakeRadial((540, 1000), 900, cs)); c.drawRect(sk.Rect.MakeWH(W, HH), p)

# ---- Tomas (los cortes caen en el pulso) -----------------------------------------
def t_canto(c, t, i):
    c.clear(sk.ColorBLACK); pinta(c, "canto", i); p = sk.Paint(); p.setShader(sk.GradientShader.MakeLinear([(0, 1080), (0, 1380)], [sk.Color(0, 0, 0, 0), sk.Color(0, 0, 0, 190)])); c.drawRect(sk.Rect.MakeWH(W, HH), p); golpe(c, "Estrena.", 1440, 236, t, -.3, 1)
def t_lente(c, t, i):
    c.clear(sk.ColorBLACK); pinta(c, "lente", i, y=1010); golpe(c, "Celular.", 1440, 236, t, 1, 2)
LENTE = (523, 871)                          # centro del lente principal en el último cuadro de "lente"
def t_zoom(c, t, i):
    """La cámara atraviesa el lente y sale a la foto."""
    c.clear(sk.ColorBLACK); p = phase(t, 0, .62); z = 36 ** (p ** 1.7); x, y = LENTE; u = p ** 1.7; cx, cy = mix(x, 540, u), mix(y, 960, u)
    c.save(); c.translate(cx, cy); c.scale(z, z); c.translate(-x, -y); pinta(c, "lente", 29, y=1010); c.restore()
    rad = 34 * z * phase(t, .02, .2)
    c.save(); m = sk.Path(); m.addCircle(cx, cy, rad); c.clipPath(m, True)
    q = 1.0 + .55 * (1 - arrive(t, .1, 1.2)) + .05 * phase(t, .6, 2); c.translate(540, 960); c.scale(q, q); c.translate(-540, -960); foto(c, "beach", W, HH, .40, .5); c.restore()
    velo(c, W, HH, .55 * phase(t, .5, .8), 0, 0, .45); golpe(c, "Tu mundo,", 420, 178, t, .62, 1.9); golpe(c, "más cerca.", 600, 178, t, 1.0, 1.9)
@lru_cache(16)
def base(e):
    """Borde inferior visible del equipo (0-1) y su color medio, para el reflejo y el resplandor."""
    A = clave(e, 0); m = A[..., 3] > 200; return np.where(m.any(1))[0][-1] / A.shape[0], tuple(int(v) for v in A[..., :3][m].mean(0))
def equipo(c, e, x, y, z, claro, luz):
    """Equipo con resplandor, reflejo en el piso y un barrido de luz que solo toca su superficie."""
    b, color = base(e); caja = sk.Rect.MakeXYWH(x - 540 * z, y - 960 * z, W * z, HH * z); piso = y + (b - .5) * HH * z
    if not claro:
        k = max(color) or 1; g = tuple(min(255, int(v * 190 / k)) for v in color); p = sk.Paint()
        p.setShader(sk.GradientShader.MakeRadial((x, y), 620 * z, [sk.Color(*g, 74), sk.Color(*g, 0)])); c.drawRect(sk.Rect.MakeWH(W, HH), p)
    alto = 250 * z + 60; c.saveLayer(sk.Rect.MakeXYWH(caja.left(), piso - 40, caja.width(), alto + 40), None)
    c.save(); c.translate(0, 2 * piso + 6); c.scale(1, -1); c.drawImageRect(cuadro(e, 0), caja, SO, paint(NEGRO, .34 if not claro else .20)); c.restore()
    p = sk.Paint(BlendMode=sk.BlendMode.kDstIn); p.setShader(sk.GradientShader.MakeLinear([(0, piso), (0, piso + alto)], [sk.Color(0, 0, 0, 255), sk.Color(0, 0, 0, 0)])); c.drawPaint(p); c.restore()
    c.saveLayer(None, None); pinta(c, e, x=x, y=y, z=z)
    if 0 < luz < 1:
        q = x + mix(-900, 900, luz) * z; p = sk.Paint(BlendMode=sk.BlendMode.kSrcATop); o = 255 if claro else 200
        p.setShader(sk.GradientShader.MakeLinear([(q - 130 * z, y - 50 * z), (q + 130 * z, y + 50 * z)], [sk.Color(255, 255, 255, 0), sk.Color(255, 255, 255, o // 3), sk.Color(255, 255, 255, 0)])); c.drawPaint(p)
    c.restore()
SALIDA = 99.0                                # fin de la toma actual, en su propio reloj
def lote(c, t, a, titulo, sub, items, y=1080, z=1.0, claro=False, y0=390, size=176, ps=50, ly=1505):
    """Un grupo de equipos entra en cascada, cada uno con su nombre debajo."""
    fondo(c, claro); m = 1 + .05 * phase(t, a, a + 2); n = len(items)
    for k in sorted(range(n), key=lambda k: -abs(k - (n - 1) / 2) if n > 1 else 0):
        e, nom, x, dy, zz = items[k]; p = settle(t, a + .06 * k, a + .06 * k + .5); X, Y = 540 + (x - 540) * m, y + dy
        equipo(c, e, X, mix(Y + 1300, Y, p), z * zz * m, claro, phase(t, a + .3 + .08 * k, a + 1.15 + .08 * k))
    for k, (e, nom, x, dy, zz) in enumerate(items):
        if nom: golpe(c, nom, ly, ps, t, a + .25 + .07 * k, SALIDA, x=540 + (x - 540) * m, color=TINTA if claro else WHITE, z0=1.1, face="SemiBold")
    golpe(c, titulo, y0, size, t, a + .05, SALIDA, color=TINTA if claro else WHITE, z0=1.25)
    if sub: golpe(c, sub, y0 + 92, 56, t, a + .3, SALIDA, color=GRIS if claro else PALE, z0=1.05, face="Medium")
def t_iphone(c, t, i): lote(c, t, 0, "iPhone", "y sus versiones", (("ip16", "16 Pro Max", 196, 0, .67), ("ip17", "17 Pro Max", 540, 0, .67), ("ip18", "18 Pro Max", 884, 0, .67)), ps=46, ly=1512)
def t_duo(c, t, i): lote(c, t, 0, "iPhone Duo", "El plegable", (("duo", "", 540, 0, 1),), y=1080, z=1.04)
def t_galaxy(c, t, i): lote(c, t, 0, "Galaxy", "La línea Ultra", (("s25", "S25 Ultra", 295, 0, .90), ("s26", "S26 Ultra", 785, 0, .90)), ps=58, y=1060, ly=1640)
def t_galaxya(c, t, i): lote(c, t, 0, "Galaxy A", "Los más económicos", (("a15", "A15", 295, 0, .90), ("a17", "A17", 785, 0, .90)), claro=True, ps=64, y=1060, ly=1640)
def t_mac(c, t, i): lote(c, t, 0, "MacBook + iPad", "", (("lap", "", 610, -70, 1.0), ("tab", "", 290, 150, .56)), claro=True, size=128)
def t_buds(c, t, i): lote(c, t, 0, "Audífonos", "", (("buds", "", 540, 0, 1),), z=1.12, claro=True, size=170)
def t_tele(c, t, i): lote(c, t, 0, "Smart TV", "Samsung · Hyundai · TCL", (("tele", "", 540, 0, 1),), z=1.16, claro=True)
def t_giro(c, t, i):
    fondo(c, False); q = suave(phase(t, 3.72, 4.0)) ** 2; pinta(c, "giro", i, y=1060, z=1.0 + .03 * phase(t, 2, 4) + 1.5 * q, a=1 - phase(t, 3.92, 4))
    golpe(c, "El que tú quieras.", 320, 104, t, 2.62, 3.8)
def t_precio(c, t, i):
    fondo(c, True); u = suave(phase(t, 5.22, 5.62)); c.save(); c.translate(0, -1500 * u)
    golpe(c, rd(CUOTA), 960, 200, t, 4, grad=AZUL, z0=1.8, d=.42); golpe(c, "por quincena.", 1100, 118, t, 4.5, color=TINTA)
    golpe(c, f"Ejemplo: equipo de {rd(PRECIO)}", 1204, 42, t, 4.75, color=GRIS, face="Medium", z0=1.05); golpe(c, "El monto varía según el equipo.", 1262, 42, t, 4.85, color=GRIS, face="Medium", z0=1.05); c.restore()
@lru_cache(1)
def rect(): return json.load(open(KEYS / "pantalla.json"))
def t_nomina(c, t, i):
    e = settle(t, 5.22, 5.85); pul = sum((1 - phase(film.FR, x, x + .2)) ** 2 for x in TICKS if film.FR >= x - 1e-6)
    z = 1.27 * (1 + .05 * suave(phase(t, 5.6, 9)) + .006 * min(pul, 2)); s = phase(t, 8.78, 9.0) ** 2; z *= 1 + .9 * s
    y0 = mix(2700, 1050, e); c.save(); c.translate(540, y0); c.rotate(-7 * (1 - e)); c.translate(-540, -y0); pinta(c, "frontal", 0, y=y0, z=z, sombra=.30)
    l, tp, r, b = rect(); x, y, w, h = 540 + (l - .5) * W * z, y0 + (tp - .5) * HH * z, (r - l) * W * z, (b - tp) * HH * z
    c.save(); c.clipRRect(rr(x, y, w, h, .078 / .684 * w), True); c.translate(x, y); c.scale(w / 720, h / 1600); interfaz(c, t); c.restore(); c.restore()
    golpe(c, "Directo de tu nómina.", 306, 90, t, 5.6, 8.85, color=TINTA)
def t_cero(c, t, i):
    fondo(c, False); golpe(c, "0%", 1000, 600, t, 9, 11, grad=HIELO, z0=2.6, d=.5)
    golpe(c, "de interés*", 1190, 158, t, 9.5, 11); golpe(c, f"{N} cuotas de {rd(CUOTA)}", 1310, 68, t, 10, 11, color=PALE, face="SemiBold", z0=1.1)
def t_tuyo(c, t, i):
    fondo(c, True); m = 1 + .035 * phase(t, 12.5, 15)
    for e, x, y, z, a in (("tele", 540, 860, 1.02, 12.5), ("lap", 600, 1180, .80, 12.55), ("tab", 215, 1200, .46, 12.6), ("ip18", 890, 1240, .56, 12.66), ("s26", 720, 1270, .56, 12.7), ("buds", 440, 1390, .50, 12.75)):
        p = settle(t, a, a + .55); pinta(c, e, x=540 + (x - 540) * m, y=mix(2300, 1000 + (y - 1000) * m, p), z=z * m, sombra=.26)
    golpe(c, "Lo saldas.", 370, 158, t, 12.75, color=TINTA); golpe(c, "Es tuyo.", 540, 158, t, 13.5, grad=AZUL)
def t_fin(c, t, i):
    fondo(c, False); p = arrive(t, 15.0, 15.5); w = 820 * mix(1.3, 1, p); h = w * LOGO.height() / LOGO.width()
    c.drawImageRect(LOGO, sk.Rect.MakeXYWH(540 - w / 2, 480 - h / 2, w, h), SO, paint(WHITE, phase(t, 15, 15.14)))
    golpe(c, "¿Tu empresa aún", 800, 92, t, 15.5, z0=1.12); golpe(c, "no lo ofrece?", 905, 92, t, 15.62, z0=1.12)
    if t >= 16: boton(c, 1090, mix(.8, 1, settle(t, 16, 16.45)), phase(t, 16, 16.1))
    line(c, "Santo Domingo y Punta Cana", 1290, 44, PALE, t, 16.4, face="SemiBold")
    for k, s in enumerate(("Para empleados con 6 meses o más en empresas aliadas.", "Sujeto a aprobación. Precio de ejemplo.", "*Salvo disposición expresa de la Gerencia General.", "Imágenes ilustrativas. Las marcas son de sus respectivos dueños.")):
        line(c, s, 1370 + 44 * k, 31, PALE, t, 16.6, face="Medium")

def boton(c, y, z=1.0, a=1.0):
    c.save(); c.translate(540, y); c.scale(z, z)
    c.drawRRect(rr(-420, -91, 840, 210, 105), paint((0, 0, 0), .35 * a, MaskFilter=sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, 22)))
    c.drawRRect(rr(-420, -105, 840, 210, 105), paint(WA, a)); c.save(); c.translate(-368, -56); c.scale(4.65, 4.65); WAICON.render(c); c.restore()
    text(c, "Escríbenos por WhatsApp", -222, -28, 42, NAVY, a, "SemiBold", 0); text(c, TELEFONO, -224, 58, 88, NAVY, a, "Bold", 0); c.restore()

# (inicio en el anuncio, toma, inicio en el reloj propio de la toma)
TOMAS = ((0, t_canto, 0), (1, t_lente, 1), (2, t_zoom, 0), (4, t_giro, 2), (6, t_iphone, 0), (7.5, t_duo, 0), (9, t_galaxy, 0), (10.5, t_galaxya, 0), (12, t_mac, 0), (13, t_buds, 0), (14, t_tele, 0),
         (15, t_precio, 4), (20, t_cero, 9), (22, t_tuyo, 12.5), (25, t_fin, 15))
EMPUJE = {6, 7.5, 9, 10.5, 12, 13, 14, 15}      # cortes con empuje de cámara
OSCURAS = (t_giro, t_iphone, t_duo, t_galaxy, t_cero)
@lru_cache(2)
def marca_mono(color): return sk.Paint(ColorFilter=sk.ColorFilters.Blend(sk.Color(*color), sk.BlendMode.kSrcIn), AntiAlias=True)
def dibuja(c, t, i):
    global SALIDA
    g = i / FPS; a, f, a0 = [x for x in TOMAS if x[0] <= g + 1e-6][-1]; t = max(t, a) - a + a0; film.FR = g - a + a0
    fin = next((x[0] for x in TOMAS if x[0] > a), 99); SALIDA = fin - a - .06; ahora = t - a0 + a
    e = 1 + (.10 * (1 - arrive(ahora, a, a + .4)) if a in EMPUJE else 0) + (.16 * phase(ahora, fin - .16, fin) ** 2 if fin in EMPUJE else 0)
    c.save(); c.translate(540, 960); c.scale(e, e); c.translate(-540, -960); f(c, t, i - round(a * FPS)); c.restore()
    if f is t_precio and film.FR >= 5.2: t_nomina(c, t, 0)
    if g >= 4 and f is not t_fin and not 5.7 <= g < 6:
        h = 250 * LOGO.height() / LOGO.width(); c.drawImageRect(LOGO, sk.Rect.MakeXYWH(415, 104, 250, h), SO, marca_mono(WHITE if f in OSCURAS else TINTA))
def samples(t):
    """Desenfoque de movimiento solo donde algo se mueve rápido."""
    return 6 if any(a - .3 <= t < a + .5 for a in (2.3, 4, 6, 7.5, 9, 10.5, 12, 13, 14, 15, 16.45, 20, 22.1, 25, 26)) else 2

# grano muy fino: evita franjas en los degradados al comprimir
GRANO = [np.repeat(np.random.default_rng(k).normal(0, 1.3, (HH, W, 1)).round().astype("i2"), 3, 2) for k in range(4)]
_sup = None
def scene(t, i=0):
    global _sup
    if _sup is None: _sup = sk.Surface.MakeRaster(sk.ImageInfo.Make(W, HH, sk.kRGBA_8888_ColorType, sk.kPremul_AlphaType))
    c = _sup.getCanvas(); c.save(); c.clear(sk.ColorBLACK); dibuja(c, t, i); c.restore()
    a = _sup.toarray(colorType=sk.kRGBA_8888_ColorType)[:, :, :3]
    return cv2.add(a, GRANO[i % 4], dtype=cv2.CV_8U)

if __name__ == "__main__":                   # anuncio.py hoja.png t1 t2 ...
    from PIL import Image
    ts = [float(x) for x in sys.argv[2:]]; n = min(6, len(ts)); sheet = Image.new("RGB", (n * 405, -(-len(ts) // n) * 720))
    for j, t in enumerate(ts): sheet.paste(Image.fromarray(scene(t, round(t * FPS))).resize((405, 720), 1), (j % n * 405, j // n * 720))
    sheet.save(sys.argv[1])
