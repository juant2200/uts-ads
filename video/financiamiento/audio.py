"""Dembow original (120 bpm) y efectos, sintetizados con NumPy.  Uso: audio.py salida.wav"""
import sys, wave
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

# Fa menor: Fm – Db – Eb – C, un compás (2 s) cada uno
ACO = [(29, [60, 65, 68]), (25, [61, 65, 68]), (27, [58, 63, 67]), (24, [60, 64, 67])]
A = lambda t: ACO[int(t / 2 + 1e-6) % 4]
bombos = []
def ritmo(a, b, hats=True):
    """Dembow: bombo a negras y caja en 3-3-2 (pasos 3, 6, 11 y 14 de 16)."""
    for k in range(round((b - a) / .125)):
        t = a + k * .125; s = round(t / .125) % 16
        if s % 4 == 0: put(bat, bombo(), t, .95); bombos.append(t)
        if s in (3, 6, 11, 14): put(bat, caja(), t, .60); put(bat, palma(), t, .26, .2)
        if hats:
            put(bat, guira(.10 if s % 4 == 2 else .055), t, .24 if s % 4 == 2 else .13, .35)
            if s % 2: put(bat, hat(.03), t, .10, -.4)
            if s in (7, 10): put(bat, timbal(330 if s == 7 else 247), t, .20, -.45)
        if s == 0 and round(t / 2) % 2 and t + 2 <= b: [put(bat, timbal(f), t + 1.5 + q * .0625, .26, p) for q, f, p in ((0, 392, -.5), (1, 392, -.3), (2, 330, 0), (4, 294, .3), (5, 294, .4), (6, 220, .5))]
RIFF = {0: 0, 3: 0, 4: 1, 6: 2, 8: 1, 11: 0, 12: 2, 14: 1}
def gancho(a, b, g=1.0):
    for k in range(round((b - a) / .125)):
        t = a + k * .125; s = round(t / .125) % 16; r, ms = A(t)
        if s in (0, 3, 6, 8, 11, 14): put(sub, b808(r + (12 if s in (6, 14) else 0), .34 if s in (0, 8) else .30), t, .60 * g)
        if s in RIFF: put(mel, lead(ms[RIFF[s]] + 12), t, .25 * g, -.15); put(mel, lead(ms[RIFF[s]] + 24, .10), t, .07 * g, .3)
        if s in (3, 6, 11, 14): put(mel, acorde(ms, .16, 900, 8000), t, .22 * g)
        if s in (2, 5, 10, 13, 15): put(mel, voz(ms[(s * 3) % 3] + (12 if s != 13 else 7), .13, s % 2), t, .36 * g, .45 * (-1) ** s)
# 0–4 s: golpes secos con cada plano macro, luego subida
for k, m in enumerate((56, 60, 63, 68)): put(fx, golpe(), k * .5, .50); put(mel, acorde([m, m + 7, m + 12], .3, 500, 8000), k * .5, .34); put(mel, voz(m + 12, .2, k % 2), k * .5 + .25, .34, .4 * (-1) ** k)
for k in range(16): put(bat, hat(.03), k * .125, .16, .3 * (-1) ** k)
put(mel, acorde([53, 56, 60, 63, 67], 1.95, 300, 7500, False), 2, .22); put(fx, riser(1.85), 2.05, .30)
for k in range(15): put(bat, caja(200 + 12 * k), 2 + (k * .25 if k < 4 else 1 + (k - 4) * .0833), .14 + .024 * k)
# 4–13.5: primer drop
ritmo(4, 13.5); gancho(4, 13.5)
# 13.5–15: quiebre
put(mel, acorde([52, 55, 60, 64, 67], 1.45, 400, 9000, False), 13.5, .24); put(fx, riser(1.4), 13.52, .32)
for k in range(6): put(mel, voz(68 + (0, 3, 7, 12, 15, 19)[k], .14, k % 2), 13.75 + k * .1667, .30, .5 * (-1) ** k)
# 15–20: precio y cuotas; el arpegio sube con cada pago
ritmo(15, 19.75); gancho(15, 19.75, .82)
PAGOS = [17.0, 17.375, 17.625, 17.875, 18.0, 18.25, 18.375, 18.5, 18.75, 18.875, 19.0, 19.125]
for k, t in enumerate(PAGOS): put(fx, pluck((68, 70, 72, 75, 77, 80, 82, 84, 87, 89, 92, 96)[k], .5), t, .26, .3 * (-1) ** k); put(fx, click(), t, .16)
put(fx, riser(.9), 19.1, .26)
# 20–22: medio tiempo, 0 %
put(mel, acorde([49, 56, 60, 65, 68], 1.95, 9000, 900, False), 20, .30); [put(sub, b808(25 + 12, .45), 20 + x, .5) for x in (0, .75)]
for t in (20, 20.75): put(bat, bombo(), t, 1); bombos.append(t)
[put(bat, caja(), 20 + x, .55) for x in (.375, 1.0, 1.375)]; put(fx, riser(.95), 21.03, .32)
for k in range(12): put(bat, hat(.03), 20.5 + k * .125, .14 + .01 * k, .3 * (-1) ** k)
# 22–28: último drop y cierre
ritmo(22, 28); gancho(22, 28, 1.05); ritmo(28, 29, hats=False)
r = acorde([53, 56, 60, 63, 67, 72], 1.9, 400, 9000); put(mel, r, 28, .42); put(sub, bajo(29, 1.2) * np.exp(-T(1.2) * 1.5), 28, .5); put(mel, acorde([53, 60, 67, 72, 75], 1.4, 300, 9000), 29, .42); put(fx, golpe(), 29, .42)
# impactos en los giros del guion y barridos en las transiciones
for t in (4, 15, 20, 22, 25): put(fx, golpe(), t, .60)
for t in (2, 4, 6, 7.5, 9, 10, 11.5, 12.5, 13.5, 15, 17, 20, 22, 25): put(fx, fuera(), t - .20, .20, .0)
for t in (4.35, 4.42, 4.49, 7.85, 7.92, 9.3, 9.37, 13.55, 13.62, 13.69, 13.76, 13.83, 13.9, 15.7, 15.8, 26): put(fx, click(2500), t, .13)

# bombeo (sidechain), reverberación y eco
duck = np.ones(L); t = T(.40); c = 1 - .50 * np.exp(-t * 13) * np.minimum(1, (.40 - t) / .05)
for k in bombos: i = int(k * SR); duck[i:i + len(c)] = np.minimum(duck[i:i + len(c)], c)
mel *= duck[:, None]; sub *= (duck ** 1.4)[:, None]
n = T(1.3); ir = np.stack([filt(rng.normal(size=len(n)), [350, 7000], "band") * np.exp(-n * 5.5) for _ in range(2)], 1); ir /= np.sqrt((ir ** 2).sum(0))
rev = np.stack([fftconvolve((mel + .5 * fx)[:, c], ir[:, c])[:L] for c in (0, 1)], 1); eco = np.zeros((L, 2)); q = int(.375 * SR); eco[q:] = mel[:-q, ::-1] * .12
mel = np.stack([filt(mel[:, c], 130, "high") for c in (0, 1)], 1)
sub = np.repeat(filt(sub.mean(1), 32, "high")[:, None], 2, 1)
x = bat * .86 + mel + sub * .92 + fx + rev * .11 * duck[:, None] + eco * duck[:, None]
x = x[:SR * DUR]; x = np.tanh(x * 1.25 / np.percentile(abs(x), 99.7)) ; x[-int(.45 * SR):] *= np.linspace(1, 0, int(.45 * SR))[:, None] ** 1.5; x *= .84 / abs(x).max()
with wave.open(sys.argv[1], "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
