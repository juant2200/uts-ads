"""Anuncio vertical UTS: 12 piezas del celular = 12 quincenas.  Tiempos en segundos."""
import re, sys
from functools import lru_cache
from pathlib import Path
import numpy as np
import skia as sk
H = Path(__file__).parent
sys.path.insert(0, str(H / "vendor"))
import lettering as lt
from stage import phase, travel, arrive, settle, mix, zoom

# ---- Textos y datos editables ------------------------------------------------
PRECIO, N = 35000, 12                       # ejemplo ilustrativo: precio promedio
CUOTA = -(-PRECIO // N)                     # redondeada al peso; la última cuota ajusta la diferencia
def cuota(k): return CUOTA if k < N - 1 else PRECIO - CUOTA * (N - 1)
TELEFONO = "829-385-1245"
FECHAS = ["15 ENE", "30 ENE", "15 FEB", "28 FEB", "15 MAR", "30 MAR",
          "15 ABR", "30 ABR", "15 MAY", "30 MAY", "15 JUN", "30 JUN"]
MES = dict(ENE="enero", FEB="febrero", MAR="marzo", ABR="abril", MAY="mayo", JUN="junio")
# ------------------------------------------------------------------------------
W, HH, FPS, DUR = 1080, 1920, 30, 30
NAVY, ARC, SKY, PALE = (20, 41, 92), (50, 79, 127), (0, 139, 207), (173, 211, 238)
SKYARC, RED, BLUE = (52, 166, 223), (255, 42, 26), (29, 78, 216)
LIGHT, WHITE, SOFT, LINE = (240, 245, 251), (255, 255, 255), (84, 101, 130), (221, 229, 240)
GREEN, WA = (22, 163, 74), (37, 211, 102)
TICKS = [6.0, 6.5, 6.875, 7.25, 7.5, 7.75, 7.875, 8.0, 8.125, 8.25, 8.375, 8.5]
LOGO = sk.Image.open(str(H / "assets/logo.png"))
WAPATH = max(re.findall(r'<path d="(M20\.52[^"]+)"', (H.parent.parent / "index.html").read_text()), key=len)
WASVG = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24"><path fill="#14295C" d="{WAPATH}"/></svg>'
WAICON = sk.SVGDOM.MakeFromStream(sk.MemoryStream(WASVG.encode()))
WAICON.setContainerSize(sk.Size(24, 24))


def paint(c, a=1.0, **k):
    return sk.Paint(AntiAlias=True, Color=sk.Color(*[int(round(x)) for x in c], int(round(255 * max(0, min(1, a))))), **k)

def col(a, b, p): return tuple(mix(x, y, p) for x, y in zip(a, b))
def rd(n): return f"RD$ {n:,}"

@lru_cache(4096)
def ink(s, size, face="Bold", al=.5, tn=False):
    return lt.shape(str(H / f"assets/InterDisplay-{face}.otf"), s, tracking=-.018 if size > 50 else 0,
                    features={"tnum": True} if tn else None).place(size, 0, 0, align=al)

def text(c, s, x, y, size, color, a=1.0, face="Bold", al=.5, tn=False):
    if a <= 0: return
    c.save(); c.translate(x, y); c.drawPath(ink(s, size, face, al, tn).path, paint(color, a)); c.restore()

def line(c, s, y, size, color, t, a, b=99, x=540, face="Bold"):
    """Titular: entra en .22 s y sale en .16 s, casi sin moverse."""
    if a <= t < b + .16:
        p, q = arrive(t, a, a + .3), phase(t, b, b + .16)
        text(c, s, x, y + 26 * (1 - p) - 22 * q, size, color, min(phase(t, a, a + .14), 1 - q), face)

def rr(x, y, w, h, r): return sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x, y, w, h), r, r)

def shadow(c, x, y, w, h, r, a=.16, s=26, dy=18):
    c.drawRRect(rr(x, y + dy, w, h, r), paint(NAVY, a, MaskFilter=sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, s)))

def arcs(c, x, y, w, h, base, arc, k=1.0, push=0.0):
    """Las ondas del banner de United Mobile, desde la esquina inferior izquierda."""
    c.drawRect(sk.Rect.MakeXYWH(x, y, w, h), paint(base))
    u = k * max(w, h * .62)
    for r0, r1 in ((0, .16), (.36, .56), (.77, 1.0), (1.22, 1.46)):
        a, b = max(0, r0 + push * (r0 > 0)) * u, (r1 + push) * u
        c.drawCircle(x, y + h, (a + b) / 2, paint(arc, Style=sk.Paint.kStroke_Style, StrokeWidth=b - a))

def device(c, cx, cy, w, h, r, ui=1.0, base=0.0, kind=0, bez=15):
    x, y = cx - w / 2, cy - h / 2
    if base > 0:                             # base de laptop
        bw = w * mix(.9, 1.2, base)
        c.drawRRect(rr(cx - bw / 2, y + h - 8, bw, 40 * base + 4, 18), paint((176, 190, 212)))
        c.drawRRect(rr(cx - 80, y + h - 8, 160, 14 * base, 7), paint((138, 154, 182)))
    c.drawRRect(rr(x, y, w, h, r), paint((9, 18, 42)))
    c.save(); c.clipRRect(rr(x + bez, y + bez, w - 2 * bez, h - 2 * bez, max(4, r - bez)), True)
    arcs(c, x + bez, y + bez, w - 2 * bez, h - 2 * bez, SKY, SKYARC)
    if ui > 0:
        text(c, "15 de enero", cx, y + 128, 34, WHITE, ui, "Medium")
        text(c, "8:15", cx, y + 280, 178, WHITE, ui, "SemiBold", tn=True)
        c.drawRRect(rr(x + 48, y + 650, w - 96, 150, 34), paint(WHITE, .95 * ui))
        c.drawRRect(rr(x + 74, y + 680, 90, 90, 22), paint(NAVY, ui))
        text(c, "RD$", x + 119, y + 737, 32, WHITE, ui)
        text(c, "Nómina", x + 214, y + 719, 40, NAVY, ui, "Bold", 0)
        text(c, "Depósito", x + 214, y + 762, 34, SOFT, ui, "Medium", 0)
        c.drawRRect(rr(cx - 58, y + 40, 116, 32, 16), paint((9, 18, 42), ui))
        c.drawRRect(rr(cx - 90, y + h - 42, 180, 8, 4), paint(WHITE, ui))
    c.restore()

PX, PY, PW, PH = 540, 1160, 600, 1210        # celular de apertura

def slot(k, gap):
    """Rectángulo de la pieza k en el celular, separada por gap."""
    i, j = k % 3, k // 3
    w, h = PW / 3, PH / 4
    return PX - PW / 2 + i * w + (i - 1) * gap, PY - PH / 2 + j * h + (j - 1.5) * gap, w, h

def piece(c, k, box, r=0.0):
    sx, sy, w, h = slot(k, 0)
    X, Y, WW, HHH = box
    c.save(); c.clipRRect(rr(X, Y, WW, HHH, r), True)
    c.translate(X, Y); c.scale(WW / w, HHH / h); c.translate(-sx, -sy)
    device(c, PX, PY, PW, PH, 84); c.restore()

def lerp(a, b, p): return tuple(mix(x, y, p) for x, y in zip(a, b))
def card(k): return 85 + (k % 2) * 466, 590 + (k // 2) * 158, 444, 140
def mini(k): return 85 + (k % 6) * 154, 505 + (k // 6) * 112, 140, 98

def check(c, x, y, s, p, color=WHITE, w=10):
    if p <= 0: return
    q = sk.Path(); q.moveTo(x - s, y); q.lineTo(x - s * .25, y + s * .7); q.lineTo(x + s, y - s * .75)
    m = sk.PathMeasure(q, False); d = sk.Path(); m.getSegment(0, m.getLength() * min(1, p), d, True)
    c.drawPath(d, paint(color, Style=sk.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=sk.Paint.kRound_Cap, StrokeJoin=sk.Paint.kRound_Join))

def cards(c, t):
    for k in range(N):
        d = 1.95 + .042 * k
        p, q = travel(t, d, d + .62), travel(t, 4.85 + .012 * k, 5.35 + .012 * k)
        gap = 30 * settle(t, 1.0, 1.42)
        box = lerp(lerp(slot(k, gap), card(k), p), mini(k), q)
        box = (box[0], box[1] - 70 * np.sin(np.pi * p) * (1 - q), box[2], box[3])
        r = mix(mix(0, 14, phase(gap, 0, 30)), 26, p)
        paid = phase(t, TICKS[k], TICKS[k] + .16)
        x, y, w, h = box
        out = phase(t, 8.98, 9.2)
        if out >= 1: continue
        if p > .3: shadow(c, *box, r, .10 * p * (1 - out), 14, 8)
        if p < 1: piece(c, k, box, r)
        f = phase(p, .45, .95)
        if f <= 0: continue
        pop = 1 + .10 * np.sin(np.pi * phase(t, TICKS[k], TICKS[k] + .22))
        c.save(); c.translate(x + w / 2, y + h / 2); c.scale(pop, pop); c.translate(-x - w / 2, -y - h / 2)
        c.drawRRect(rr(x, y, w, h, r), paint(col(WHITE, SKY, paid), f * (1 - out)))
        a = phase(p, .8, 1)
        big, sm = a * (1 - phase(q, 0, .35)), phase(q, .65, 1) * (1 - paid)
        text(c, FECHAS[k], x + 30, y + h / 2 + 12, 34, SOFT, big, "SemiBold", 0)
        text(c, f"{CUOTA:,}", x + w - 28, y + h / 2 + 17, 52, NAVY, big, "Bold", 1, True)
        text(c, FECHAS[k], x + w / 2, y + h / 2 + 10, 28, NAVY, sm, "SemiBold")
        if out <= 0: check(c, x + w / 2, y + h / 2, 22, phase(t, TICKS[k] + .04, TICKS[k] + .2), WHITE, 9)
        c.restore()

def slip(c, k, dx=0, dy=0, rot=0, a=1.0, hot=0.0):
    x, y, w, h = 85, 780, 910, 430
    c.save(); c.translate(540 + dx, 995 + dy); c.rotate(rot); c.translate(-540, -995)
    if a < 1: c.saveLayerAlpha(None, int(255 * a))
    shadow(c, x, y, w, h, 34, .13); c.drawRRect(rr(x, y, w, h, 34), paint(WHITE))
    d, m = FECHAS[k].split()
    text(c, "Volante de pago", x + 44, y + 82, 46, NAVY, 1, "Bold", 0)
    text(c, f"{d} de {MES[m]}", x + w - 44, y + 80, 36, SOFT, 1, "Medium", 1)
    c.drawRect(sk.Rect.MakeXYWH(x + 44, y + 118, w - 88, 3), paint(LINE))
    text(c, "Salario", x + 44, y + 192, 40, SOFT, 1, "Medium", 0)
    c.drawRRect(rr(x + w - 284, y + 162, 240, 34, 17), paint(LINE))
    c.drawRRect(rr(x + 24, y + 244, w - 48, 144, 26), paint(col((226, 241, 251), SKY, hot)))
    text(c, f"Tu equipo · {k + 1} de {N}", x + 56, y + 331, 42, col(NAVY, WHITE, hot), 1, "SemiBold", 0)
    text(c, "− " + rd(CUOTA), x + w - 56, y + 335, 56, col(NAVY, WHITE, hot), 1, "Bold", 1, True)
    if a < 1: c.restore()
    c.restore()

def payroll(c, t):
    if not 4.9 <= t < 9.25: return
    n = sum(FR >= x - 1e-6 for x in TICKS)      # la cifra cambia en un cuadro exacto
    fall = travel(t, 8.95, 9.25)
    rise = 1300 * (1 - arrive(t, 4.95, 5.5)) + 1300 * fall
    cur = min(n, N - 1)
    if n < N and n + 1 < N or n < N:
        slip(c, cur, dy=rise)
    else:
        slip(c, N - 1, dy=rise, hot=1)
    for k in range(min(n, N - 1)):           # el volante ya pagado sale volando
        u = t - TICKS[k]
        if u < .34:
            p = phase(u, 0, .34) ** 1.6
            side = -1 if k % 2 else 1
            slip(c, k, side * 1080 * p, -90 * p, side * 13 * p, 1, 1)
    # saldo
    a = phase(t, 5.2, 5.4) * (1 - phase(t, 8.95, 9.05))
    text(c, "Te queda", 540, 1318, 44, SOFT, a, "Medium")
    v = PRECIO - CUOTA * n
    b = 1 + .05 * (1 - phase(t, TICKS[n - 1], TICKS[n - 1] + .18)) if n else 1
    if n < N:
        c.save(); c.translate(540, 1464); c.scale(b, b)
        text(c, rd(v), 0, 0, 142, NAVY, phase(t, 5.2, 5.4), tn=True); c.restore()
    elif t < 9:
        g, z = ink("RD$", 142), ink("0", 142)
        text(c, "RD$", 540 - 62, 1464, 142, NAVY, 1 - phase(t, 8.8, 8.98))
        text(c, "0", ZX, 1464, 142, NAVY)

ZX = 540 + 172                               # centro del 0 del saldo
Z = ink("0", 1000)
zb = Z.ink; ZC = ((zb[0] + zb[2]) / 2, (zb[1] + zb[3]) / 2)
def counter():
    """Contorno interior del 0, en coordenadas de 1000 px."""
    parts, cur = [], None
    for verb, pts in sk.Path(Z.path):
        if verb == sk.Path.kMove_Verb: cur = sk.Path(); parts.append(cur); cur.moveTo(pts[0])
        elif verb == sk.Path.kLine_Verb: cur.lineTo(pts[1])
        elif verb == sk.Path.kQuad_Verb: cur.quadTo(pts[1], pts[2])
        elif verb == sk.Path.kCubic_Verb: cur.cubicTo(pts[1], pts[2], pts[3])
        elif verb == sk.Path.kClose_Verb: cur.close()
    return min(parts, key=lambda p: p.computeTightBounds().width())
HOLE = counter()

def zero(c, t):
    if not 9 <= t < 11.85: return
    p, q = travel(t, 9.0, 9.5, 2.6), phase(t, 11.1, 11.8) ** 2.4
    s = zoom(.142, .62, p) * zoom(1, 26, q)
    cy0 = 1464 + ZC[1] * .142
    cx, cy = mix(mix(ZX, 296, p), 540, travel(t, 11.05, 11.6)), mix(mix(cy0, 900, p), 960, q)
    R = 2300 * travel(t, 9.0, 9.42)
    if t < 11.85: c.drawCircle(cx, cy, R, paint(BLUE))
    m = sk.Matrix(); m.setTranslate(-ZC[0], -ZC[1]); m.postScale(s, s); m.postTranslate(cx, cy)
    z, hole = sk.Path(Z.path), sk.Path(HOLE); z.transform(m); hole.transform(m)
    o = arrive(t, 10.95, 11.25)
    if o > 0:
        c.save(); c.clipPath(hole, True)
        w = sk.Path(); w.addCircle(cx, cy, hole.computeTightBounds().height() * .6 * o)
        c.clipPath(w, True); owned(c, t); c.restore()
    c.drawPath(z, paint(col(NAVY, WHITE, phase(t, 9.0, 9.15))))
    e = phase(t, 11.05, 11.2)
    pp = arrive(t, 9.38, 9.7)
    text(c, "%", 762 + 130 * (1 - pp), 1112, 560, PALE, phase(t, 9.38, 9.48) * (1 - e))
    line(c, "de interés*", 1310, 118, WHITE, t, 9.62, 11.0)
    line(c, f"Pagas {rd(PRECIO)}. Ni un peso más.", 1420, 50, PALE, t, 10.0, 11.0, face="Medium")

def owned(c, t):
    c.drawRect(sk.Rect.MakeWH(W, HH), paint(LIGHT))
    line(c, "Lo saldas", 330, 104, NAVY, t, 11.62, 14.62)
    line(c, "y es tuyo.", 445, 104, SKY, t, 12.1, 14.62)
    cy = 1000
    if t < 12.5:                             # las 12 piezas vuelven a ser un celular
        c.save(); c.translate(540, cy); c.scale(.76, .76); c.translate(-PX, -PY)
        g = 0
        for k in range(N):
            p = travel(t, 11.45 + .022 * ((k * 5) % 12), 11.98 + .022 * ((k * 5) % 12))
            a, b = slot(k, 0), slot(k, 90)
            piece(c, k, lerp(b, a, p), 26 * (1 - p)); g = max(g, 1 - p)
        if g <= 0: device(c, PX, PY, PW, PH, 84)
        c.restore()
    else:
        s = .76
        A, B, C = (PW * s, PH * s, 84 * s, 0), (720, 930, 46, 0), (860, 560, 30, 1)
        p, q = settle(t, 13.0, 13.4), settle(t, 13.75, 14.15)
        w, h, r, b = lerp(lerp(A, B, p), C, q)
        g = travel(t, 14.55, 15.05)
        ui = 1 - phase(t, 12.92, 13.04)
        if ui > 0:
            c.save(); c.translate(540, cy); c.scale(s, s); c.translate(-PX, -PY)
            device(c, PX, PY, PW, PH, 84, ui); c.restore()
        else:
            device(c, 540, cy, w, h, r, 0, max(0, b), bez=mix(11.4, 18, min(1, p)))
        if g > 0:                            # la pantalla se abre hacia el cierre
            x0, y0 = 540 - w / 2 + 18, cy - h / 2 + 18
            x, y, X, Y = lerp((x0, y0, x0 + w - 36, y0 + h - 36), (0, 0, W, HH), g)
            c.save(); c.clipRRect(rr(x, y, X - x, Y - y, 16 * (1 - g)), True)
            arcs(c, x, y, X - x, Y - y, col(SKY, NAVY, g), col(SKYARC, ARC, g)); c.restore()
    f = lambda s, a, b: line(c, s, 1550, 64, SOFT, t, a, b, face="SemiBold")
    f("Celular", 12.1, 12.95); f("Tablet", 13.08, 13.7); f("Laptop", 13.83, 14.5)

def end(c, t):
    push = .06 * (1 - arrive(t, 15, 16.4))
    arcs(c, 0, 0, W, HH, NAVY, ARC, push=push)
    p = arrive(t, 15.0, 15.4)
    w = 800; h = w * LOGO.height() / LOGO.width()
    c.save(); c.translate(540, 480 + 40 * (1 - p)); c.scale(mix(.94, 1, p), mix(.94, 1, p))
    c.drawImageRect(LOGO, sk.Rect.MakeXYWH(-w / 2, -h / 2, w, h),
                    sk.SamplingOptions(sk.FilterMode.kLinear, sk.MipmapMode.kLinear), paint(WHITE, phase(t, 15, 15.16)))
    c.restore()
    line(c, "¿Tu empresa aún", 800, 86, WHITE, t, 15.5)
    line(c, "no lo ofrece?", 900, 86, WHITE, t, 15.62)
    q = settle(t, 16.0, 16.45)
    if t >= 16:
        c.save(); c.translate(540, 1090); c.scale(mix(.86, 1, q), mix(.86, 1, q)); a = phase(t, 16, 16.1)
        c.drawRRect(rr(-420, -105, 840, 210, 105), paint(WA, a))
        c.save(); c.translate(-368, -56); c.scale(4.65, 4.65); WAICON.render(c); c.restore()
        text(c, "Escríbenos por WhatsApp", -222, -28, 42, NAVY, a, "SemiBold", 0)
        text(c, TELEFONO, -224, 58, 88, NAVY, a, "Bold", 0); c.restore()
    line(c, "Santo Domingo y Punta Cana", 1290, 44, PALE, t, 16.4, face="SemiBold")
    for i, s in enumerate(("Para empleados con 6 meses o más en empresas aliadas.",
                           "Sujeto a aprobación. Ejemplo ilustrativo.",
                           "*Salvo disposición expresa de la Gerencia General.")):
        line(c, s, 1390 + 46 * i, 32, PALE, t, 16.6, face="Medium")

def draw(c, t):
    if t >= 15.05: return end(c, t)
    if t >= 11.8: return owned(c, t)
    # fondo: marino a claro desde el centro del celular
    arcs(c, 0, 0, W, HH, NAVY, ARC, push=.05 * phase(t, 0, 2))
    R = 1700 * travel(t, 1.95, 2.55)
    if R: c.drawCircle(PX, PY, R, paint(LIGHT))
    line(c, "Tu próximo celular", 345, 100, WHITE, t, -.3, 1.95)
    line(c, "en 12 quincenas", 457, 100, PALE, t, 1.0, 1.95)
    if t < 1.0:
        p = arrive(t, -.12, .55)
        c.save(); c.translate(PX, PY + 420 * (1 - p)); c.rotate(-9 * (1 - p)); c.scale(mix(1.25, 1, p), mix(1.25, 1, p)); c.translate(-PX, -PY)
        shadow(c, PX - PW / 2, PY - PH / 2, PW, PH, 84, .5, 50, 40); device(c, PX, PY, PW, PH, 84); c.restore()
    else: cards(c, t)
    line(c, rd(CUOTA) + " por quincena", 350, 88, NAVY, t, 2.6, 4.85)
    line(c, f"Ejemplo: equipo de {rd(PRECIO)}", 440, 46, SOFT, t, 2.85, 4.85, face="Medium")
    line(c, "Se descuenta", 340, 92, NAVY, t, 5.1, 8.9)
    line(c, "de tu nómina", 440, 92, SKY, t, 5.22, 8.9)
    payroll(c, t); zero(c, t)

_s, FR = None, 0.0
def scene(t, i=0):
    global _s, FR
    FR = i / FPS if i else t
    if _s is None: _s = sk.Surface.MakeRaster(sk.ImageInfo.Make(W, HH, sk.kRGBA_8888_ColorType, sk.kPremul_AlphaType))
    c = _s.getCanvas(); c.clear(sk.ColorWHITE); c.save(); draw(c, t); c.restore()
    return _s.toarray(colorType=sk.kRGBA_8888_ColorType)[:, :, :3].copy()

def samples(t):
    fast = ((0, .4), (1.9, 3.1), (4.8, 5.6), (8.9, 9.7), (11, 12.3), (14.5, 15.1))
    if any(x - .04 <= t < x + .36 for x in TICKS) or 8.95 <= t < 9.3: return 20
    return 10 if any(a <= t < b for a, b in fast) else 1

if __name__ == "__main__":                   # hoja de contacto: film.py salida.png t1 t2 ...
    from PIL import Image
    ts = [float(x) for x in sys.argv[2:]]; n = min(6, len(ts)); w, h = 324, 576
    sheet = Image.new("RGB", (n * w, -(-len(ts) // n) * h))
    for j, t in enumerate(ts): sheet.paste(Image.fromarray(scene(t)).resize((w, h), 1), (j % n * w, j // n * h))
    sheet.save(sys.argv[1])
