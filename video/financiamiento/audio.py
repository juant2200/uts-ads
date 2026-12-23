"""Música y efectos originales, sintetizados con NumPy. 120 bpm, pulso 3-3-2."""
import sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR, DUR, B = 48000, 30, .5
rng = np.random.default_rng(12)
mus, fx = np.zeros((SR * DUR + SR * 3, 2)), np.zeros((SR * DUR + SR * 3, 2))
T = lambda d: np.arange(int(d * SR)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
filt = lambda x, f, k, o=2: sosfilt(butter(o, f, k, fs=SR, output="sos"), x)
def put(bus, x, t, g=1.0, pan=0.0):
    i = int(t * SR); x = x[:max(0, len(bus) - i)]
    bus[i:i + len(x), 0] += x * g * np.cos((pan + 1) * np.pi / 4)
    bus[i:i + len(x), 1] += x * g * np.sin((pan + 1) * np.pi / 4)
def marimba(m, d=.9):
    t = T(d); f = hz(m)
    x = np.sin(2*np.pi*f*t)*np.exp(-t*5) + .35*np.sin(2*np.pi*3.93*f*t)*np.exp(-t*16) + .12*np.sin(2*np.pi*9.2*f*t)*np.exp(-t*45)
    return x * np.minimum(1, t / .002)
def bass(m, d):
    t = T(d); p = 2*np.pi*hz(m)*t
    return np.tanh(1.5*(np.sin(p) + .3*np.sin(2*p))) * np.minimum(1, t/.006) * np.minimum(1, (d-t)/.04) * np.exp(-t*1.4)
def pad(ms, d):
    t = T(d); x = sum(np.sin(2*np.pi*hz(m)*k*t + m) / k**1.7 for m in ms for k in (1, 1.003, 2, 3))
    return x * np.minimum(1, t/.25) * np.minimum(1, (d-t)/.3) / len(ms)
def kick():
    t = T(.3); return np.sin(2*np.pi*(48*t + 9*(1-np.exp(-t*32)))) * np.exp(-t*13)
def snare():
    t = T(.18); return filt(rng.normal(size=len(t)), [900, 6500], "band")*np.exp(-t*28) + .5*np.sin(2*np.pi*210*t)*np.exp(-t*34)
def guira(d=.05, a=1): 
    t = T(d); return a*filt(rng.normal(size=len(t)), 6000, "high")*np.exp(-t/d*4)*np.minimum(1, t/.004)
def whoosh(d, peak=.6, lo=300, hi=3200):
    t = T(d); u = t/d; n = rng.normal(size=len(t)); e = np.where(u < peak, (u/peak)**2.2, ((1-u)/(1-peak))**1.6)
    return (filt(n, [lo, hi], "band")*(1-u*.5) + .5*filt(n, [hi, hi*2.4], "band")*u) * e
def click(f=1900):
    t = T(.06); return np.sin(2*np.pi*f*t)*np.exp(-t*110) + .4*filt(rng.normal(size=len(t)), 3000, "high")*np.exp(-t*220)
def boom():
    t = T(1.1); return np.sin(2*np.pi*(42*t + 7*(1-np.exp(-t*14))))*np.exp(-t*3.6)

# acordes por compás de 2 s: C  G  Am F | (pausa) F  G  C
prog = [(48,[60,64,67,72]),(43,[59,62,67,71]),(45,[60,64,69,72]),(48,[60,64,67,72]),(45,[60,64,69,72]),(48,[60,64,67,72]),(43,[59,62,67,71]),(45,[60,64,69,72]),(41,[60,65,69,72]),
        (41,[57,60,65,69]),(43,[59,62,67,74]),(41,[60,65,69,72]),(43,[59,62,67,74]),(48,[60,64,67,72]),(48,[60,64,67,72])]
rif = [0,3,6,8,11,14]
for b, (root, ch) in enumerate(prog):
    t0 = b*2; last = b == 14
    put(mus, pad([m for m in ch], 2.3), t0, .10)
    if not last:
        for j, s in enumerate(rif):
            if b == 10 and s > 6: continue
            put(mus, marimba(ch[(j*2+b) % 4] + 12), t0 + s*.125, .20, (-.35, .35)[j % 2])
    if b == 10:
        put(mus, bass(root, .9), t0, .3)
        put(mus, kick(), t0, .5); put(mus, kick(), t0+.5, .5)
    elif not last:
        for s, d in ((0,.36),(3,.36),(6,.24),(8,.36),(11,.36),(14,.24)): put(mus, bass(root, d), t0+s*.125, .30)
        for q in range(4): put(mus, kick(), t0+q*B, .62)
        for s in (3,6,11,14): put(mus, snare(), t0+s*.125, .22, .08)
        for s in range(16): put(mus, guira(.05 if s % 4 else .09), t0+s*.125, .10 if s % 2 else .06, -.25)
for j, m in enumerate((60, 64, 67, 72, 76)): put(mus, marimba(m + 12, 1.8), 28 + j*.0625, .2, (j-2)*.2)
put(mus, bass(36, 1.6), 28, .32); put(mus, kick(), 28, .6)

for t, g in ((0, .4), (1, .4), (2.55, .5), (4, .35), (6, .5), (7.5, .4), (9, .5), (10.5, .4), (12, .35), (13, .35), (14, .35), (15, .6), (20, .6), (22, .4), (25, .5)): put(fx, boom(), t, g)
for t, g in ((.5, .34), (1.5, .34), (5.5, .36), (7, .26), (8.5, .3), (10, .26), (11.5, .3), (14.5, .4), (19.5, .4), (21.5, .34), (24.5, .4)): put(fx, whoosh(.5, .9), t, g)
put(fx, whoosh(.5, .3), 0, .28); put(fx, whoosh(.9, .65, 200, 3000), 2.0, .46); put(fx, whoosh(1.1, .25, 250, 2600), 4.0, .36)
for t in (6.0, 6.06, 6.12, 9.0, 9.06, 10.5, 10.56, 10.62, 12.0, 12.06, 22.0, 22.05, 22.1, 22.16, 22.2, 22.25): put(fx, click(1300 + 900*(t % .5)), t + .2, .16, np.sin(t*40)*.4)   # cada equipo al caer
for j, t in enumerate((12, 13, 14)): put(fx, whoosh(.3, .2, 500, 4200), t, .3, (-.4, .4, 0)[j])
put(fx, click(1300), 15.5, .24); put(fx, whoosh(.6, .4, 250, 2600), 16.15, .34); put(fx, click(1300), 20.5, .24); put(fx, click(1500), 23, .24)
esc = [60,62,64,67,69,72,74,76,79,81,84,86]                 # una nota por cuota
for k, t in enumerate([6.0,6.5,6.875,7.25,7.5,7.75,7.875,8.0,8.125,8.25,8.375,8.5]):
    t += 11
    put(fx, marimba(esc[k] + 12, .7), t, .30, -.5 + k/11); put(fx, whoosh(.22, .3, 900, 5000), t, .14, .3 if k % 2 == 0 else -.3)
put(fx, marimba(84, .8), 26.0, .22, -.2); put(fx, marimba(91, .9), 26.125, .22, .2)

ir = rng.normal(size=(int(.9*SR), 2)) * np.exp(-np.arange(int(.9*SR))/SR*7)[:, None]
ir = np.stack([filt(ir[:, c], [350, 6000], "band") for c in (0, 1)], 1); ir /= np.sqrt((ir**2).sum(0))
dry = mus + fx
mix = dry + .16*np.stack([fftconvolve(dry[:, c], ir[:, c])[:len(dry)] for c in (0, 1)], 1)
mix = np.stack([filt(mix[:, c], 32, "high") for c in (0, 1)], 1)[:SR*DUR]
mix[-int(.5*SR):] *= np.linspace(1, 0, int(.5*SR))[:, None]**1.5
mix = np.tanh(mix * .55 / np.sqrt((mix**2).mean()) * .35)
mix *= .85 / abs(mix).max()
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype("<i2").tobytes())
