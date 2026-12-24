"""Dembow original a 120 bpm: instrumentos muestreados (FluidR3 GM, licencia MIT) + síntesis.  Uso: audio.py salida.wav [fiesta|calle]"""
import os, subprocess, sys, tempfile, wave
import mido
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR, DUR, B = 48000, 30, .5
rng = np.random.default_rng(7); L = SR * (DUR + 3)
bat, mel, sub, fx = (np.zeros((L, 2)) for _ in range(4))
T = lambda d: np.arange(int(d * SR)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
filt = lambda x, f, k, o=2: sosfilt(butter(o, f, k, fs=SR, output="sos"), x)
def put(bus, x, t, g=1.0, pan=0.0):
    i = int(t * SR); x = x[:max(0, L - i)]
    if x.ndim == 1: x = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1)
    bus[i:i + len(x)] += x * g
def sierra(f, t, ph=0): return 2 * ((f * t + ph) % 1) - 1
def barrido(x, f0, f1, d=None, n=12):
    """Filtro pasabajos que se abre o cierra por tramos con cruce suave."""
    out = np.zeros_like(x); m = len(x); h = m / n; k = np.arange(m) / h
    for j in range(n + 1): out += filt(x, min(20000, f0 * (f1 / f0) ** (j / n)), "low") * np.clip(1 - abs(k - j), 0, 1)
    return out
def bombo(): t = T(.32); return np.tanh(2.2 * np.sin(2*np.pi*(46*t + 11*(1 - np.exp(-t*34)))) * np.exp(-t*9)) + .3 * filt(rng.normal(size=len(t)), 2500, "high") * np.exp(-t*260)
def palma():
    t = T(.26); n = filt(rng.normal(size=len(t)), [1100, 8500], "band"); e = sum(np.where(t >= a, np.exp(-(t - a) * 190), 0) for a in (0, .010, .021)) + np.where(t >= .028, np.exp(-(t - .028) * 21), 0); return n * e
def hat(d=.045): t = T(d); return filt(rng.normal(size=len(t)), 8200, "high") * np.exp(-t / d * 4.5)
def acorde(ms, d, f0=500, f1=6500, corto=True):
    """Supersaw estéreo de 7 voces."""
    t = T(d); o = []
    for ch in range(2):
        x = sum(sierra(hz(m) * 2 ** (c / 1200), t, rng.random()) for m in ms for c in (-19, -11, -5, 0, 6, 12, 18)) / (len(ms) * 3.2)
        o.append(barrido(x, f1, f0) if corto else barrido(x, f0, f1))
    e = np.minimum(1, t / .004) * np.minimum(1, (d - t) / .03) * (np.exp(-t * 3.2) if corto else 1); return np.stack(o, 1) * e[:, None]
def bajo(m, d):
    t = T(d); f = hz(m); x = np.sin(2*np.pi*f*t) * .9 + .55 * filt(sierra(f * 1.004, t) + sierra(f * .996, t, .3), 900, "low") + .25 * np.sin(2*np.pi*2*f*t + 3.2 * np.exp(-t*14) * np.sin(2*np.pi*2*f*t))
    return np.tanh(1.5 * x) * np.minimum(1, t / .004) * np.minimum(1, (d - t) / .02)
def pluck(m, d=.42): t = T(d); f = hz(m); return np.sin(2*np.pi*f*t + 3.4 * np.exp(-t*20) * np.sin(2*np.pi*3*f*t)) * np.exp(-t*9) * np.minimum(1, t / .002)
def voz(m, d=.24, v=0):
    """Corte vocal sintético: sierra con formantes."""
    t = T(d); x = sierra(hz(m) * (1 + .03 * np.exp(-t * 40)), t); F = ((800, 1150, 2900), (400, 1700, 2600))[v]
    return sum(filt(x, [f * .9, f * 1.1], "band") * g for f, g in zip(F, (1, .7, .35))) * np.minimum(1, t / .008) * np.minimum(1, (d - t) / .05) * 2.2
def riser(d): t = T(d); u = t / d; return (barrido(rng.normal(size=len(t)), 400, 14000) * .5 + .25 * sierra(1, np.cumsum(180 * 2 ** (u * 2.6)) / SR)) * u ** 2.2
def golpe(): t = T(1.6); return np.tanh(1.8 * np.sin(2*np.pi*(38*t + 14*(1 - np.exp(-t*16)))) * np.exp(-t*2.6)) + .35 * filt(rng.normal(size=len(t)), [300, 7000], "band") * np.exp(-t*6)
def fuera(d=.36): t = T(d); u = t / d; n = rng.normal(size=len(t)); return (filt(n, [500, 3500], "band") + .6 * filt(n, [3500, 11000], "band") * u) * np.where(u < .55, (u / .55) ** 2, ((1 - u) / .45) ** 1.5)
def click(f=2100): t = T(.05); return np.sin(2*np.pi*f*t) * np.exp(-t*120) + .3 * hat(.05)[:len(t)]

def caja(f=235):
    """Redoblante seco y agudo del dembow."""
    t = T(.17); return np.tanh(2.4 * (.8 * np.sin(2*np.pi*(f*t + 3.2*(1 - np.exp(-t*60)))) * np.exp(-t*30) + .75 * filt(rng.normal(size=len(t)), [1500, 9500], "band") * np.exp(-t*24)))
def timbal(f): t = T(.22); return np.sin(2*np.pi*(f*t + 2.5*(1 - np.exp(-t*45)))) * np.exp(-t*17) + .18 * filt(rng.normal(size=len(t)), 3000, "high") * np.exp(-t*90)
def guira(d=.07): t = T(d); return filt(rng.normal(size=len(t)), [5200, 14000], "band") * np.minimum(1, t / .012) * np.exp(-t / d * 3) * (1 + .5 * np.sign(np.sin(2*np.pi*115*t)))
def b808(m, d):
    t = T(d); f = hz(m); return np.tanh(2.3 * np.sin(2*np.pi*(f*t + 1.6*(1 - np.exp(-t*38))))) * np.minimum(1, t / .003) * np.minimum(1, (d - t) / .03) * np.exp(-t * 1.6)
def lead(m, d=.13):
    """Sinte corto y nasal para el gancho."""
    t = T(d); f = hz(m); x = np.sign(np.sin(2*np.pi*f*t)) * .5 + .5 * sierra(f * 1.006, t); return filt(x, [350, 5200], "band") * np.minimum(1, t / .003) * np.minimum(1, (d - t) / .03) * np.exp(-t * 5)

ESTILO = sys.argv[2] if len(sys.argv) > 2 else "fiesta"; FIESTA = ESTILO == "fiesta"
SF2 = os.environ.get("SF2", "/usr/share/sounds/sf2/FluidR3_GM.sf2")
# ---- Instrumentos muestreados: se apuntan notas por grupo y FluidSynth las toca ----
NOTAS = {}
def toca(g, prog, m, t, d, v=100):
    for n in (m if isinstance(m, (list, tuple)) else [m]): NOTAS.setdefault((g, prog), []).append((n, t, d, int(min(127, v))))
def perc(n, t, v=100, g="perc", kit=0): toca(g, ("kit", kit), n, t, .1, v)
def banda(grupo):
    mid = mido.MidiFile(ticks_per_beat=480); ch = 0
    for (g, prog), ns in NOTAS.items():
        if g != grupo: continue
        k = 9 if isinstance(prog, tuple) else (ch if ch != 9 else 10); ch += 0 if k == 9 else 1; ch += ch == 9; ev = []
        for n, t, d, v in ns: ev += [(t, 1, n, v), (t + d, 0, n, 0)]
        tr = mido.MidiTrack(); mid.tracks.append(tr); tr.append(mido.Message("program_change", channel=k, program=prog[1] if isinstance(prog, tuple) else prog)); u = 0
        for t, on, n, v in sorted(ev): w = round(t * 960); tr.append(mido.Message("note_on" if on else "note_off", channel=k, note=n, velocity=v, time=w - u)); u = w
    with tempfile.TemporaryDirectory() as D:
        mid.save(D + "/a.mid"); subprocess.run(["fluidsynth", "-ni", "-q", "-R", "0", "-C", "0", "-g", "0.7", "-r", str(SR), "-F", D + "/a.wav", SF2, D + "/a.mid"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        w = wave.open(D + "/a.wav"); x = np.frombuffer(w.readframes(-1), "<i2").reshape(-1, 2) / 32768
    y = np.zeros((L, 2)); n = min(L, len(x)); y[:n] = x[:n]; return y
def nivel(x, r):                             # lleva un grupo a un volumen dado (RMS de las partes que suenan)
    e = np.sqrt((x ** 2).mean(1)); a = e[e > e.max() * .05]; return x * r / (np.sqrt((a ** 2).mean()) + 1e-9)
# ---- Coro de calle: ocho gargantas que gritan "¡eh!" ----
coro = np.zeros((L, 2))
def eh(t, m=57, d=.20, g=1.0, n=8):
    for k in range(n):
        dd = d * rng.uniform(.85, 1.15); u = T(dd); f = hz(m + (12 if k % 3 == 2 else 0)) * 2 ** (rng.uniform(-45, 45) / 1200) * (1 + .10 * np.exp(-u * 22) - .10 * (u / dd) ** 2)
        x = sierra(1, np.cumsum(f) / SR) + .20 * rng.normal(size=len(u)); q = rng.uniform(.93, 1.09)
        y = sum(filt(x, [a * q * .90, a * q * 1.10], "band") * w for a, w in ((560, 1.0), (1850, .75), (2600, .45), (3500, .2)))
        put(coro, np.tanh(3 * y) * np.minimum(1, u / .012) * np.minimum(1, (dd - u) / .07), t + rng.uniform(0, .016), .16 * g, rng.uniform(-.8, .8))
# ---- Batería dembow ----
bombos = []
def ritmo(a, b, lleno=True):
    for k in range(round((b - a) / .125)):
        t = a + k * .125; s = round(t / .125) % 16; c = round(t / .125) // 16
        if s % 4 == 0: put(bat, bombo(), t, .95); bombos.append(t)
        if s in (3, 6, 11, 14): put(bat, caja(), t, .42); perc(40, t, 118, "caja"); perc(39, t, 80, "caja", 25)
        if not lleno: continue
        perc(70, t, 88 if s % 4 == 2 else 58)                                 # maracas
        if s % 4 == 0: perc(74 if FIESTA else 69, t, 80)                      # güiro / cabasa
        if FIESTA and s in (0, 2, 5, 7, 10, 12, 15): perc((63, 64, 62)[s % 3], t, 84)      # congas
        if s in (2, 10): perc(56, t, 66 if FIESTA else 44)                    # campana
        if c % 2 and s >= 12 and t < b - .01: [perc(n, t + j * .0625, 96 + 5 * j) for j, n in enumerate((65, 65) if s < 14 else (66, 66))]
# ---- Melodía y armonía originales (paso de 16, nota) por compás de 2 s ----
if FIESTA:                                   # La menor: Am – F – G – E
    ACO = [(33, [57, 60, 64]), (29, [57, 60, 65]), (31, [55, 59, 62]), (28, [56, 59, 64])]
    GANCHO = [((0, 76), (3, 76), (6, 74), (8, 72), (10, 74), (11, 76), (14, 72)), ((0, 77), (3, 77), (6, 76), (8, 74), (10, 72), (11, 69)),
              ((0, 74), (3, 74), (6, 72), (8, 71), (10, 72), (11, 74), (14, 79)), ((0, 76), (2, 75), (3, 76), (6, 80), (8, 76), (11, 71))]
else:                                        # Re menor, oscuro: Dm – Dm – Bb – A
    ACO = [(26, [57, 62, 65]), (26, [57, 62, 65]), (34, [58, 62, 65]), (33, [57, 61, 64])]
    GANCHO = [((0, 74), (3, 77), (6, 74), (8, 74), (11, 72), (14, 69)), ((0, 74), (3, 77), (6, 81), (8, 79), (11, 77), (14, 75)),
              ((0, 74), (3, 77), (6, 74), (8, 74), (11, 72), (14, 70)), ((0, 73), (3, 76), (6, 73), (8, 73), (10, 76), (11, 81))]
A = lambda t: ACO[int(t / 2 + 1e-6) % 4]
def tema(a, b, g=1.0, coros=True):
    for k in range(round((b - a) / .125)):
        t = a + k * .125; s = round(t / .125) % 16; c = int(t / 2 + 1e-6) % 4; r, ms = A(t)
        if s in ((0, 3, 6, 8, 11, 14) if FIESTA else (0, 3, 7, 10, 11, 14)): put(sub, b808(r + (12 if s in (6, 14) else 0), .34), t, .5 * g); FIESTA and toca("bajo", 38, r + 12, t, .2, 96)
        for p, m in GANCHO[c]:
            if p != s: continue
            if FIESTA: toca("gancho", 61, [m - 12, m], t, .19, 112 * g); toca("gancho", 56, m, t, .17, 108 * g); toca("gancho", 62, m, t, .15, 78 * g)
            else: toca("gancho", 11, m, t, .24, 112 * g); toca("gancho", 80, m - 12, t, .13, 70 * g); toca("gancho", 114, m, t, .2, 74 * g)
        if FIESTA and s in (0, 2, 3, 5, 6, 8, 10, 11, 13, 14): toca("piano", 1, [ms[(s * 2) % 3] + 12, ms[(s * 2) % 3] + 24] if s % 2 else [m + 12 for m in ms], t, .11, 88 * g)
        if not FIESTA and s in (3, 6, 11, 14): put(mel, acorde(ms, .15, 700, 5000), t, .15 * g)
        if coros and s in ((4, 12, 14) if FIESTA else (4, 7, 12)): eh(t, (57 if FIESTA else 50), .17 if s != 4 else .24, g)
def redoble(a, b, n):
    for k in range(n): u = (k / n) ** .75; t = a + (b - a) * u; perc(40, t, 50 + 70 * k / n, "caja"); perc(65 if k % 2 else 66, t, 60 + 60 * k / n)
def golpetazo(t, ms, d=.45):
    put(fx, golpe(), t, .5); perc(49, t, 105, "plato"); toca("gancho", 61, ms, t, d, 120); toca("gancho", 56, ms[-1], t, d, 112); toca("gancho", 48, ms, t, d, 90)

# 0–4 s: un golpe por plano y subida
for k in range(4): r, ms = ACO[k]; golpetazo(k * .5, [m + 12 for m in ms], .22); eh(k * .5 + .25, 57 if FIESTA else 50, .2)
for k in range(16): perc(70, k * .125, 76)
put(fx, riser(1.85), 2.05, .24); redoble(2, 3.75, 20); [eh(2 + x, 57 if FIESTA else 50, .2, .8) for x in (.5, 1, 1.5, 1.75)]
toca("gancho", 48, [m + 12 for m in ACO[3][1]], 2, 1.7, 84)
ritmo(4, 13.5); tema(4, 13.5)                # catálogo
put(fx, riser(1.4), 13.52, .26); redoble(13.5, 14.8, 16); [eh(13.5 + x, 57 if FIESTA else 50, .18) for x in (0, .5, .75, 1, 1.25)]; toca("gancho", 48, [m + 12 for m in ACO[3][1]], 13.5, 1.3, 88)
ritmo(15, 19.75); tema(15, 19.75, .85, False)   # precio y cuotas: una nota más alta con cada pago
PAGOS = [17.0, 17.375, 17.625, 17.875, 18.0, 18.25, 18.375, 18.5, 18.75, 18.875, 19.0, 19.125]
ESC = (0, 3, 5, 7, 10)
for k, t in enumerate(PAGOS): toca("pagos", 9, (81 if FIESTA else 74) + ESC[k % 5] + 12 * (k // 5), t, .3, 104); put(fx, click(), t, .14)
eh(19.25, 57 if FIESTA else 50, .3, 1.2); put(fx, riser(.9), 19.1, .22); redoble(19.5, 19.95, 6)
golpetazo(20, [m + 12 for m in ACO[2][1]], 1.2)   # 0 %: medio tiempo
for x in (0, .75, 1.0, 1.75): put(bat, bombo(), 20 + x, .95); bombos.append(20 + x)
for x in (.375, 1.375): put(bat, caja(), 20 + x, .5); perc(40, 20 + x, 118, "caja")
[eh(20 + x, 57 if FIESTA else 50, .2) for x in (.5, 1.0, 1.25, 1.5)]; put(fx, riser(.95), 21.03, .26); redoble(21, 21.9, 12)
ritmo(22, 28); tema(22, 28, 1.05)            # último coro y cierre
ritmo(28, 29, False); [eh(28 + x, 57 if FIESTA else 50, .2) for x in (.25, .5, .75)]
golpetazo(28, [m + 12 for m in ACO[0][1]], .3); golpetazo(29, [m + 12 for m in ACO[0][1]], .8); put(sub, b808(ACO[0][0], .9), 29, .6); eh(29, 57 if FIESTA else 50, .4, 1.3)
for t in (4, 15, 22, 25): put(fx, golpe(), t, .50); perc(49, t, 100, "plato")
for t in (2, 4, 6, 7.5, 9, 10, 11.5, 12.5, 13.5, 15, 17, 20, 22, 25): put(fx, fuera(), t - .20, .16)

# ---- Mezcla ----
duck = np.ones(L); t = T(.30); c = 1 - .42 * np.exp(-t * 15) * np.minimum(1, (.30 - t) / .05)
for k in bombos: i = int(k * SR); duck[i:i + len(c)] = np.minimum(duck[i:i + len(c)], c)
D = duck[:, None]; eq = lambda x, f, k: np.stack([filt(x[:, c], f, k) for c in (0, 1)], 1); G = {g for g, _ in NOTAS}
gan = np.tanh(eq(nivel(banda("gancho"), .15), 170, "high") * 1.7) * .62
fijo = lambda x, db: x * 10 ** (db / 20) / np.sqrt((x[4 * SR:13 * SR] ** 2).mean()); gan = fijo(gan, -17.5); coro = fijo(coro, -21.5)   # gancho y coro por delante
n = T(1.0); ir = np.stack([filt(rng.normal(size=len(n)), [400, 7500], "band") * np.exp(-n * 7) for _ in range(2)], 1); ir /= np.sqrt((ir ** 2).sum(0))
seco = gan + mel + coro + (nivel(banda("pagos"), .06))
if "piano" in G: seco = seco + eq(nivel(banda("piano"), .055), 260, "high")
rev = np.stack([fftconvolve(seco[:, c], ir[:, c])[:L] for c in (0, 1)], 1)
bajos = np.repeat(filt(sub.mean(1), 30, "high")[:, None], 2, 1) * .80 + (nivel(banda("bajo"), .05) if "bajo" in G else 0)
ritmos = bat * .85 + nivel(banda("caja"), .13) + nivel(banda("perc"), .062) + nivel(banda("plato"), .05)
x = np.tanh(ritmos * 1.15) + (seco + rev * .16 + bajos) * D + fx * .8
x = x[:SR * DUR]; x = np.tanh(x * 1.15 / np.percentile(abs(x), 99.7)); x[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))[:, None] ** 1.5; x *= .84 / abs(x).max()
if os.environ.get("PARTES"): print({k: round(float(20 * np.log10(np.sqrt((v[4 * SR:13 * SR] ** 2).mean()) + 1e-9)), 1) for k, v in dict(ritmo=ritmos, bajos=bajos * D, gancho=gan, coro=coro, rev=rev * .16).items()})
with wave.open(sys.argv[1], "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
