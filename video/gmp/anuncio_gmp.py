"""Anuncio de Global Media Partners, 1080x1920, 30 s, 30 fps.  KEYS = cuadros de totem3d.py, GTX = texturas de base.py.  Prueba: anuncio_gmp.py hoja.png t1 t2 ..."""
from base import *
GK = Path(os.environ.get("KEYS", G / "cuadros")); DUR = 30
import json
GTX = Path(os.environ.get("GTX", G / "texturas"))
QUADS = lru_cache(4)(lambda e: json.loads((GK / f"{e}.json").read_text()))
FOTOS = {4: ((112, 485), (258, 513), (253, 787), (102, 803)), 5: ((291, 291), (552, 331), (549, 818), (287, 831)), 6: ((278, 537), (403, 546), (399, 750), (273, 752))}
@lru_cache(3)
def foto(k):
    """Foto de la estación ampliada y con los bordes afinados."""
    a = cv2.imread(str(G / f"assets/estacion-{k}.webp")); a = cv2.resize(a, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4); a = cv2.addWeighted(a, 1.5, cv2.GaussianBlur(a, (0, 0), 2.2), -.5, 0); a = cv2.addWeighted(a, 1.14, cv2.GaussianBlur(a, (0, 0), 60), -.14, 0)          # nitidez y contraste local
    h = cv2.cvtColor(a, cv2.COLOR_BGR2HSV).astype('f4'); h[..., 1] = np.clip(h[..., 1] * 1.08, 0, 255); a = cv2.cvtColor(h.astype('u1'), cv2.COLOR_HSV2BGR)
    return sk.Image.fromarray(np.ascontiguousarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGBA)), sk.kRGBA_8888_ColorType).withDefaultMipmaps()
def estacion(c, k, cx, cy, z, pantalla=None, a=1.0, otra=None):
    """Foto con cámara (punto nativo cx,cy al centro, zoom z) y contenido nítido proyectado en la pantalla."""
    im = foto(k); c.save(); c.translate(540, 960); c.scale(z, z); c.translate(-cx, -cy); c.drawImageRect(im, sk.Rect.MakeWH(im.width() / 2, im.height() / 2), SO, paint(NEGRO, a))
    for q in ((FOTOS[k], otra) if otra else (FOTOS[k],)) if pantalla else ():
        m = sk.Matrix(); m.setPolyToPoly([sk.Point(0, 0), sk.Point(W, 0), sk.Point(W, HH), sk.Point(0, HH)], [sk.Point(*p) for p in q]); c.save(); c.concat(m); c.clipRect(sk.Rect.MakeWH(W, HH), True); pantalla(c); c.restore()
    c.restore()
def sombra(c, y0, y1, a=235, arriba=False): p = sk.Paint(); p.setShader(grad([(2, 5, 12, a if arriba else 0), (2, 5, 12, 0 if arriba else a)], (0, y0), (0, y1))); c.drawRect(sk.Rect.MakeWH(W, HH), p)
@lru_cache(8)
def cuadro3(e, i):
    ks = sorted(int(p.stem[-4:]) for p in GK.glob(e + "_*.png")) if (e, 0) else 0; i = min(ks, key=lambda k: abs(k - i)); a = cv2.imread(str(GK / f"{e}_{i:04d}.png")); a = cv2.resize(a, (W, HH), interpolation=cv2.INTER_CUBIC); a = cv2.addWeighted(a, 1.35, cv2.GaussianBlur(a, (0, 0), 1.8), -.35, 0)
    u = np.arange(256) / 255.; a = cv2.LUT(a, (255 * np.clip(u * (1 + .10 * u), 0, 1)).astype('u1'))          # blancos de pantalla más vivos
    g = cv2.GaussianBlur(cv2.resize(np.maximum(a.astype("i2") - 120, 0).astype("u1"), (270, 480)), (0, 0), 9); a = cv2.addWeighted(a, 1, cv2.resize(g, (W, HH)), .38, 0)          # resplandor de los neones
    return sk.Image.fromarray(np.ascontiguousarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGBA)), sk.kRGBA_8888_ColorType)
def toma3(c, e, i, z=1.0): c.save(); c.translate(540, 960); c.scale(z, z); c.translate(-540, -960); c.drawImage(cuadro3(e, max(0, i)), 0, 0); c.restore()
def en_quad(c, q, f, a=1.0):
    """Dibuja f (lienzo 1080x1920) dentro del cuadrilátero q, con un reflejo suave de cristal."""
    m = sk.Matrix(); m.setPolyToPoly([sk.Point(0, 0), sk.Point(W, 0), sk.Point(W, HH), sk.Point(0, HH)], [sk.Point(*p) for p in q]); c.save(); c.concat(m); c.clipRect(sk.Rect.MakeWH(W, HH), True); c.saveLayer(sk.Rect.MakeWH(W, HH), paint(NEGRO, a)); f(c)
    p = sk.Paint(); p.setShader(grad([(255, 255, 255, 34), (255, 255, 255, 0)], (0, 0), (760, 900))); c.drawRect(sk.Rect.MakeWH(W, HH), p); c.restore(); c.restore()
def neon(c, q, t, a, dur=.6, w=7):
    """Contorno de luz que se dibuja alrededor de la pantalla y luego late con la música."""
    k = arrive(t, a, a + dur)
    if k <= .01: return
    p = sk.Path(); g = 1.035; mx, my = np.mean([v[0] for v in q]), np.mean([v[1] for v in q]); P = [(mx + (x - mx) * (g + .02), my + (y - my) * g) for x, y in q]; p.moveTo(*P[0]); [p.lineTo(*v) for v in P[1:]]; p.close(); la = .65 + .35 * np.exp(-((t * 2) % 1) * 3)
    for ww, al, bl, col in ((w * 5, .55, 22, AZ), (w * 2, .8, 6, AZ), (w, 1, 0, (190, 228, 255))):
        pt = paint(col, al * la, Style=sk.Paint.kStroke_Style, StrokeWidth=ww, StrokeJoin=sk.Paint.kRound_Join, StrokeCap=sk.Paint.kRound_Cap)
        if bl: pt.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, bl))
        e = sk.TrimPathEffect.Make(0, k) if k < 1 else None          # Skia devuelve None cuando el recorte es casi nulo o casi total
        if e is not None: pt.setPathEffect(e)
        c.drawPath(p, pt)
def golpe(t, f=.035): t = round(t * FPS) / FPS; return 1 + f * np.exp(-((t * 2 + 1e-6) % 1) * 5)          # la cámara empuja en cada tiempo (120 bpm); fijo dentro del cuadro para que no salga doble
def quad_foto(k, cx, cy, z): return [(540 + (x - cx) * z, 960 + (y - cy) * z) for x, y in FOTOS[k]]
def quad3(e, i, n, z=1.0): i = max(0, min(89, i)); return [(540 + (x - 540) * z, 960 + (y - 960) * z) for x, y in QUADS(e)[i][n]]
@lru_cache(40)
def um(i): return sk.Image.open(str(GTX / f"um_{i:04d}.png"))
def logo_en(c, im, x, y, w): h = w * im.height() / im.width(); c.drawImageRect(im, sk.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), SO)
@lru_cache(8)
def logo_cliente(n):
    """assets/logos/NOMBRE.png si existe (PNG sin fondo); si no, el nombre en letras."""
    p = G / f"assets/logos/{n}.png"; return sk.Image.open(str(p)) if p.exists() else film.LOGO if n == "united-mobile" else None
# clave, nombre, líneas, icono, colores, ¿logo sobre blanco?
CLIENTES = (("grupo-puntacana", "Grupo Puntacana", ("GRUPO", "PUNTACANA"), "palma", [(0, 58, 92), (0, 132, 168), (118, 220, 214)]), ("united-petroleum", "United Petroleum", ("UNITED", "PETROLEUM"), "bomba", [(0, 60, 150), (0, 122, 214), (110, 200, 255)]),
            ("wendys", "Wendy's", ("WENDY'S",), "rest", [(120, 8, 20), (208, 24, 40), (244, 84, 70)]), ("vista-cana", "Vista Cana", ("VISTA", "CANA"), "casa", [(12, 74, 62), (22, 138, 104), (206, 190, 120)]), ("united-mobile", "United Mobile", ("UNITED", "MOBILE"), "movil", [(6, 14, 40), (10, 52, 140), (0, 138, 255)]))
def cliente(c, k, t):
    """Pantalla de un cliente: facetas en movimiento, tarjeta con su logo o nombre y destello."""
    key, nom, ls, ic, g = CLIENTES[k]; L = logo_cliente(key); r = np.random.default_rng(k + 20); p = sk.Paint(); p.setShader(sk.GradientShader.MakeLinear([(0, 0), (1080, 1920)], [sk.Color(*x) for x in g])); c.drawRect(sk.Rect.MakeWH(W, HH), p); q = settle(t, .02, .5)
    for n in range(24):
        x, y, s = r.uniform(-100, 1180), r.uniform(-100, 2020), r.uniform(220, 560); a = r.uniform(0, 6.28) + t * r.uniform(-.25, .25); v = sk.Path(); [(v.lineTo if j else v.moveTo)(x + 60 * t * (1 if n % 2 else -1) + s * np.cos(a + j * 2.09), y + s * np.sin(a + j * 2.09)) for j in range(3)]; v.close(); c.drawPath(v, paint(WHITE if n % 2 else g[0], .11))
    c.save(); c.translate(540, 900); c.scale(mix(.78, 1, q), mix(.78, 1, q))
    if L is not None:
        osc = key == "united-mobile"; c.drawRRect(rr(-490, -350, 980, 700, 70), paint((8, 12, 26) if osc else WHITE)); logo_en(c, L, 0, 0, 850)
    else:
        c.drawCircle(0, -300, 190, paint(WHITE)); icono(c, ic, 0, -300, 210, g[0], 1, 1.7); m = max(ink(l, 100, "ExtraBold").path.computeTightBounds().width() for l in ls); z = min(230, 100 * 900 / m)
        for j, l in enumerate(ls): text(c, l, 0, 110 + z * 1.02 * j + (40 if len(ls) == 1 else 0), z, WHITE, 1, "ExtraBold")
    c.restore(); x = mix(-900, 1900, phase(t, .25, .95)); p = sk.Paint(); p.setShader(grad([(255, 255, 255, 0), (255, 255, 255, 80), (255, 255, 255, 0)], (x - 220, -80), (x + 220, 80))); c.drawRect(sk.Rect.MakeWH(W, HH), p)
    c.drawRRect(rr(190, 1580, 700, 120, 60), paint(WHITE, .18)); logo_gmp(c, 540, 1640, 230)
def ruleta(c, t, fs, d=.5):
    """Varios anuncios seguidos en la misma pantalla, uno por tiempo, con cambio deslizante."""
    n = int(t / d) % len(fs); u = (t % d); p = expo(min(1, u / .24)); c.save(); c.translate(0, -HH * p); fs[n - 1](c, u + d) if t >= d else None; c.restore(); c.save(); c.translate(0, HH * (1 - p) if t >= d else 0); fs[n](c, u); c.restore()
MUESTRA = [lambda c, u, k=k: creativa(c, k, u) for k in range(4)]; CLIS = [lambda c, u, k=k: cliente(c, k, u + .25) for k in range(5)]

def doble(c, l1, l2, y, size, t, a, paso=.022, s2=None):
    """Titular de GMP: primera línea blanca, segunda celeste, en mayúsculas gruesas."""
    titulo(c, l1, y, size, t, a, WHITE, face="ExtraBold", paso=paso); titulo(c, l2, y + (s2 or size) * 1.12, s2 or size, t, a + .22, CEL, face="ExtraBold", paso=paso)
def fondo_gmp(c, t, k=1.0):
    """Negro a azul marino con líneas de luz que viajan."""
    p = sk.Paint(); p.setShader(grad([(3, 6, 14), (3, 22, 52)], (0, 300), (0, 1920))); c.drawRect(sk.Rect.MakeWH(W, HH), p); p = sk.Paint(); p.setShader(sk.GradientShader.MakeRadial((960, 1500), 1000, [sk.Color(0, 110, 230, int(90 * k)), sk.Color(0, 110, 230, 0)])); c.drawRect(sk.Rect.MakeWH(W, HH), p)
    for n in range(7):
        q = sk.Path(); y = 250 + 250 * n; q.moveTo(-100, y + 160); q.cubicTo(300, y - 120 + 40 * np.sin(t + n), 700, y + 220, 1200, y - 60); L_ = 1420; st = dict(Style=sk.Paint.kStroke_Style); c.drawPath(q, paint(AZ, .10, StrokeWidth=1.5, **st))
        p = paint(CEL, .75, StrokeWidth=2.5, StrokeCap=sk.Paint.kRound_Cap, **st); p.setPathEffect(sk.DashPathEffect.Make([120, L_], -((t * (420 + 60 * n) + 260 * n) % L_))); c.drawPath(q, p)
def tarjeta(c, x, y, w, h, a, r=30): c.drawRRect(rr(x, y, w, h, r), paint((6, 12, 26), .86 * a)); c.drawRRect(rr(x + 1, y + 1, w - 2, h - 2, r - 1), paint(AZ, .75 * a, Style=sk.Paint.kStroke_Style, StrokeWidth=2))
def pastilla(c, s, x, y, t, a, size=40, lleno=True, ic=None):
    if t < a: return
    q = settle(t, a, a + .4); o = phase(t, a, a + .1); w = ink(s, size, "Bold").path.computeTightBounds().width() + size * 1.7 + (size * 1.6 if ic else 0); h = size * 2.05; c.save(); c.translate(x, y + 40 * (1 - q)); c.scale(mix(.8, 1, q), mix(.8, 1, q))
    if lleno: c.drawRRect(rr(-w / 2, -h / 2, w, h, h / 2), paint(AZ, o))
    else: c.drawRRect(rr(-w / 2, -h / 2, w, h, h / 2), paint((6, 14, 30), .82 * o)); c.drawRRect(rr(-w / 2 + 1, -h / 2 + 1, w - 2, h - 2, h / 2 - 1), paint(CEL, .85 * o, Style=sk.Paint.kStroke_Style, StrokeWidth=2))
    if ic: icono(c, ic, -w / 2 + size * 1.35, 0, size * 1.25, WHITE if lleno else CEL, o, 2)
    text(c, s, size * .8 if ic else 0, size * .35, size, WHITE, o, "Bold"); c.restore()

# ---- Escenas ----
def g_tanque(c, t, i):
    p = suave(phase(t, 0, 2.7)); z = zoom(1.52, 2.35, p) * golpe(t, .025); estacion(c, 6, mix(470, 372, p), mix(645, 690, p), z, lambda c: creativa(c, 0, t), otra=((55, 628), (103, 629), (101, 700), (53, 700))); sombra(c, 1050, 1500); sombra(c, 420, 0, 0); p = sk.Paint(); sombra(c, 0, 330, 200, True)
    doble(c, "TU CLIENTE LLENA", "EL TANQUE…", 1490, 98, t, .1, s2=132)
def g_minutos(c, t, i):
    z = golpe(t, .022); toma3(c, "heroe", i, z)
    if i >= 12: Q = quad3("heroe", i, 2, z); en_quad(c, Q, lambda c: ruleta(c, t - .4, CLIS[4:] + MUESTRA[1:] + MUESTRA[:1]), phase(t, .4, .5)); neon(c, Q, t, .55)
    sombra(c, 330, 760, 225, True); doble(c, "Y MIRA", "TU ANUNCIO.", 330, 120, t, .35, s2=134)
    if t > 1.0: q = settle(t, 1.0, 1.4); o = phase(t, 1, 1.1); sombra(c, 1450, 1800, int(200 * o)); text(c, "De 2 a 4 minutos frente a la pantalla", 540, 1700 + 30 * (1 - q), 47, WHITE, o, "SemiBold"); w = 760; c.drawRRect(rr(160, 1744, w, 10, 5), paint(WHITE, .22 * o)); c.drawRRect(rr(160, 1744, max(10, w * arrive(t, 1.1, 2.8)), 10, 5), paint(AZ, o))
def proyecta(k, x, y):
    """Punto de la pantalla (1080x1920) en coordenadas nativas de la foto k."""
    m = cv2.getPerspectiveTransform(np.float32([[0, 0], [W, 0], [W, HH], [0, HH]]), np.float32(FOTOS[k])); v = m @ [x, y, 1]; return v[0] / v[2], v[1] / v[2]
def g_aqui(c, t, i):
    """Señala dónde está la pantalla: contorno de neón, etiqueta y línea."""
    p = suave(phase(t, 0, 2.6)); z = mix(1.75, 1.95, p) * golpe(t, .02); cx, cy = mix(400, 372, p), 628; estacion(c, 6, cx, cy, z, lambda c: ruleta(c, t, MUESTRA)); Q = quad_foto(6, cx, cy, z); c.save(); m = sk.Path(); m.addRect(sk.Rect.MakeWH(W, HH)); m.moveTo(*Q[0]); [m.lineTo(*v) for v in Q[1:]]; m.close(); m.setFillType(sk.PathFillType.kEvenOdd); c.drawPath(m, paint((2, 6, 16), .55 * phase(t, .15, .6))); c.restore(); neon(c, Q, t, .15)
    sombra(c, 330, 700, 235, True); sombra(c, 1330, 1640, 235); doble(c, "TU ANUNCIO, AQUÍ:", "EN EL DISPENSADOR", 330, 96, t, .05, s2=92); k = arrive(t, .55, .85); x0, y0 = (Q[1][0] + Q[2][0]) / 2 + 14, (Q[1][1] + Q[2][1]) / 2; x1, y1 = 800, y0 - 130
    if k > 0: c.drawLine(x0, y0, mix(x0, x1, k), mix(y0, y1, k), paint(CEL, 1, StrokeWidth=5, StrokeCap=sk.Paint.kRound_Cap)); c.drawCircle(x0, y0, 12, paint(WHITE)); pastilla(c, "Pantalla GMP", 838, y1 - 34, t, .75, 42)
    pastilla(c, "Estación United Petroleum", 540, 1680, t, 1.0, 46, False, "bomba")
def g_salta(c, t, i):
    """En la pantalla del dispensador alguien intenta saltar el anuncio: el botón se rompe y el anuncio sigue."""
    v = phase(t, 1.35, 1.95) ** 1.8; e = suave(phase(t, 0, 3))
    def pant(c):
        creativa(c, 0, t); o = phase(t, .15, .27); u = 1 - .10 * np.sin(np.pi * phase(t, .98, 1.16)); g = 9 * np.sin(phase(t, 1.12, 1.45) * 28) * (1 - phase(t, 1.12, 1.45)); c.save(); c.translate(720 + 120 * v, 1745 + 700 * v + g); c.rotate(38 * v); c.scale(u, u); a = o * (1 - phase(v, .7, 1))
        c.drawRRect(rr(-300, -90, 600, 180, 26), paint((10, 12, 18), .92 * a)); c.drawRRect(rr(-298, -88, 596, 176, 24), paint(WHITE, .6 * a, Style=sk.Paint.kStroke_Style, StrokeWidth=4)); text(c, "Saltar anuncio", 0, 24, 70, WHITE, a, "SemiBold"); k = arrive(t, 1.16, 1.32)
        if k > 0: c.drawLine(-330, 80, -330 + 660 * k, 80 - 160 * k, paint((255, 64, 70), a, StrokeWidth=22, StrokeCap=sk.Paint.kRound_Cap))
        c.restore()
    z, cx, cy = (1.70 + .08 * e) * golpe(t, .018), 425, 516; estacion(c, 5, cx, cy, z, pant); px, py = proyecta(5, 720, 1745); bx, by = 540 + (px - cx) * z, 960 + (py - cy) * z
    if .6 < t < 1.7: q = arrive(t, .6, .98); f = 1 - phase(t, 1.4, 1.65); m = phase(t, 1.0, 1.3); c.drawCircle(bx, by, 40 + 90 * m, paint(WHITE, .6 * (1 - m) * (m > 0), Style=sk.Paint.kStroke_Style, StrokeWidth=5)); c.drawCircle(mix(1000, bx, q), mix(1800, by, q), 36, paint(WHITE, .85 * f))
    sombra(c, 330, 640, 255, True); sombra(c, 1560, 1860, 245); doble(c, "NADIE SE SALTA", "TU ANUNCIO.", 320, 106, t, .05, s2=122); pastilla(c, "Sin scroll", 262, 1806, t, 1.55, 42); pastilla(c, "Sin botón de saltar", 698, 1806, t, 1.72, 42, False)
def g_horas(c, t, i):
    """Día y noche: una línea de luz cambia la estación."""
    p = suave(phase(t, 0, 2.6)); um = lambda c: ruleta(c, t, MUESTRA); estacion(c, 5, 440, 600 + 30 * p, (1.62 + .10 * p) * golpe(t, .02), um); q = expo(phase(t, .95, 1.95)); xl = mix(1180, -120, q)
    if q > 0:
        c.save(); m = sk.Path(); m.moveTo(xl + 70, 0); m.lineTo(1300, 0); m.lineTo(1300, HH); m.lineTo(xl - 70, HH); m.close(); c.clipPath(m, True); estacion(c, 6, 372 + 20 * p, 660, 1.75 + .12 * p, um); c.restore()
        for w, a in ((46, .28), (18, .6), (5, 1)): c.drawLine(xl + 70, -10, xl - 70, HH + 10, paint(CEL if w > 5 else WHITE, a, StrokeWidth=w, MaskFilter=sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, w / 3)))
    sombra(c, 0, 520, 220, True); sombra(c, 1130, 1420, 238); titulo(c, "ENCENDIDAS", 330, 118, t, .08, WHITE, face="ExtraBold", paso=.022); n = int(round(24 * arrive(t, .2, 1.3))); o = phase(t, .2, .35); text(c, f"{n}", 312, 1560, 300, CEL, o, "ExtraBold"); text(c, "horas", 536, 1470, 104, WHITE, o, "ExtraBold", 0); text(c, "al día", 536, 1574, 104, WHITE, o, "ExtraBold", 0)
    pastilla(c, "De día", 350, 1712, t, .5, 42, q < .5, "sol"); pastilla(c, "y de noche", 716, 1712, t, .62, 42, q >= .5, "luna")
GENTE = (("turista", "Turistas"), ("bus", "Transporte turístico"), ("taxi", "Taxis"), ("gente", "Gente de la zona"))
def g_publico(c, t, i):
    estacion(c, 4, 330 + 40 * t, 620, 1.62 * golpe(t, .02), lambda c: ruleta(c, t, MUESTRA[1:])); c.drawRect(sk.Rect.MakeWH(W, HH), paint((3, 8, 20), .42)); sombra(c, 0, 620, 215, True); sombra(c, 900, 1900, 215); doble(c, "LLEGAS AL PÚBLICO", "QUE BUSCAS.", 380, 94, t, .05, s2=124)
    for k, (ic, s) in enumerate(GENTE):
        a = .3 + .25 * k; q = settle(t, a, a + .45); o = phase(t, a, a + .1); y = 660 + 250 * k
        if o <= 0: continue
        c.save(); c.translate((1 - q) * (700 if k % 2 else -700), 0); tarjeta(c, 80, y, 920, 212, o, 34); c.drawCircle(206, y + 106, 68, paint(AZ, o)); icono(c, ic, 206, y + 106, 82, WHITE, o, 1.7); text(c, s, 318, y + 124, 54, WHITE, o, "Bold", 0); c.restore()
TOMAS_CLI = ((5, 425, 560, 1.72), (6, 372, 640, 2.35), (4, 330, 640, 2.05), (5, 440, 540, 1.72), (6, 390, 640, 2.05)); DC = 1.2
def g_clientes(c, t, i):
    """Un cliente cada 1.2 s, siempre en la pantalla del dispensador; la cámara barre de una bomba a otra."""
    n = min(4, int(t / DC)); u = t - n * DC
    def plano_(n, u): k, cx, cy, z = TOMAS_CLI[n]; z *= (1 + .05 * u) * golpe(u, .04); estacion(c, k, cx, cy, z, lambda c: cliente(c, n, u)); neon(c, quad_foto(k, cx, cy, z), u, .12, .45)
    e = expo(min(1, u / .26)) if n else 1; s = 1 if n % 2 else -1
    if e < 1: c.save(); c.translate(-W * e * s, 0); plano_(n - 1, u + DC); c.restore()
    c.save(); c.translate(W * (1 - e) * s, 0); plano_(n, u); c.restore()
    sombra(c, 300, 620, 245, True); sombra(c, 1340, 1620, 245); titulo(c, "NUESTROS", 318, 84, t, .05, WHITE, face="ExtraBold", paso=.02); titulo(c, "CLIENTES", 436, 118, t, .2, CEL, face="ExtraBold", paso=.02)
    q = settle(u, .08, .5); o = phase(u, .08, .18); nom = CLIENTES[n][1]; c.save(); c.translate(540, 1640 + 60 * (1 - q)); text(c, nom, 0, 0, min(108, 108 * 900 / ink(nom, 108, "ExtraBold").path.computeTightBounds().width()), WHITE, o, "ExtraBold"); text(c, "en las pantallas de la estación", 0, 66, 40, CEL, o, "SemiBold"); c.restore()
    for k in range(5): x = 140 + 164 * k; c.drawRRect(rr(x, 1772, 144, 9, 4.5), paint(WHITE, .25)); v = phase(t, k * DC, (k + 1) * DC); v and c.drawRRect(rr(x, 1772, max(9, 144 * v), 9, 4.5), paint(AZ))
def g_marca(c, t, i):
    z = golpe(t, .022); toma3(c, "fila", i, z)
    if i >= 9: en_quad(c, quad3("fila", i, 0, z), lambda c: ruleta(c, t - .3, CLIS), phase(t, .3, .4)); neon(c, quad3("fila", i, 0, z), t, .4, w=5)
    if i >= 15: en_quad(c, quad3("fila", i, 1, z), lambda c: ruleta(c, t - .3, CLIS[2:] + CLIS[:2]), phase(t, .5, .6))
    sombra(c, 330, 720, 238, True); doble(c, "EN LAS ESTACIONES", "UNITED PETROLEUM", 330, 92, t, .1, s2=94); sombra(c, 1420, 1760, 230)
    pastilla(c, "Punta Cana", 306, 1690, t, .9, 48, True, "lugar"); pastilla(c, "El Higüero", 774, 1690, t, 1.1, 48, True, "lugar")
def g_fin(c, t, i):
    d = sk.Paint(); d.setImageFilter(sk.ImageFilters.Blur(11, 11, sk.TileMode.kClamp)); c.saveLayer(sk.Rect.MakeWH(W, HH), d); estacion(c, 6, 480 + 10 * t, 640, 1.58 + .02 * t, lambda c: creativa(c, 0, t)); c.restore(); c.drawRect(sk.Rect.MakeWH(W, HH), paint((3, 9, 24), .66)); p = sk.Paint(); p.setShader(sk.GradientShader.MakeRadial((540, 1900), 1100, [sk.Color(0, 100, 230, 120), sk.Color(0, 100, 230, 0)])); c.drawRect(sk.Rect.MakeWH(W, HH), p); q = arrive(t, 0, .55); logo_gmp(c, 540, 470, 640 * mix(1.35, 1, q), WHITE, phase(t, 0, .2), 20 * (1 - q)); doble(c, "PUBLICIDAD QUE", "IMPULSA TU NEGOCIO", 830, 90, t, .5, s2=82)
    if t >= 1: s = mix(.8, 1, settle(t, 1, 1.45)) * (1 + .014 * np.sin(max(0, t - 1.5) * np.pi * 2)); o = phase(t, 1, 1.12); c.save(); c.translate(540, 1130); c.scale(s, s); c.drawRRect(rr(-400, -78, 800, 170, 85), paint((0, 110, 255), .45 * o, MaskFilter=sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, 34))); c.drawRRect(rr(-400, -85, 800, 170, 85), paint(AZ, o)); c.drawRRect(rr(-399, -84, 798, 168, 84), paint(WHITE, .5 * o, Style=sk.Paint.kStroke_Style, StrokeWidth=2)); br = phase(t, 1.9, 2.6) if t < 3 else phase(t, 3.6, 4.3)
    if t >= 1:
        if 0 < br < 1: c.save(); c.clipRRect(rr(-400, -85, 800, 170, 85), True); x = mix(-560, 560, br); p = sk.Paint(); p.setShader(grad([(255, 255, 255, 0), (255, 255, 255, 110), (255, 255, 255, 0)], (x - 90, -30), (x + 90, 30))); c.drawPaint(p); c.restore()
        text(c, "COTIZA TU ESPACIO", 0, 23, 64, WHITE, o, "ExtraBold"); c.restore()
    o = phase(t, 1.3, 1.45); y = 30 * (1 - arrive(t, 1.3, 1.7)); w = ink("@globalmedia.rd", 64, "Bold").path.computeTightBounds().width(); icono(c, "insta", 540 - w / 2 - 14, 1356 + y, 70, CEL, o, 1.9); text(c, "@globalmedia.rd", 580, 1378 + y, 64, CEL, o, "Bold")
    sube(c, "Estaciones United Petroleum", 1530, 50, t, 1.55, WHITE, "Bold"); sube(c, "Punta Cana  ·  El Higüero", 1600, 46, t, 1.65, WHITE, "SemiBold"); sube(c, "Ya confían en nosotros", 1716, 34, t, 1.85, CEL, "SemiBold"); sube(c, "Grupo Puntacana  ·  United Petroleum", 1766, 34, t, 1.92, WHITE, "SemiBold"); sube(c, "Wendy's  ·  Vista Cana  ·  United Mobile", 1812, 34, t, 1.98, WHITE, "SemiBold")

b.TOMAS = ((0, g_tanque, False, ""), (2.5, g_minutos, False, "cruza"), (5.5, g_aqui, False, "cruza"), (8, g_salta, False, "sube"), (11, g_horas, False, "izq"), (13.5, g_publico, False, "sube"), (16, g_clientes, False, "cruza"), (22, g_marca, False, "circulo"), (25, g_fin, False, "circulo"))
b.s_fin = g_fin
b.logo = lambda c, claro, y=112, w=236, a=1.0: logo_gmp(c, 540, 150, 230, WHITE, a)
scene = b.scene
def samples(t):
    """Más muestras donde algo se desliza (anuncios, tarjetas, clientes), para un barrido suave en vez de imágenes dobles."""
    for a, z, d in ((2.9, 5.5, .5), (5.5, 8, .5), (11, 16, .5), (22.3, 25, .5)):
        if a - .02 <= t <= z and ((t - a + .02) % d) < .27: return 14
    if 13.7 <= t <= 14.8 or 9.3 <= t <= 9.95 or 16 - .02 <= t < 22 and (t - 16 + .02) % DC < .32: return 14
    return b.samples(t)
if __name__ == "__main__":
    from PIL import Image
    ts = [float(x) for x in sys.argv[2:]]; n = min(7, len(ts)); sheet = Image.new("RGB", (n * 360, -(-len(ts) // n) * 640))
    for j, t in enumerate(ts): sheet.paste(Image.fromarray(scene(t, round(t * 30))).resize((360, 640), 1), (j % n * 360, j // n * 640))
    sheet.save(sys.argv[1])
