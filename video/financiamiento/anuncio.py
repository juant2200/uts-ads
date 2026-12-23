"""Anuncio de 30 s: equipos 3D animados (equipos3d.py) + tipografía, componentes y transiciones, al pulso (120 bpm).
KEYS = carpeta de cuadros 3D, TEX = carpeta de wallpapers (fondos.py).  Prueba: anuncio.py hoja.png t1 t2 ..."""
import os
import cv2
from film import *
import film
KEYS = Path(os.environ.get("KEYS", H / "cuadros")); TEX = Path(os.environ.get("TEX", H / "texturas"))
SO = sk.SamplingOptions(sk.FilterMode.kLinear, sk.MipmapMode.kLinear)
CLARO, TINTA, GRIS, NEGRO, BORDE = (245, 245, 247), (22, 24, 30), (110, 114, 124), (0, 0, 0), (206, 210, 217)
AZUL = [(0, 122, 255), (70, 84, 255), (150, 70, 240)]; HIELO = [(255, 255, 255), (150, 205, 255), (30, 134, 255)]
LISTA = lru_cache(12)(lambda e: sorted(int(p.stem[-4:]) for p in KEYS.glob(e + "_*.png")))
@lru_cache(10)
def cuadro(e, i):
    ks = LISTA(e); i = min(ks, key=lambda k: abs(k - i)); a = cv2.imread(str(KEYS / f"{e}_{i:04d}.png"), cv2.IMREAD_UNCHANGED)
    a = cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA); return sk.Image.fromarray(np.ascontiguousarray(a), sk.kRGBA_8888_ColorType).withDefaultMipmaps()
@lru_cache(16)
def piso(e): m = cv2.imread(str(KEYS / f"{e}_{LISTA(e)[-1]:04d}.png"), cv2.IMREAD_UNCHANGED)[..., 3] > 200; return np.where(m.any(1))[0][-1] / m.shape[0]
def suave(p): return p * p * (3 - 2 * p)
def expo(p): return 0 if p <= 0 else 1 if p >= 1 else (2 ** (20 * p - 10) / 2 if p < .5 else (2 - 2 ** (-20 * p + 10)) / 2)
def grad(cs, a, b): return sk.GradientShader.MakeLinear([a, b], [sk.Color(*g) for g in cs])

def pinta(c, e, i=0, x=540, y=960, z=1.0, a=1.0, sombra=0.0):
    p = paint(NEGRO, a)
    if sombra: p.setImageFilter(sk.ImageFilters.DropShadow(0, 40 * z, 34 * z, 34 * z, sk.Color(20, 26, 44, int(255 * sombra))))
    c.drawImageRect(cuadro(e, i), sk.Rect.MakeXYWH(x - 540 * z, y - 960 * z, W * z, HH * z), SO, p)
def equipo(c, e, i, y, z, claro, x=540):
    """Cuadro 3D con reflejo en el piso que se desvanece."""
    b = y + (piso(e) - .5) * HH * z + 8; h = 260 * z; c.saveLayer(sk.Rect.MakeXYWH(0, b - 30, W, h + 60), None)
    c.save(); c.translate(0, 2 * b); c.scale(1, -1); pinta(c, e, i, x, y, z, .16 if claro else .30); c.restore()
    p = sk.Paint(BlendMode=sk.BlendMode.kDstIn); p.setShader(grad([(0, 0, 0, 255), (0, 0, 0, 0)], (0, b), (0, b + h))); c.drawPaint(p); c.restore()
    pinta(c, e, i, x, y, z)

# ---- Fondos: la luz del wallpaper, muy difusa y en movimiento ----
@lru_cache(8)
def halo(n):
    a = cv2.resize(cv2.imread(str(TEX / f"{n}.png")), (90, 160), interpolation=cv2.INTER_AREA); a = cv2.GaussianBlur(a, (0, 0), 14); return sk.Image.fromarray(np.ascontiguousarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGBA)), sk.kRGBA_8888_ColorType)
def fondo(c, claro, luz="portal", g=0.0, k=1.0):
    c.drawRect(sk.Rect.MakeWH(W, HH), paint(CLARO if claro else (3, 4, 8)))
    c.saveLayer(None, None); c.save(); c.translate(540, 1000); c.rotate(18 * np.sin(g * .5)); c.scale(1.35, 1.35); c.drawImageRect(halo(luz), sk.Rect.MakeXYWH(-720, -1000, 1440, 2000), sk.SamplingOptions(sk.CubicResampler.Mitchell()), paint(NEGRO, (.13 if claro else .62) * k)); c.restore()
    p = sk.Paint(BlendMode=sk.BlendMode.kDstIn); p.setShader(sk.GradientShader.MakeRadial((540, 1010), 860, [sk.Color(0, 0, 0, 255), sk.Color(0, 0, 0, 120), sk.Color(0, 0, 0, 0)], [0, .45, 1])); c.drawPaint(p); c.restore()

# ---- Tipografía ----
def trazo(c, s, x, y, size, face, al, p, desf=0.0):
    if desf > .4: p.setImageFilter(sk.ImageFilters.Blur(desf, desf))
    c.save(); c.translate(x, y); c.drawPath(ink(s, size, face, al).path, p); c.restore()
def titulo(c, s, y, size, t, a, color=WHITE, gr=None, face="Bold", paso=.035, x=540, al=.5):
    """Cada letra sube desde el desenfoque, en cascada."""
    if t < a: return
    P = ink(s, size, face, al); r = P.path.computeTightBounds(); sh = grad(gr, (r.left(), 0), (r.right(), 0)) if gr else None
    if t > a + paso * len(s) + .5:
        p = paint(color); sh and p.setShader(sh); trazo(c, s, x, y, size, face, al, p); return
    n = len(s); w = r.width() / max(1, n)
    for k in range(n):                       # ventana por letra sobre el trazado completo: respeta el kerning
        q = arrive(t, a + paso * k, a + paso * k + .42)
        if q <= 0: continue
        p = paint(color, min(1, q * 1.4)); sh and p.setShader(sh); d = 14 * (1 - q)
        if d > .4: p.setImageFilter(sk.ImageFilters.Blur(d, d))
        c.save(); c.translate(x, y + size * .42 * (1 - q)); g = letras(s, size, face, al)
        if k < len(g): c.drawPath(g[k], p)
        c.restore()
@lru_cache(64)
def letras(s, size, face, al):
    """Separa el texto en letras agrupando contornos que se solapan en horizontal."""
    cs, cur = [], None
    for v, pts in ink(s, size, face, al).path:
        if v == sk.Path.kMove_Verb: cur = sk.Path(); cs.append(cur); cur.moveTo(pts[0])
        elif v == sk.Path.kLine_Verb: cur.lineTo(pts[1])
        elif v == sk.Path.kQuad_Verb: cur.quadTo(pts[1], pts[2])
        elif v == sk.Path.kCubic_Verb: cur.cubicTo(pts[1], pts[2], pts[3])
        elif v == sk.Path.kClose_Verb: cur.close()
    g = []
    for q in sorted(cs, key=lambda q: q.computeTightBounds().left()):
        b = q.computeTightBounds()
        if g and b.left() < g[-1][1] - size * .03: g[-1][0].addPath(q); g[-1][1] = max(g[-1][1], b.right())
        else: g.append([sk.Path(q), b.right()])
    for q, _ in g: q.setFillType(sk.PathFillType.kWinding)
    return [q for q, _ in g]
def sube(c, s, y, size, t, a, color, face="Medium", x=540, al=.5, dy=26):
    p = arrive(t, a, a + .4)
    if p > 0 and s: text(c, s, x, y + dy * (1 - p), size, color, p, face, al)
def logo(c, claro, y=112, w=236, a=1.0): h = w * LOGO.height() / LOGO.width(); c.drawImageRect(LOGO, sk.Rect.MakeXYWH(540 - w / 2, y, w, h), SO, marca(TINTA if claro else WHITE, round(a, 2)))
@lru_cache(64)
def marca(color, a=1.0): return sk.Paint(Color=sk.Color(0, 0, 0, int(255 * a)), ColorFilter=sk.ColorFilters.Blend(sk.Color(*color), sk.BlendMode.kSrcIn), AntiAlias=True)

# ---- Componentes: superficie limpia, esquina redonda y borde gris claro de 1.5 px ----
def panel(c, x, y, w, h, r, claro=True, a=1.0, sombra=.10):
    if a <= 0: return
    if claro and sombra: c.drawRRect(rr(x, y + 16, w, h, r), paint((30, 38, 60), sombra * a, MaskFilter=sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, 26)))
    c.drawRRect(rr(x, y, w, h, r), paint(WHITE, a if claro else .09 * a)); borde(c, x, y, w, h, r, claro, a)
def borde(c, x, y, w, h, r, claro=True, a=1.0): c.drawRRect(rr(x + 1, y + 1, w - 2, h - 2, r - 1), paint(BORDE if claro else WHITE, a if claro else .34 * a, Style=sk.Paint.kStroke_Style, StrokeWidth=2))
def chip(c, s, x, y, t, a, claro, size=40):
    q = settle(t, a, a + .45)
    if t < a: return
    w = ink(s, size, "Medium").path.computeTightBounds().width() + size * 1.5; h = size * 1.9; o = phase(t, a, a + .12)
    c.save(); c.translate(x, y + 30 * (1 - q)); z = mix(.8, 1, q); c.scale(z, z); panel(c, -w / 2, -h / 2, w, h, h / 2, claro, o, .06); text(c, s, 0, size * .35, size, TINTA if claro else WHITE, o, "Medium"); c.restore()

# ---- Escenas: f(lienzo, reloj propio, cuadro propio) ----
def s_macro(c, t, i):
    fondo(c, False, "tv" if i < 30 else "mac", t, .8); pinta(c, "macros", i, z=1 + .05 * ((i % 15) / 15))
    p = sk.Paint(); p.setShader(grad([(0, 0, 0, 0), (0, 0, 0, 200)], (0, 1200), (0, 1560))); c.drawRect(sk.Rect.MakeWH(W, HH), p)
    titulo(c, "Estrena.", 1600, 220, t, .04) if t < 1 else titulo(c, "Celular.", 1600, 220, t, 1.02)
def s_giro(c, t, i):
    fondo(c, False, "tv", t); equipo(c, "giro", i, 1040, 1.12, False); titulo(c, "El que tú quieras.", 330, 112, t, .75)
def linea(e, nom, sub, chips, claro, luz, y=1010, z=1.0, size=170, cy=1610, r=True):
    def f(c, t, i):
        fondo(c, claro, luz, t); equipo(c, e, i, y, z, claro)
        titulo(c, nom, 372, size, t, .02, TINTA if claro else WHITE); sube(c, sub, 462, 54, t, .22, GRIS if claro else (176, 184, 200))
        for k, (s, x) in enumerate(chips): chip(c, s, x, cy, t, .35 + .07 * k, claro, 38 if len(chips) > 2 else 44)
    return f
s_iphone = linea("iphones", "iPhone", "y sus versiones", (("16 Pro Max", 196), ("17 Pro Max", 540), ("18 Pro Max", 884)), False, "tv", cy=1530)
s_duo = linea("duo", "iPhone Duo", "El plegable", (), False, "duo", y=1040, z=1.02)
s_galaxy = linea("galaxy", "Galaxy", "La línea Ultra", (("S25 Ultra", 284), ("S26 Ultra", 796)), False, "mac")
s_galaxya = linea("galaxya", "Galaxy A", "Los más económicos", (("A15", 284), ("A17", 796)), True, "duo")
s_mac = linea("mac", "MacBook + iPad", "Para trabajar y estudiar", (), True, "mac", z=1.0, y=1010, size=128)
s_buds = linea("buds", "Audífonos", "Tu música, sin cables", (), True, "duo", z=.94, y=1040)
s_tv = linea("tv", "Smart TV", "", (("Samsung", 250), ("Hyundai", 560), ("TCL", 826)), True, "tv", z=1.14, y=1000, cy=1530)
# cuadrícula "bento": (equipo, cuadro, nombre, x, y, ancho, alto, claro, wallpaper, escala, dy)
BENTO = (("iphones", 59, "iPhone", 60, 540, 580, 500, False, "tv", .52, 40), ("galaxy", 44, "Galaxy", 660, 540, 360, 500, False, "mac", .335, 36), ("mac", 44, "MacBook + iPad", 60, 1060, 580, 370, True, "mac", .44, 40),
         ("buds", 29, "Audífonos", 660, 1060, 360, 370, True, "duo", .255, 40), ("duo", 44, "iPhone Duo", 60, 1450, 440, 340, False, "duo", .36, 34), ("tv", 29, "Smart TV", 520, 1450, 500, 340, True, "tv", .42, 36))
def bento(c, t, a, y0=0, k=1.0, nombres=True):
    for n, (e, i, nom, x, y, w, h, cl, luz, z, dy) in enumerate(BENTO):
        q = settle(t, a + .055 * n, a + .055 * n + .5); o = phase(t, a + .055 * n, a + .055 * n + .1)
        if o <= 0: continue
        c.save(); c.translate(x + w / 2, y + y0 + h / 2 + 90 * (1 - q)); v = mix(.72, 1, q); c.scale(v, v); c.translate(-w / 2, -h / 2)
        panel(c, 0, 0, w, h, 38, True, o); c.save(); c.clipRRect(rr(0, 0, w, h, 38), True)
        c.save(); u = max(w / W, h / HH) * 1.15; c.translate(w / 2, h / 2); c.scale(u, u); c.translate(-540, -960); fondo(c, cl, luz, t + n, 1.1); c.restore()
        pinta(c, e, i, w / 2, h / 2 + dy + (0 if e != "buds" else 18) , z * (1 + .03 * phase(t, a, a + 3))); c.restore(); borde(c, 0, 0, w, h, 38, cl, o)
        text(c, nom, 30, 54, 32, TINTA if cl else WHITE, o, "SemiBold", 0); c.restore()
def s_bento(c, t, i):
    fondo(c, True, "duo", t, .7); titulo(c, "Todo, a tu alcance.", 400, 112, t, .02, TINTA); bento(c, t, .02)
def odometro(c, n, y, size, t, a, gr):
    """RD$ con dígitos que ruedan hasta quedar en su cifra."""
    s = rd(n); P = lambda q: ink(q, size, "Bold", 0, True).path; adv = lambda q: ink(q + "|", size, "Bold", 0, True).path.computeTightBounds().right() - ink("|", size, "Bold", 0, True).path.computeTightBounds().right()
    tot = adv(s); x0 = 540 - tot / 2; c.saveLayer(sk.Rect.MakeXYWH(0, y - size * 1.1, W, size * 1.45), None); x = x0; j = 0
    for k, ch in enumerate(s):
        w = adv(s[:k + 1]) - adv(s[:k])
        if ch.isdigit():
            q = arrive(t, a + .05 * j, a + .55 + .13 * j); v = mix(int(ch) + 10 + 4 * j, int(ch), q); j += 1; b = int(np.floor(v)); f_ = v - b
            for d, o in ((b, f_), (b + 1, f_ - 1)): c.save(); c.translate(x, y + o * size * 1.12); c.drawPath(P(str(d % 10)), paint(NEGRO, phase(t, a, a + .1))); c.restore()
        elif ch != " ": c.save(); c.translate(x, y); c.drawPath(P(ch), paint(NEGRO, phase(t, a, a + .1))); c.restore()
        x += w
    p = sk.Paint(BlendMode=sk.BlendMode.kSrcIn); p.setShader(grad(gr, (x0, 0), (x0 + tot, 0))); c.drawPaint(p)
    p = sk.Paint(BlendMode=sk.BlendMode.kDstIn); y0, y1 = y - size * 1.08, y + size * .33; p.setShader(sk.GradientShader.MakeLinear([(0, y0), (0, y1)], [sk.Color(0, 0, 0, 0), sk.Color(0, 0, 0, 255), sk.Color(0, 0, 0, 255), sk.Color(0, 0, 0, 0)], [0, .20, .80, 1])); c.drawPaint(p); c.restore()
def s_precio(c, t, i):
    fondo(c, True, "duo", t); titulo(c, "Llévatelo por", 690, 92, t, .02, TINTA); odometro(c, CUOTA, 930, 190, t, .06, AZUL); titulo(c, "por quincena", 1070, 104, t, .45, TINTA)
    chip(c, f"{N} quincenas", 300, 1220, t, .72, True, 42); chip(c, "Descuento por nómina", 738, 1220, t, .82, True, 42)
    sube(c, f"Ejemplo: equipo de {rd(PRECIO)}. El monto varía según el equipo.", 1350, 35, t, .95, GRIS)
PAGOS = [0, .375, .625, .875, 1.0, 1.25, 1.375, 1.5, 1.75, 1.875, 2.0, 2.125]
def s_nomina(c, t, i):
    """Anillo de 12 cuotas que se completa mientras entran los descuentos."""
    fr = i / FPS; n = sum(fr >= p - 1e-6 for p in PAGOS); fondo(c, True, "duo", t); titulo(c, "Directo de tu nómina.", 372, 98, t, 0, TINTA)
    e = settle(t, -.1, .4); cx, cy, R = 540, 790, 250; z = mix(.8, 1, e) * (1 + .018 * sum((1 - phase(fr, p, p + .16)) for p in PAGOS if fr >= p)); c.save(); c.translate(cx, cy); c.scale(z, z)
    c.drawCircle(0, 16, R + 62, paint((30, 38, 60), .10, MaskFilter=sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, 30))); c.drawCircle(0, 0, R + 62, paint(WHITE)); c.drawCircle(0, 0, R + 61, paint(BORDE, 1, Style=sk.Paint.kStroke_Style, StrokeWidth=2))
    caja = sk.Rect.MakeLTRB(-R, -R, R, R)
    for k in range(N):
        a0 = -90 + 30 * k + 6; st = dict(Style=sk.Paint.kStroke_Style, StrokeWidth=26, StrokeCap=sk.Paint.kRound_Cap); c.drawArc(caja, a0, 18, False, paint((232, 234, 239), 1, **st)); q = arrive(t, PAGOS[k], PAGOS[k] + .22)
        if q > 0: u = k / (N - 1); c.drawArc(caja, a0, max(.1, 18 * q), False, paint(col(AZUL[0], AZUL[1], u * 2) if u < .5 else col(AZUL[1], AZUL[2], u * 2 - 1), 1, **st))
    fin = phase(t, 2.16, 2.3); text(c, "Te queda por pagar", 0, -58, 36, GRIS, 1 - fin, "Medium"); text(c, rd(max(0, PRECIO - CUOTA * n)), 0, 30, 70, TINTA, 1 - fin, tn=True); text(c, f"{n} de {N} cuotas", 0, 96, 36, GRIS, 1 - fin, "Medium")
    if fin > 0: text(c, "¡Listo!", 0, 88, 104, TINTA, fin); check(c, 0, -76, 52, phase(t, 2.18, 2.45), AZUL[0], 17)
    c.restore(); s = sum(arrive(t, p, p + .24) for p in PAGOS); c.save(); c.clipRect(sk.Rect.MakeXYWH(0, 1146, W, 700))
    for k in range(n):
        q = arrive(t, PAGOS[k], PAGOS[k] + .24); pos = s - k - 1; y = 1180 + max(0, pos) * 150 - 40 * (1 - q); a = q * (1 - phase(pos, 2.7, 3.9))
        if a <= .01: continue
        v = mix(.92, 1, q) * (1 - .025 * min(4, pos)); c.save(); c.translate(540, y + 62); c.scale(v, v); c.translate(-540, -y - 62); panel(c, 100, y, 880, 126, 36, True, a, .07)
        c.drawCircle(168, y + 63, 32, paint((232, 242, 255), a)); check(c, 168, y + 63, 14, phase(t, PAGOS[k] + .05, PAGOS[k] + .22), AZUL[0], 6); d, m = FECHAS[k].split()
        text(c, f"Cuota {k + 1} de {N}", 226, y + 58, 38, TINTA, a, "SemiBold", 0); text(c, f"Nómina del {d} de {MES[m]}", 226, y + 98, 29, GRIS, a, "Medium", 0); text(c, "− " + rd(cuota(k)), 940, y + 76, 40, TINTA, a, "SemiBold", 1, True); c.restore()
    c.restore()
@lru_cache(4)
def tex(n): return sk.Image.open(str(TEX / f"{n}.png")).withDefaultMipmaps()
def s_cero(c, t, i):
    """El 0% es una ventana: el wallpaper fluye por dentro de los números."""
    fondo(c, False, "duo", t, .8); q = arrive(t, 0, .5); z = mix(1.7, 1, q) * (1 + .02 * t); P = ink("0%", 640, "Bold").path; c.save(); c.translate(540, 780); c.scale(z, z); c.translate(0, 230)
    p = paint(WHITE, phase(t, 0, .12)); m = sk.Matrix(); m.setScale(1.1, .8); m.postTranslate(-600 - 60 * t, -1050 + 190 * t); p.setShader(tex("portal").makeShader(sk.TileMode.kMirror, sk.TileMode.kMirror, SO, m)); c.drawPath(P, p); c.drawPath(P, paint(WHITE, .30, Style=sk.Paint.kStroke_Style, StrokeWidth=2)); c.restore()
    titulo(c, "de interés*", 1200, 160, t, .42); chip(c, f"{N} cuotas de {rd(CUOTA)}", 540, 1350, t, .85, False, 48)
def s_tuyo(c, t, i):
    fondo(c, True, "tv", t); titulo(c, "Lo saldas.", 330, 150, t, .02, TINTA); titulo(c, "Es tuyo.", 486, 150, t, .75, gr=AZUL); bento(c, t, .25, 10)
def boton(c, y, z=1.0, a=1.0, brillo=-1):
    c.save(); c.translate(540, y); c.scale(z, z); c.drawRRect(rr(-400, -98, 800, 196, 98), paint(WA, a)); c.drawRRect(rr(-399, -97, 798, 194, 97), paint(WHITE, .45 * a, Style=sk.Paint.kStroke_Style, StrokeWidth=2))
    if 0 < brillo < 1:
        c.save(); c.clipRRect(rr(-400, -98, 800, 196, 98), True); x = mix(-560, 560, brillo); p = sk.Paint(); p.setShader(grad([(255, 255, 255, 0), (255, 255, 255, 120), (255, 255, 255, 0)], (x - 90, -30), (x + 90, 30))); c.drawPaint(p); c.restore()
    c.save(); c.translate(-346, -54); c.scale(4.5, 4.5); WAICON.render(c); c.restore(); text(c, "Escríbenos por WhatsApp", -212, -26, 39, NAVY, a, "SemiBold", 0); text(c, TELEFONO, -214, 56, 82, NAVY, a, "Bold", 0); c.restore()
def s_fin(c, t, i):
    fondo(c, False, "portal", t, 1.25); q = arrive(t, 0, .6); w = 760 * mix(1.25, 1, q); h = w * LOGO.height() / LOGO.width(); p = marca_fin(phase(t, 0, .2), 18 * (1 - q)); c.drawImageRect(LOGO, sk.Rect.MakeXYWH(540 - w / 2, 520 - h / 2, w, h), SO, p)
    titulo(c, "¿Tu empresa aún", 840, 96, t, .45, paso=.02); titulo(c, "no lo ofrece?", 950, 96, t, .62, paso=.02)
    if t >= 1: boton(c, 1140, mix(.8, 1, settle(t, 1, 1.45)) * (1 + .012 * np.sin(max(0, t - 1.5) * np.pi * 2)), phase(t, 1, 1.12), phase(t, 1.9, 2.6) if t < 3 else phase(t, 3.6, 4.3))
    sube(c, "Santo Domingo y Punta Cana", 1330, 44, t, 1.35, WHITE, "SemiBold")
    for k, s in enumerate(("Para empleados con 6 meses o más en empresas aliadas.", "Sujeto a aprobación. Precio de ejemplo.", "*Salvo disposición expresa de la Gerencia General.", "Imágenes ilustrativas. Las marcas son de sus respectivos dueños.")): sube(c, s, 1430 + 44 * k, 31, t, 1.55, (190, 200, 218))
def marca_fin(a, d): p = paint(WHITE, a); d > .4 and p.setImageFilter(sk.ImageFilters.Blur(d, d)); return p

# ---- Línea de tiempo: (inicio, escena, clara, transición de entrada) ----
TOMAS = ((0, s_macro, False, ""), (2, s_giro, False, "cruza"), (4, s_iphone, False, "cruza"), (6, s_duo, False, "izq"), (7.5, s_galaxy, False, "izq"), (9, s_galaxya, True, "sube"), (10, s_mac, True, "izq"), (11.5, s_buds, True, "izq"), (12.5, s_tv, True, "izq"),
         (13.5, s_bento, True, "tarjeta"), (15, s_precio, True, "cruza"), (17, s_nomina, True, "sube"), (20, s_cero, False, "circulo"), (22, s_tuyo, True, "circulo"), (25, s_fin, False, "tarjeta"))
D = .22                                      # media transición
def toma(c, n, t, i): a, f, _, _ = TOMAS[n]; f(c, t - a, i - round(a * FPS))
def capa(c, z=1.0, dx=0, dy=0, a=1.0, desf=0.0, r=0.0):
    c.save(); c.translate(540 + dx, 960 + dy); c.scale(z, z); c.translate(-540, -960)
    if r: c.clipRRect(rr(0, 0, W, HH, r), True)
    p = paint(NEGRO, a)
    if desf > .5: p.setImageFilter(sk.ImageFilters.Blur(desf, desf, sk.TileMode.kClamp))
    c.saveLayer(sk.Rect.MakeWH(W, HH), p)
def fuera(c): c.restore(); c.restore()
def dibuja(c, t, i):
    n = max(k for k, x in enumerate(TOMAS) if x[0] - D <= t + 1e-6 or k == 0); a, f, cl, tr = TOMAS[n]; u = (t - a + D) / (2 * D)
    if not tr or u >= 1: toma(c, n, t, i)
    else:
        p = expo(u); A = lambda: toma(c, n - 1, t, i); B_ = lambda: toma(c, n, t, i)
        if tr in ("izq", "sube"):
            vx, vy = (1, 0) if tr == "izq" else (0, 1); 
            capa(c, 1, -W * p * vx, -HH * p * vy); A(); fuera(c); capa(c, 1, W * (1 - p) * vx, HH * (1 - p) * vy); B_(); fuera(c)
        elif tr == "cruza":                  # la cámara atraviesa la escena
            c.drawRect(sk.Rect.MakeWH(W, HH), paint(CLARO if cl else (3, 4, 8))); capa(c, mix(.62, 1, arrive(u, .3, 1)), desf=18 * (1 - phase(u, .4, .9))); B_(); fuera(c); w = phase(u, 0, .62)
            if w < 1: capa(c, 1 + 2.6 * w ** 3, a=1 - phase(u, .36, .62), desf=16 * w ** 2); A(); fuera(c)
        elif tr == "circulo":
            A(); c.save(); m = sk.Path(); m.addCircle(540, 960, 1180 * p + 1); c.clipPath(m, True); c.save(); z = mix(1.25, 1, p); c.translate(540, 960); c.scale(z, z); c.translate(-540, -960); B_(); c.restore(); c.restore()
        else:                                # la escena se vuelve tarjeta y se va
            c.save(); z = mix(1.12, 1, p); c.translate(540, 960); c.scale(z, z); c.translate(-540, -960); B_(); c.restore(); w = phase(u, 0, .45); v = phase(u, .35, 1) ** 2; z = mix(1, .74, suave(w)); y = -2000 * v
            capa(c, z, 0, y, r=70 * w + .01); A(); fuera(c); borde(c, 540 - 540 * z, 960 + y - 960 * z, W * z, HH * z, 70 * w * z + 1, True, min(1, w * 3))
    if 1.9 < t < 24.9 and f is not s_fin:
        k = phase(t, 2.1, 2.4); cs = cl if u >= .5 or not tr else TOMAS[n - 1][2]
        if tr and u < 1: k *= phase(abs(2 * u - 1), .55, 1)
        if k > 0: logo(c, cs, a=k)
def samples(t):
    """Más muestras de movimiento dentro de las transiciones."""
    return 12 if any(x[3] and x[0] - D - .02 <= t <= x[0] + D for x in TOMAS) else 2
GRANO = [np.repeat(np.random.default_rng(k).normal(0, 1.1, (HH, W, 1)).round().astype("i2"), 3, 2) for k in range(4)]
_sup = None
def scene(t, i=0):
    global _sup
    if _sup is None: _sup = sk.Surface.MakeRaster(sk.ImageInfo.Make(W, HH, sk.kRGBA_8888_ColorType, sk.kPremul_AlphaType))
    c = _sup.getCanvas(); c.save(); c.clear(sk.ColorBLACK); dibuja(c, t, i); c.restore()
    return cv2.add(_sup.toarray(colorType=sk.kRGBA_8888_ColorType)[:, :, :3], GRANO[i % 4], dtype=cv2.CV_8U)
if __name__ == "__main__":
    from PIL import Image
    ts = [float(x) for x in sys.argv[2:]]; n = min(7, len(ts)); sheet = Image.new("RGB", (n * 360, -(-len(ts) // n) * 640))
    for j, t in enumerate(ts): sheet.paste(Image.fromarray(scene(t, round(t * FPS))).resize((360, 640), 1), (j % n * 360, j // n * 640))
    sheet.save(sys.argv[1])
