"""Anuncio de GMP: el montaje de 24 s que gustó, con escenas hechas con IA, 24 horas, clientes, 5 pantallas y música tecno rock.  32 s a 128 bpm, 1080x1920, 30 fps.  Prueba: anuncio_estilo.py hoja.png t1 t2 ..."""
from anuncio_gmp import *
import anuncio_gmp as ag
NG = 60 / 128; CP = 4 * NG                                                      # negra y compás
ag.FOTOS.update({"noche": ((221.5, 585.5), (412.5, 603.5), (412.5, 957.1), (221.1, 957.3)), "dia": ((255.5, 543.0), (510.5, 562.5), (509.6, 1023.4), (252.4, 1023.6))})
@lru_cache(3)
def foto(k): a = cv2.imread(str(G / f"assets/escenas/{k}.jpg")); return sk.Image.fromarray(np.ascontiguousarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGBA)), sk.kRGBA_8888_ColorType).withDefaultMipmaps()
ag.foto = foto
def tomaf(c, k, cx, cy, z, dib): z = max(z, W / 768); mx = 540 / z; estacion(c, k, min(768 - mx, max(mx, cx)), min(1640 - 960 / z, max(960 / z, cy)), z, dib)
def pulso(t, t0, f=.018): u = round((t + t0) * FPS) / FPS; return 1 + f * np.exp(-((u / NG + 1e-6) % 1) * 5)          # empuje de cámara en cada golpe de bombo
def arte(c, n):
    if n == "puntacana": c.drawRect(sk.Rect.MakeWH(W, HH), paint(WHITE)); return ag.logo_en(c, pieza("logo-puntacana.png"), 540, 930, 860)          # su logo sobre blanco
    p = G / f"assets/clientes/limpio-{n}.jpg"
    if p.exists(): c.drawImageRect(pieza(p.name), sk.Rect.MakeWH(W, HH), SO)
    else: arte_cliente(c, n)
@lru_cache(1)
def _facetas():
    """Fondo azul del diseño TU MARCA: degradado con triángulos, como la columna de la estación."""
    R = np.random.default_rng(7); L = []
    for j in range(9):
        for i in range(6):
            x, y = i * 216 - 108 * (j % 2), j * 240
            for tri in (((x, y), (x + 216, y), (x + 108, y + 240)), ((x + 216, y), (x + 324, y + 240), (x + 108, y + 240))): L.append((tri, float(R.uniform(-.13, .15))))
    return L
def creativa(c, k, t=1.0, pie=True):
    """TU MARCA AQUÍ: logo de GMP arriba y TU MARCA enorme sobre un bloque blanco."""
    p = sk.Paint(); p.setShader(grad([(0, 132, 255), (0, 62, 190), (2, 22, 84)], (200, 0), (880, HH))); c.drawRect(sk.Rect.MakeWH(W, HH), p)
    for tri, v in _facetas(): m = sk.Path(); m.moveTo(*tri[0]); m.lineTo(*tri[1]); m.lineTo(*tri[2]); m.close(); c.drawPath(m, paint(WHITE if v > 0 else (0, 10, 50), abs(v)))
    logo_gmp(c, 540, 300, 720, WHITE, 1); an = lambda q, s: ink(q, s, "ExtraBold").path.computeTightBounds().width(); s1 = 100 * 640 / an("TU", 100); s2 = 100 * 850 / an("MARCA", 100); s1 = min(s1, 330)
    c.drawRRect(rr(50, 540, 980, 730, 56), paint(WHITE)); text(c, "TU", 540, 540 + 90 + s1 * .70, s1, (0, 92, 224), 1, "ExtraBold"); text(c, "MARCA", 540, 1270 - 100, s2, (3, 22, 74), 1, "ExtraBold")
    text(c, "AQUÍ", 540, 1590, 250, WHITE, 1, "ExtraBold")
    if pie: c.drawRRect(rr(190, 1690, 700, 116, 58), paint((3, 22, 74))); text(c, "@globalmedia.rd", 540, 1768, 60, WHITE, 1, "Bold")
NEG = (("rest", "RESTAURANTE", ((255, 120, 40), (214, 34, 40), (84, 6, 26))), ("hotel", "HOTEL", ((30, 206, 190), (0, 122, 142), (2, 38, 62))), ("tienda", "TIENDA", ((190, 96, 255), (112, 40, 214), (34, 8, 84))))
def negocio(c, k):
    """TU RESTAURANTE / HOTEL / TIENDA: el mismo diseño de TU MARCA con el color y el icono de cada negocio."""
    if k > 2: return creativa(c, 0)
    ic, pal, g = NEG[k]; p = sk.Paint(); p.setShader(grad(list(g), (200, 0), (880, HH))); c.drawRect(sk.Rect.MakeWH(W, HH), p)
    for tri, v in _facetas(): m = sk.Path(); m.moveTo(*tri[0]); m.lineTo(*tri[1]); m.lineTo(*tri[2]); m.close(); c.drawPath(m, paint(WHITE if v > 0 else g[2], abs(v)))
    logo_gmp(c, 540, 250, 560, WHITE, 1); c.drawCircle(540, 610, 190, paint(WHITE)); icono(c, ic, 540, 610, 220, g[1], 1, 1.8); an = ink(pal, 100, "ExtraBold").path.computeTightBounds().width(); s2 = min(250, 100 * 880 / an)
    c.drawRRect(rr(50, 880, 980, 620, 56), paint(WHITE)); text(c, "TU", 540, 1160, 280, g[1], 1, "ExtraBold"); text(c, pal, 540, 1330 + s2 * .35, s2, g[2], 1, "ExtraBold"); text(c, "AQUÍ", 540, 1750, 220, WHITE, 1, "ExtraBold")
neg = lambda k: (lambda c: negocio(c, k))
marca = lambda t: (lambda c: creativa(c, 0, t)); rota = lambda t, L, d: (lambda c: arte(c, L[int((round(t * FPS) / FPS + 1e-6) / d) % len(L)]))
def e_tanque(c, t, i):
    p = suave(phase(t, 0, 3)); tomaf(c, "noche", mix(400, 345, p), mix(940, 850, p), mix(1.42, 1.95, p) * pulso(t, 0), marca(t)); sombra(c, 1080, 1500); sombra(c, 0, 330, 170, True); doble(c, "TU CLIENTE LLENA", "EL TANQUE…", 1490, 98, t, .1, s2=132)
def e_mira(c, t, i):
    p = suave(phase(t, 0, 3)); tomaf(c, "dia", mix(420, 384, p), mix(720, 745, p), mix(1.42, 1.62, p) * pulso(t, 1.5 * CP), neg(min(3, int((round(t * FPS) / FPS + 1e-6) / (1.5 * NG))))); sombra(c, 0, 640, 235, True); sombra(c, 1350, 1760, 225); doble(c, "Y MIRA", "TU ANUNCIO.", 330, 120, t, .25, s2=134)
    if t > .8: q = settle(t, .8, 1.2); o = phase(t, .8, .9); text(c, "De 2 a 4 minutos frente a la pantalla", 540, 1700 + 30 * (1 - q), 47, WHITE, o, "SemiBold"); w = 760; c.drawRRect(rr(160, 1744, w, 10, 5), paint(WHITE, .22 * o)); c.drawRRect(rr(160, 1744, max(10, w * arrive(t, .9, 2.6)), 10, 5), paint(AZ, o))
def e_salta(c, t, i):
    """Alguien intenta saltar el anuncio: el botón se rompe y el anuncio sigue."""
    v = phase(t, 1.35, 1.95) ** 1.8; e = suave(phase(t, 0, 3))
    def pant(c):
        creativa(c, 0, t, False); o = phase(t, .15, .27); u = 1 - .10 * np.sin(np.pi * phase(t, .98, 1.16)); g = 9 * np.sin(phase(t, 1.12, 1.45) * 28) * (1 - phase(t, 1.12, 1.45)); c.save(); c.translate(720 + 120 * v, 1745 + 700 * v + g); c.rotate(38 * v); c.scale(u, u); a = o * (1 - phase(v, .7, 1))
        c.drawRRect(rr(-300, -90, 600, 180, 26), paint((10, 12, 18), .92 * a)); c.drawRRect(rr(-298, -88, 596, 176, 24), paint(WHITE, .6 * a, Style=sk.Paint.kStroke_Style, StrokeWidth=4)); text(c, "Saltar anuncio", 0, 24, 70, WHITE, a, "SemiBold"); k = arrive(t, 1.16, 1.32)
        if k > 0: c.drawLine(-330, 80, -330 + 660 * k, 80 - 160 * k, paint((255, 64, 70), a, StrokeWidth=22, StrokeCap=sk.Paint.kRound_Cap))
        c.restore()
    z, cx, cy = 2.12 + .10 * e, 330, 782; tomaf(c, "noche", cx, cy, z, pant); px, py = proyecta("noche", 720, 1745); bx, by = 540 + (px - cx) * z, 960 + (py - cy) * z
    if .6 < t < 1.7: q = arrive(t, .6, .98); f = 1 - phase(t, 1.4, 1.65); m = phase(t, 1.0, 1.3); c.drawCircle(bx, by, 40 + 90 * m, paint(WHITE, .6 * (1 - m) * (m > 0), Style=sk.Paint.kStroke_Style, StrokeWidth=5)); c.drawCircle(mix(1000, bx, q), mix(1800, by, q), 36, paint(WHITE, .85 * f))
    sombra(c, 0, 620, 245, True); sombra(c, 1500, 1800, 235); doble(c, "NADIE SE SALTA", "TU ANUNCIO.", 320, 106, t, .05, s2=122); pastilla(c, "Sin scroll", 262, 1770, t, 1.45, 42); pastilla(c, "Sin botón de saltar", 698, 1770, t, 1.62, 42, False)
def e_horas(c, t, i):
    """El mismo tótem de día y de noche: una línea de luz cambia la estación."""
    p = suave(phase(t, 0, 2.8)); g = pulso(t, 4.5 * CP); z = (1.55 + .06 * p) * g; cx, cy = 380, 865; tomaf(c, "dia", cx, cy, z, marca(t)); q = expo(phase(t, .94, 1.75)); xl = mix(1180, -120, q)
    if q > 0:
        r = 255 / 191; c.save(); m = sk.Path(); m.moveTo(xl + 70, 0); m.lineTo(1300, 0); m.lineTo(1300, HH); m.lineTo(xl - 70, HH); m.close(); c.clipPath(m, True); tomaf(c, "noche", 317 + (cx - 383) / r, 771 + (cy - 783) / r, z * r, marca(t)); c.restore()
        for w, a in ((46, .28), (18, .6), (5, 1)): c.drawLine(xl + 70, -10, xl - 70, HH + 10, paint(CEL if w > 5 else WHITE, a, StrokeWidth=w, MaskFilter=sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, w / 3)))
    sombra(c, 0, 520, 230, True); sombra(c, 1180, 1500, 250); titulo(c, "ENCENDIDAS", 330, 118, t, .08, WHITE, face="ExtraBold", paso=.022); n = int(round(24 * arrive(t, .2, 1.2))); o = phase(t, .2, .35); text(c, f"{n}", 330, 1600, 270, CEL, o, "ExtraBold"); text(c, "horas", 540, 1510, 100, WHITE, o, "ExtraBold", 0); text(c, "al día", 540, 1610, 100, WHITE, o, "ExtraBold", 0)
    pastilla(c, "De día", 350, 1752, t, .5, 42, q < .5, "sol"); pastilla(c, "y de noche", 716, 1752, t, .62, 42, q >= .5, "luna")
def e_publico(c, t, i):
    tomaf(c, "dia", 400 + 20 * t, 800, 1.50 * pulso(t, 6 * CP, .012), marca(t)); c.drawRect(sk.Rect.MakeWH(W, HH), paint((3, 8, 20), .42)); sombra(c, 0, 620, 215, True); sombra(c, 900, 1900, 215); doble(c, "LLEGAS AL PÚBLICO", "QUE BUSCAS.", 380, 94, t, .05, s2=124)
    for k, (ic, s) in enumerate(GENTE):
        a = .25 + NG / 2 * k; q = settle(t, a, a + .45); o = phase(t, a, a + .1); y = 660 + 250 * k
        if o <= 0: continue
        c.save(); c.translate((1 - q) * (700 if k % 2 else -700), 0); tarjeta(c, 80, y, 920, 212, o, 34); c.drawCircle(206, y + 106, 68, paint(AZ, o)); icono(c, ic, 206, y + 106, 82, WHITE, o, 1.7); text(c, s, 318, y + 124, 54, WHITE, o, "Bold", 0); c.restore()
CLI = (("WENDY'S", "wendys"), ("GRUPO PUNTACANA", "puntacana"), ("VISTACANA", "vistacana"), ("UNITED PETROLEUM", "united-petroleum"), ("UNITED MOBILE", "um-credito"), ("IMAGINE", "imagine"), ("CARGEX", "cargex"), ("SUNRISE VILLAGE", "sunrise"), ("METALES LENDIAN", "lendian"), ("GOR GOLF CART RIDE", "gor"), ("JJMS MULTISERVICE", "jjms"))
DCL = 1.5 * NG; NCL = len(CLI) + 1                                              # cada cliente sale una sola vez; el último turno es para TU MARCA
def e_clientes(c, t, i):
    """Cada cliente una vez, con su diseño quieto y sin efectos: seis de día y cinco de noche; al final, ¿Y TU MARCA?"""
    t = round(t * FPS) / FPS + 1e-6; n = min(NCL - 1, int(t / DCL)); u = t - n * DCL; fin = n == NCL - 1; nom, d = ("¿Y TU MARCA?", None) if fin else CLI[n]; dibuja = (lambda c: creativa(c, 0)) if fin else (lambda c: arte(c, d)); p = t / (NCL * DCL); g = pulso(t, 7.5 * CP, .014)
    if n < 6: tomaf(c, "dia", 383, 768 - 8 * p, (1.80 + .10 * p) * g, dibuja)
    else: tomaf(c, "noche", 330, 764 - 8 * p, (2.32 + .14 * p) * g, dibuja)
    sombra(c, 0, 600, 240, True); sombra(c, 1430, 1800, 235); text(c, "AQUÍ CABE LA TUYA" if fin else "NUESTROS CLIENTES", 540, 300, 58, WHITE, 1, "ExtraBold"); m = ink(nom, 100, "ExtraBold").path.computeTightBounds().width(); s = min(108, 100 * 930 / m); text(c, nom, 540, 300 + s * 1.12, s, CEL, 1, "ExtraBold"); w = 912 / NCL
    for k in range(NCL): x = 84 + w * k; c.drawRRect(rr(x + 4, 1800, w - 8, 10, 5), paint(WHITE, .25)); v = min(1, max(0, t / DCL - k)); v > .1 and c.drawRRect(rr(x + 4, 1800, (w - 8) * v, 10, 5), paint(AZ))
def e_marca(c, t, i):
    """Dos estaciones a la vez: día y noche."""
    p = suave(phase(t, 0, 2.8)); g = pulso(t, 12 * CP, .012); m = sk.Path(); m.moveTo(600, 0); m.lineTo(1300, 0); m.lineTo(1300, HH); m.lineTo(480, HH); m.close()
    cy = 797; c.save(); c.translate(-265, 0); z = (1.50 + .05 * p) * g; estacion(c, "dia", 383, cy, z, neg(1)); c.restore(); c.save(); c.clipPath(m, True); c.translate(265, 0); r = 255 / 191; estacion(c, "noche", 317, 771 + (cy - 783) / r, z * r, neg(2)); c.restore()
    for w, a in ((30, .25), (10, .6), (4, 1)): c.drawLine(600, 0, 480, HH, paint(CEL if w > 4 else WHITE, a, StrokeWidth=w, MaskFilter=sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, w / 3)))
    sombra(c, 0, 640, 248, True); sombra(c, 1380, 1700, 240); doble(c, "5 PANTALLAS EN", "UNITED PETROLEUM", 330, 104, t, .1, s2=94); pastilla(c, "4 en Punta Cana", 540, 1610, t, .5, 50, True, "lugar"); pastilla(c, "1 en El Higüero, Santo Domingo", 540, 1744, t, .7, 42, False, "lugar")
PASOS = ("Mandas tu arte", "Lo montamos en pantalla", "Sales en las 5 pantallas")
def e_pasos(c, t, i):
    """Así de fácil: la pantalla pasa de vacía a montada y encendida, un paso por golpe."""
    p = suave(phase(t, 0, 2.8)); g = pulso(t, 13.25 * CP, .012); a = [NG * (1 + k) for k in range(3)]; q = expo(phase(t, a[1], a[2]))
    def pant(c):
        c.drawRect(sk.Rect.MakeWH(W, HH), paint((9, 18, 40))); o = phase(t, a[0], a[0] + .15); d = sk.Paint(); d.setAntiAlias(True); d.setStyle(sk.Paint.kStroke_Style); d.setStrokeWidth(10); d.setColor(sk.Color(*CEL[:3], 255)); d.setPathEffect(sk.DashPathEffect.Make([46, 30], -t * 90)); c.drawRRect(rr(90, 90, 900, 1740, 60), d); text(c, "TU ARTE", 540, 1010, 170, WHITE, 1 - phase(t, a[0], a[0] + .12), "ExtraBold")
        if o > 0:                                                                 # el arte llega pequeño al centro y luego llena la pantalla
            k = mix(.56, 1, q); y = 1500 * (1 - arrive(t, a[0], a[0] + .4)); c.save(); c.translate(540, 960 + y); c.scale(k, k); c.translate(-540, -960); q < 1 and c.clipRRect(rr(0, 0, W, HH, 70 * (1 - q) + .01), True); creativa(c, 0, t); c.restore()
        f = phase(t, a[2], a[2] + .06) * (1 - phase(t, a[2] + .06, a[2] + .4)); f > 0 and c.drawRect(sk.Rect.MakeWH(W, HH), paint(WHITE, .55 * f))
    z = (1.58 + .05 * p) * g; tomaf(c, "dia", 383, 783 + 50 / z, z, pant); sombra(c, 0, 600, 240, True); sombra(c, 1130, 1420, 246); doble(c, "ASÍ DE FÁCIL", "EN 3 PASOS", 330, 112, t, .02, s2=112)
    for k, s in enumerate(PASOS):
        u = settle(t, a[k], a[k] + .4); o = phase(t, a[k], a[k] + .1); y = 1370 + 148 * k
        if o <= 0: continue
        c.save(); c.translate((1 - u) * (700 if k % 2 else -700), 0); tarjeta(c, 80, y, 920, 130, o, 34); c.drawCircle(160, y + 65, 44, paint(AZ, o)); text(c, str(k + 1), 160, y + 84, 54, WHITE, o, "ExtraBold"); text(c, s, 240, y + 83, 50, WHITE, o, "Bold", 0); c.restore()
def e_fin(c, t, i):
    d = sk.Paint(); d.setImageFilter(sk.ImageFilters.Blur(11, 11)); c.saveLayer(sk.Rect.MakeWH(W, HH), d); tomaf(c, "noche", 400 + 8 * t, 850, 1.60 + .02 * t, marca(t)); c.restore(); c.drawRect(sk.Rect.MakeWH(W, HH), paint((3, 9, 24), .66)); p = sk.Paint(); p.setShader(sk.GradientShader.MakeRadial((540, 1900), 1100, [sk.Color(0, 100, 230, 120), sk.Color(0, 100, 230, 0)])); c.drawRect(sk.Rect.MakeWH(W, HH), p); q = arrive(t, 0, .55); logo_gmp(c, 540, 470, 640 * mix(1.35, 1, q), WHITE, phase(t, 0, .2), 20 * (1 - q)); doble(c, "PUBLICIDAD QUE", "IMPULSA TU NEGOCIO", 830, 90, t, .5, s2=82)
    if t >= 1:
        s = mix(.8, 1, settle(t, 1, 1.45)) * (1 + .014 * np.sin(max(0, t - 1.5) * np.pi * 2 / (2 * NG))); o = phase(t, 1, 1.12); c.save(); c.translate(540, 1110); c.scale(s, s); c.drawRRect(rr(-400, -78, 800, 170, 85), paint((0, 110, 255), .45 * o, MaskFilter=sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, 34))); c.drawRRect(rr(-400, -85, 800, 170, 85), paint(AZ, o)); c.drawRRect(rr(-399, -84, 798, 168, 84), paint(WHITE, .5 * o, Style=sk.Paint.kStroke_Style, StrokeWidth=2)); br = phase(t, 1.9, 2.6) if t < 3 else phase(t, 3.6, 4.3)
        if 0 < br < 1: c.save(); c.clipRRect(rr(-400, -85, 800, 170, 85), True); x = mix(-560, 560, br); p = sk.Paint(); p.setShader(grad([(255, 255, 255, 0), (255, 255, 255, 110), (255, 255, 255, 0)], (x - 90, -30), (x + 90, 30))); c.drawPaint(p); c.restore()
        text(c, "COTIZA TU ESPACIO", 0, 23, 64, WHITE, o, "ExtraBold"); c.restore()
    o = phase(t, 1.3, 1.45); y = 30 * (1 - arrive(t, 1.3, 1.7)); w = ink("@globalmedia.rd", 64, "Bold").path.computeTightBounds().width(); icono(c, "insta", 540 - w / 2 - 14, 1318 + y, 70, CEL, o, 1.9); text(c, "@globalmedia.rd", 580, 1340 + y, 64, CEL, o, "Bold")
    sube(c, "5 pantallas · 24 horas al día", 1480, 50, t, 1.55, WHITE, "Bold"); sube(c, "Estaciones United Petroleum", 1550, 44, t, 1.65, WHITE, "SemiBold"); sube(c, "Punta Cana  ·  El Higüero, Santo Domingo", 1614, 40, t, 1.75, WHITE, "Medium")
b.TOMAS = ((0, e_tanque, False, ""), (1.5 * CP, e_mira, False, "cruza"), (3 * CP, e_salta, False, "sube"), (4.5 * CP, e_horas, False, "izq"), (6 * CP, e_publico, False, "sube"), (7.5 * CP, e_clientes, False, "izq"), (12 * CP, e_marca, False, "cruza"), (13.25 * CP, e_pasos, False, "sube"), (14.75 * CP, e_fin, False, "circulo"))
b.s_fin = e_fin; b.logo = lambda *a, **k: None; _dib = b.dibuja
def con_logo(c, t, i): _dib(c, t, i); a = phase(t, 2.1, 2.4) * (1 - phase(t, 14.75 * CP - .25, 14.75 * CP - .05)); a > 0 and logo_gmp(c, 540, 150, 230, WHITE, a)          # logo fijo arriba durante todo el recorrido
b.dibuja = con_logo; scene, samples = b.scene, b.samples
if __name__ == "__main__":
    from PIL import Image
    ts = [float(x) for x in sys.argv[2:]]; n = min(8, len(ts)); sheet = Image.new("RGB", (n * 360, -(-len(ts) // n) * 640))
    for j, t in enumerate(ts): sheet.paste(Image.fromarray(scene(t, round(t * 30))).resize((360, 640), 1), (j % n * 360, j // n * 640))
    sheet.save(sys.argv[1])
