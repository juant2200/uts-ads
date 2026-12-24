"""Anuncio de Global Media Partners, 1080x1920, 24 s, 30 fps.  KEYS = cuadros de totem3d.py, GTX = texturas de base.py.  Prueba: anuncio_gmp.py hoja.png t1 t2 ..."""
from base import *
GK = Path(os.environ.get("KEYS", G / "cuadros")); DUR = 24
FOTOS = {4: ((112, 485), (258, 513), (253, 787), (102, 803)), 5: ((291, 291), (552, 331), (549, 818), (287, 831)), 6: ((278, 537), (403, 546), (399, 750), (273, 752))}
@lru_cache(3)
def foto(k):
    """Foto de la estación ampliada y con los bordes afinados."""
    a = cv2.imread(str(G / f"assets/estacion-{k}.webp")); a = cv2.resize(a, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4); a = cv2.addWeighted(a, 1.45, cv2.GaussianBlur(a, (0, 0), 2.2), -.45, 0)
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
    p = suave(phase(t, 0, 3.2)); z = zoom(1.52, 2.35, p); estacion(c, 6, mix(470, 372, p), mix(645, 690, p), z, lambda c: creativa(c, 0, t), otra=((55, 628), (103, 629), (101, 700), (53, 700))); sombra(c, 1050, 1500); sombra(c, 420, 0, 0); p = sk.Paint(); sombra(c, 0, 330, 200, True)
    doble(c, "TU CLIENTE LLENA", "EL TANQUE…", 1490, 98, t, .1, s2=132)
def g_minutos(c, t, i):
    toma3(c, "heroe", i, 1.0); sombra(c, 0, 560, 215, True); doble(c, "Y MIRA", "TU ANUNCIO.", 330, 120, t, .35, s2=134)
    if t > 1.0: q = settle(t, 1.0, 1.4); o = phase(t, 1, 1.1); sombra(c, 1450, 1800, int(200 * o)); text(c, "De 2 a 4 minutos frente a la pantalla", 540, 1700 + 30 * (1 - q), 47, WHITE, o, "SemiBold"); w = 760; c.drawRRect(rr(160, 1744, w, 10, 5), paint(WHITE, .22 * o)); c.drawRRect(rr(160, 1744, max(10, w * arrive(t, 1.1, 2.8)), 10, 5), paint(AZ, o))
def g_salta(c, t, i):
    """El botón de «saltar» no funciona: se rompe y el anuncio sigue."""
    fondo_gmp(c, t); doble(c, "NADIE SE SALTA", "TU ANUNCIO.", 360, 108, t, .05, s2=124); e = settle(t, .15, .65); x, y, w, h = 230, 590, 620, 1000; c.save(); c.translate(540, 1090); s = mix(.7, 1, e) * (1 + .02 * phase(t, .6, 3)); g = 9 * np.sin(phase(t, 1.12, 1.45) * 28) * (1 - phase(t, 1.12, 1.45)); c.rotate(g * .22); c.scale(s, s); c.translate(-540, -1090); o = phase(t, .15, .27)
    if o > 0:
        c.drawRRect(rr(x - 14, y - 14, w + 28, h + 28, 62), paint((0, 120, 255), .35 * o, MaskFilter=sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, 44))); c.drawRRect(rr(x - 14, y - 14, w + 28, h + 28, 62), paint((8, 9, 12), o)); c.save(); c.clipRRect(rr(x, y, w, h, 50), True); c.translate(x, y); c.scale(w / W, w / W); c.translate(0, -70); creativa(c, 0, t); c.restore(); c.drawRRect(rr(x - 13, y - 13, w + 26, h + 26, 61), paint(WHITE, .28 * o, Style=sk.Paint.kStroke_Style, StrokeWidth=2))
        v = phase(t, 1.35, 1.95) ** 1.8; u = 1 - .10 * np.sin(np.pi * phase(t, .98, 1.16)); bx, by = 690, 1480
        c.save(); c.translate(bx + 120 * v, by + 900 * v); c.rotate(38 * v); c.scale(u, u); a = o * (1 - phase(v, .7, 1)); c.drawRRect(rr(-146, -44, 292, 88, 14), paint((10, 12, 18), .90 * a)); c.drawRRect(rr(-145, -43, 290, 86, 13), paint(WHITE, .5 * a, Style=sk.Paint.kStroke_Style, StrokeWidth=2)); text(c, "Saltar anuncio", 0, 12, 34, WHITE, a, "SemiBold"); k = arrive(t, 1.16, 1.32)
        if k > 0: c.drawLine(-160, 40, -160 + 320 * k, 40 - 80 * k, paint((255, 64, 70), a, StrokeWidth=11, StrokeCap=sk.Paint.kRound_Cap))
        c.restore()
        if .6 < t < 1.7: q = arrive(t, .6, .98); f = 1 - phase(t, 1.4, 1.65); m = phase(t, 1.0, 1.3); c.drawCircle(bx, by, 40 + 90 * m, paint(WHITE, .5 * (1 - m) * (m > 0), Style=sk.Paint.kStroke_Style, StrokeWidth=5)); c.drawCircle(mix(1000, bx, q), mix(1800, by, q), 36, paint(WHITE, .80 * f))
    c.restore(); pastilla(c, "Sin scroll", 262, 1716, t, 1.55, 42); pastilla(c, "Sin botón de saltar", 698, 1716, t, 1.72, 42, False)
def g_horas(c, t, i):
    """Día y noche: una línea de luz cambia la estación."""
    p = suave(phase(t, 0, 3)); um = lambda c: creativa(c, 0, t); estacion(c, 5, 440, 600 + 30 * p, 1.62 + .10 * p, um); q = expo(phase(t, .95, 1.95)); xl = mix(1180, -120, q)
    if q > 0:
        c.save(); m = sk.Path(); m.moveTo(xl + 70, 0); m.lineTo(1300, 0); m.lineTo(1300, HH); m.lineTo(xl - 70, HH); m.close(); c.clipPath(m, True); estacion(c, 6, 372 + 20 * p, 660, 1.75 + .12 * p, um); c.restore()
        for w, a in ((46, .28), (18, .6), (5, 1)): c.drawLine(xl + 70, -10, xl - 70, HH + 10, paint(CEL if w > 5 else WHITE, a, StrokeWidth=w, MaskFilter=sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, w / 3)))
    sombra(c, 0, 520, 220, True); sombra(c, 1200, 1700); titulo(c, "ENCENDIDAS", 330, 118, t, .08, WHITE, face="ExtraBold", paso=.022); n = int(round(18 * arrive(t, .2, 1.3))); o = phase(t, .2, .35); text(c, f"{n}", 330, 1560, 300, CEL, o, "ExtraBold"); text(c, "horas", 520, 1470, 104, WHITE, o, "ExtraBold", 0); text(c, "al día", 520, 1574, 104, WHITE, o, "ExtraBold", 0)
    pastilla(c, "De día", 350, 1712, t, .5, 42, q < .5, "sol"); pastilla(c, "y de noche", 716, 1712, t, .62, 42, q >= .5, "luna")
GENTE = (("turista", "Turistas"), ("bus", "Transporte turístico"), ("taxi", "Taxis"), ("gente", "Gente de la zona"))
def g_publico(c, t, i):
    estacion(c, 4, 500 + 18 * t, 600, 1.72, None); c.drawRect(sk.Rect.MakeWH(W, HH), paint((3, 8, 20), .72)); p = sk.Paint(); sombra(c, 900, 1900, 230); doble(c, "LLEGAS AL PÚBLICO", "QUE BUSCAS.", 380, 94, t, .05, s2=124)
    for k, (ic, s) in enumerate(GENTE):
        a = .3 + .25 * k; q = settle(t, a, a + .45); o = phase(t, a, a + .1); y = 660 + 250 * k
        if o <= 0: continue
        c.save(); c.translate((1 - q) * (700 if k % 2 else -700), 0); tarjeta(c, 80, y, 920, 212, o, 34); c.drawCircle(206, y + 106, 68, paint(AZ, o)); icono(c, ic, 206, y + 106, 82, WHITE, o, 1.7); text(c, s, 318, y + 124, 54, WHITE, o, "Bold", 0); c.restore()
def g_marca(c, t, i):
    toma3(c, "fila", i, 1.0); sombra(c, 0, 600, 215, True); doble(c, "TU MARCA EN LOS", "MEJORES LUGARES.", 330, 98, t, .1, s2=94); sombra(c, 1420, 1800, 215); pastilla(c, "Más visibilidad", 296, 1690, t, 1.0, 44); pastilla(c, "Más clientes", 780, 1690, t, 1.18, 44, False)
def g_fin(c, t, i):
    fondo_gmp(c, t, 1.5); q = arrive(t, 0, .55); logo_gmp(c, 540, 470, 640 * mix(1.35, 1, q), WHITE, phase(t, 0, .2), 20 * (1 - q)); doble(c, "PUBLICIDAD QUE", "IMPULSA TU NEGOCIO", 830, 90, t, .5, s2=82)
    if t >= 1: s = mix(.8, 1, settle(t, 1, 1.45)) * (1 + .014 * np.sin(max(0, t - 1.5) * np.pi * 2)); o = phase(t, 1, 1.12); c.save(); c.translate(540, 1130); c.scale(s, s); c.drawRRect(rr(-400, -78, 800, 170, 85), paint((0, 110, 255), .45 * o, MaskFilter=sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, 34))); c.drawRRect(rr(-400, -85, 800, 170, 85), paint(AZ, o)); c.drawRRect(rr(-399, -84, 798, 168, 84), paint(WHITE, .5 * o, Style=sk.Paint.kStroke_Style, StrokeWidth=2)); br = phase(t, 1.9, 2.6) if t < 3 else phase(t, 3.6, 4.3)
    if t >= 1:
        if 0 < br < 1: c.save(); c.clipRRect(rr(-400, -85, 800, 170, 85), True); x = mix(-560, 560, br); p = sk.Paint(); p.setShader(grad([(255, 255, 255, 0), (255, 255, 255, 110), (255, 255, 255, 0)], (x - 90, -30), (x + 90, 30))); c.drawPaint(p); c.restore()
        text(c, "COTIZA TU ESPACIO", 0, 23, 64, WHITE, o, "ExtraBold"); c.restore()
    o = phase(t, 1.3, 1.45); y = 30 * (1 - arrive(t, 1.3, 1.7)); w = ink("@globalmedia.rd", 64, "Bold").path.computeTightBounds().width(); icono(c, "insta", 540 - w / 2 - 14, 1356 + y, 70, CEL, o, 1.9); text(c, "@globalmedia.rd", 580, 1378 + y, 64, CEL, o, "Bold")
    sube(c, "Pantallas digitales en las", 1520, 46, t, 1.55, WHITE, "SemiBold"); sube(c, "estaciones United Petroleum", 1584, 46, t, 1.65, WHITE, "SemiBold")

b.TOMAS = ((0, g_tanque, False, ""), (3, g_minutos, False, "cruza"), (6, g_salta, False, "sube"), (9, g_horas, False, "izq"), (12, g_publico, False, "sube"), (15, g_marca, False, "cruza"), (18, g_fin, False, "circulo"))
b.s_fin = g_fin
b.logo = lambda c, claro, y=112, w=236, a=1.0: logo_gmp(c, 540, 150, 230, WHITE, a)
scene, samples = b.scene, b.samples
if __name__ == "__main__":
    from PIL import Image
    ts = [float(x) for x in sys.argv[2:]]; n = min(7, len(ts)); sheet = Image.new("RGB", (n * 360, -(-len(ts) // n) * 640))
    for j, t in enumerate(ts): sheet.paste(Image.fromarray(scene(t, round(t * 30))).resize((360, 640), 1), (j % n * 360, j // n * 640))
    sheet.save(sys.argv[1])
