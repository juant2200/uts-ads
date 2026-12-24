"""Música original limpia y moderna, al estilo de los anuncios de Apple, a 128 bpm para el anuncio de GMP (32 s): chasquidos, marimba, piano, bajo redondo y silencios, en Re mayor.  Uso: audio_apple.py salida.wav"""
import sys
from pathlib import Path
sys.argv = [sys.argv[0], sys.argv[1], "calle"]
src = (Path(__file__).parent.parent / "financiamiento/audio.py").read_text().replace("DUR, B = 48000, 30, .5", "DUR, B = 48000, 32, .5"); assert "48000, 32" in src
exec(compile(src[:src.index("# ---- Coro de calle")], "base", "exec"))
N = 60 / 128; S = N / 4; C = N * 4
CORTES = [1.5, 3, 4.5, 6, 7.5, 12, 13.25, 14.75]                               # los mismos cortes de imagen que audio_rock.py
ARM = ((43, (59, 62, 66, 69)), (45, (57, 61, 64, 69)), (47, (57, 62, 66, 69)), (50, (57, 61, 66, 69)))          # Sol maj7, La, Si m7, Re maj7: un compás cada uno
arm = lambda t: ARM[int(t / C + 1e-6) % 4]
bombos = []
def snap():
    t = T(.16); n = rng.normal(size=len(t)); return (filt(n, [1700, 3400], "band") * 1.6 * np.exp(-t * 75) + .5 * np.sin(2*np.pi*2300*t) * np.exp(-t * 110)) * np.minimum(1, t / .001)
def kick(): t = T(.26); return np.sin(2*np.pi*(52*t + 5*(1 - np.exp(-t*48)))) * np.exp(-t*13) + .10 * filt(rng.normal(size=len(t)), 3000, "high") * np.exp(-t*320)
def redondo(m, d): t = T(d); f = hz(m); return np.tanh(1.3 * (np.sin(2*np.pi*f*t) + .28 * np.sin(4*np.pi*f*t) + .10 * np.sin(6*np.pi*f*t))) * np.minimum(1, t / .006) * np.minimum(1, (d - t) / .03) * np.exp(-t * 1.4)
def pasos(a, b):
    for k in range(round((b - a) * 16)): t = (a + k / 16) * C; yield t, round(t / S) % 16, round(t / S) // 16
def ritmo(a, b, bombo_=True, palmas=True, platos=True):
    for t, s, c in pasos(a, b):
        if bombo_ and s in ((0, 6, 10) if c % 2 == 0 else (0, 4, 10, 14)): put(bat, kick(), t, .95); bombos.append(t)
        if s in (4, 12): put(bat, snap(), t, .60, -.12); put(bat, snap(), t + .009, .40, .25); palmas and put(bat, palma(), t, .34)
        if platos and s % 2 == 0 and s % 4: put(bat, hat(.05), t, .16, .3)
        if platos and s in (3, 7, 11, 15): put(bat, hat(.025), t, .07, -.3)
OST = (0, None, 2, None, 3, None, 1, 2, None, 3, None, 2, 0, None, 3, None)     # figura de marimba sobre el acorde
def marimba(a, b, g=1.0, oct_=12):
    for t, s, c in pasos(a, b):
        i = OST[s]
        if i is not None: n = arm(t)[1][i] + oct_; toca("marimba", 12, n, t, .3, (96 if s % 4 == 0 else 80) * g); put(mel, pluck(n, .3), t, .045 * g, .4 * np.sin(s * 1.1))
def piano(a, b, g=1.0):
    for t, s, c in pasos(a, b):
        if s in (0, 3, 6, 11): r, ac = arm(t); toca("piano", 0, [r + 12, *ac], t, S * (2.2 if s else 3), (92 if s == 0 else 76) * g)
def bajo_(a, b, g=1.0):
    for t, s, c in pasos(a, b):
        if s in (0, 6, 10): put(sub, redondo(arm(t)[0] - 12, S * (5 if s == 0 else 3.4)), t, .55 * g)
def cama(a, b, g=1.0):
    t = a
    while t < b - 1e-6: d = min(1 - t % 1, b - t); toca("cama", 89, [arm(t * C)[0] + 12, *arm(t * C)[1]], t * C, d * C * .98, 70 * g); t += d
GANCHO = [((0, 81), (3, 78), (6, 74), (10, 76)), ((0, 76), (3, 78), (6, 81), (12, 85)), ((0, 86), (3, 85), (6, 81), (10, 78)), ((0, 78), (4, 76), (8, 74))]
def gancho(a, b, g=1.0):
    for t, s, c in pasos(a, b):
        for p, m in GANCHO[c % 4]:
            if p == s: toca("campana", 9, m + 12, t, .6, 84 * g); toca("campana", 11, m, t, .6, 88 * g); put(mel, pluck(m, .5), t, .10 * g)
def nota(t, g=1.0): r, ac = arm(t); toca("piano", 0, [r - 0, r + 12, *ac], t, N * 1.6, 112 * g); toca("campana", 9, ac[-1] + 24, t, .8, 88 * g); put(sub, redondo(r - 12, N * 1.5), t, .5 * g)
# 0: el tanque — solo chasquidos, marimba y aire
ritmo(0, 1.4, False, False, False); marimba(0, 1.4); nota(0, .8); ritmo(.75, 1.4, False, False)
# 1.5 y 3: entra el pulso; se corta un instante cuando tachan "Saltar anuncio"
ritmo(1.5, 2.9); marimba(1.5, 2.95); bajo_(1.5, 2.9); piano(1.5, 2.95, .9)
ritmo(3, 3.5); marimba(3, 3.55); bajo_(3, 3.5); piano(3, 3.5); put(fx, click(1500), 3 * C + 1.0, .35); ritmo(3.75, 4.4); marimba(3.75, 4.45); bajo_(3.75, 4.4); piano(3.75, 4.4)
# 4.5: 24 horas — respiro; 6: el público, va creciendo
cama(4.5, 6, .9); marimba(4.5, 6, .85, 24); ritmo(4.5, 6, False, False, False); [put(fx, click(1300 + 40 * k), 4.5 * C + .2 + .042 * k, .07) for k in range(24)]
ritmo(6, 7.25); marimba(6, 7.4); bajo_(6, 7.25); piano(6, 7.25, .9); cama(6, 7.4, .8); put(fx, riser(1.0), 7.5 * C - 1.05, .10)
# 7.5: clientes — tema completo, con un toque de campana en cada cliente
ritmo(7.5, 11.9); marimba(7.5, 11.9); bajo_(7.5, 11.9, 1.05); piano(7.5, 11.9); cama(7.5, 12, .9); gancho(7.5, 11.9)
# 12: las estaciones; 13.25: tres pasos, uno por golpe; 14.75: cierre
ritmo(12, 13.15); marimba(12, 13.2); bajo_(12, 13.15); piano(12, 13.15); cama(12, 13.25); gancho(12, 13.1, .9)
marimba(13.25, 14.6, .8, 24); cama(13.25, 14.75, .7); [(nota((13.5 + k * .25) * C, .95), put(bat, snap(), (13.5 + k * .25) * C, .6), put(bat, kick(), (13.5 + k * .25) * C, .9)) for k in range(3)]; ritmo(14.25, 14.65, False, True); put(fx, riser(.8), 14.75 * C - .85, .10)
ritmo(14.75, 15.9); marimba(14.75, 15.95); bajo_(14.75, 15.9); piano(14.75, 15.9); cama(14.75, 16); gancho(14.75, 15.9)
toca("piano", 0, [38, 50, 57, 62, 66, 69, 74], 16 * C, 2.2, 112); toca("campana", 9, [93, 98], 16 * C, 1.6, 90); toca("cama", 89, [50, 57, 62, 66], 16 * C, 1.6, 74); put(sub, redondo(26 + 12, 1.6), 16 * C, .6); put(bat, kick(), 16 * C, .9); put(bat, snap(), 16 * C, .5)
for a in CORTES: nota(a * C, .85); put(fx, fuera(.4), a * C - .24, .13)
for k in range(1, 12): t = (7.5 + k * .375) * C; put(fx, fuera(.24), t - .13, .08); toca("campana", 9, 98, t, .4, 62)
for k in range(1, 4): toca("campana", 9, 93 + 2 * (k % 2), (1.5 + k * .375) * C, .4, 70)
# ---- Mezcla: limpia, con aire y sin distorsión ----
duck = np.ones(L); t = T(.20); c = 1 - .30 * np.exp(-t * 17) * np.minimum(1, (.20 - t) / .04)
for k in bombos: i = int(k * SR); duck[i:i + len(c)] = np.minimum(duck[i:i + len(c)], c)
D = duck[:, None]; eq = lambda x, f, k: np.stack([filt(x[:, c], f, k) for c in (0, 1)], 1); rms = lambda x: np.sqrt((x[int(15 * SR):int(22 * SR)] ** 2).mean()) + 1e-9; fijo = lambda x, db: x * 10 ** (db / 20) / rms(x)
ma, pi, ca, cm = eq(banda("marimba"), 180, "high"), eq(banda("piano"), 120, "high"), eq(banda("campana"), 500, "high"), eq(banda("cama"), 220, "high")
ma, pi, ca, cm, sy = fijo(ma, -21), fijo(pi, -20.5), fijo(ca, -26), fijo(cm, -27.5), fijo(mel, -28); bt = fijo(bat, -18); bajos = fijo(np.repeat(filt(sub.mean(1), 30, "high")[:, None], 2, 1), -20)
n = T(1.5); ir = np.stack([filt(rng.normal(size=len(n)), [500, 9000], "band") * np.exp(-n * 4.6) for _ in range(2)], 1); ir /= np.sqrt((ir ** 2).sum(0)); seco = ma * .6 + pi * .5 + ca * 1.2 + sy + eq(bt, 900, "high") * .25
rev = np.stack([fftconvolve(seco[:, c], ir[:, c])[:L] for c in (0, 1)], 1); x = bt + (ma + pi + ca + sy + cm * 1.0 + rev * .22) * D + bajos * D + fx * .6
x = x[:SR * DUR]; x = np.tanh(x * .8 / np.percentile(abs(x), 99.8)); x[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR))[:, None] ** 1.3; x *= .84 / abs(x).max()
print({k: round(float(20 * np.log10(rms(v))), 1) for k, v in dict(bat=bt, marimba=ma, piano=pi, campana=ca, bajos=bajos, rev=rev * .22).items()})
with wave.open(sys.argv[1], "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
