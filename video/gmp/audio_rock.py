"""Música original tecno rock a 128 bpm para el anuncio de GMP (32 s): bombo tecno, batería de rock, guitarras distorsionadas, bajo y sinte ácido en Mi menor.  Uso: audio_rock.py salida.wav"""
import sys
from pathlib import Path
from scipy.signal import resample_poly
sys.argv = [sys.argv[0], sys.argv[1], "calle"]
src = (Path(__file__).parent.parent / "financiamiento/audio.py").read_text().replace("DUR, B = 48000, 30, .5", "DUR, B = 48000, 32, .5"); assert "48000, 32" in src
exec(compile(src[:src.index("# ---- Coro de calle")], "base", "exec"))
N = 60 / 128; S = N / 4; C = N * 4                                             # negra, semicorchea y compás
CORTES = [0, 1.5, 3, 4.5, 6, 7.5, 12, 13.25, 14.75]                            # compases donde cambia la escena (los clientes van de 7.5 a 12, uno cada negra y media)
RAIZ = (40, 40, 43, 45, 40, 40, 48, 47)                                        # medio compás cada una: Mi Mi Sol La | Mi Mi Do Si
raiz = lambda t: RAIZ[int(t / (C / 2) + 1e-6) % 8]
def kick(): t = T(.30); return np.tanh(3.2 * np.sin(2*np.pi*(48*t + 9*(1 - np.exp(-t*42)))) * np.exp(-t*8.5)) * .9 + .35 * filt(rng.normal(size=len(t)), 3000, "high") * np.exp(-t*300)
def snare(): t = T(.24); n = rng.normal(size=len(t)); return np.tanh(2.2 * (.9 * np.sin(2*np.pi*(190*t + 2.6*(1 - np.exp(-t*55)))) * np.exp(-t*22) + .8 * filt(n, [1200, 9000], "band") * np.exp(-t*17)))
def acido(m, d, f):
    """Sierra con filtro resonante que se abre: el sinte tecno."""
    t = T(d); x = sierra(hz(m), t) + .6 * sierra(hz(m) * 1.005, t, .4); fc = f * (.35 + np.exp(-t * 14)); q = barrido(x, min(9000, fc[0]), min(9000, fc[-1]), n=5); r = filt(x, [f * .5, f * .62], "band", 1) * np.exp(-t * 12)
    return np.tanh(1.6 * (q + 1.4 * r)) * np.minimum(1, t / .002) * np.minimum(1, (d - t) / .012)
def tecno(a, b, sn=True, h=True):
    for k in range(round((b - a) * 16)):
        t = (a + k / 16) * C; s = round(t / S) % 16; c = round(t / S) // 16
        if s % 4 == 0: put(bat, kick(), t, .95); bombos.append(t); perc(36, t, 100, "rock", 16)
        if sn and s in (4, 12): put(bat, snare(), t, .42); perc(38, t, 122, "rock", 16); perc(39, t, 70, "rock", 25)
        if h and s % 4 == 2: put(bat, hat(.09), t, .26); perc(46, t, 92, "rock", 16)
        if h and s % 2: put(bat, hat(.03), t, .10 if s % 4 == 1 else .14)
        if sn and c % 2 and s in (13, 14, 15): perc((48, 45, 41)[s - 13], t, 112, "rock", 16)
def riff(a, b, abierto=True, g=1.0):
    """Quintas con palm mute en semicorcheas y acentos abiertos."""
    for k in range(round((b - a) * 16)):
        t = (a + k / 16) * C; s = round(t / S) % 16; r = raiz(t)
        if abierto and s in (0, 6, 8, 14): d = {0: .62, 6: .2, 8: .62, 14: .2}[s]; toca("guitI", 30, [r, r + 7, r + 12], t, d * N * 1.4, 118 * g); toca("guitD", 29, [r, r + 7, r + 12], t + .008, d * N * 1.4, 116 * g)
        elif s % 2 == 0 or s in (3, 11): toca("guitI", 28, [r, r + 7], t, S * .8, 100 * g); toca("guitD", 28, [r, r + 7], t + .006, S * .8, 98 * g)
def bajeo(a, b, g=1.0):
    for k in range(round((b - a) * 16)):
        t = (a + k / 16) * C; s = round(t / S) % 16
        if s % 4: put(sub, bajo(raiz(t) - 12, S * .92), t, (.30 if s % 4 != 2 else .40) * g)
ACID = (0, 12, 0, 15, 12, 0, 19, 12, 0, 12, 10, 0, 15, 12, 22, 24)
def arpegio(a, b, f0=700, f1=3200, g=1.0):
    n = round((b - a) * 16)
    for k in range(n): t = (a + k / 16) * C; s = round(t / S) % 16; put(mel, acido(raiz(t) + 12 + ACID[s], S * .95, f0 * (f1 / f0) ** (k / n)), t, .085 * g, .35 * np.sin(k * .8))
HIMNO = [((0, 76), (6, 79), (8, 78), (12, 74)), ((0, 76), (6, 79), (8, 83), (12, 81)), ((0, 76), (6, 79), (8, 78), (12, 74)), ((0, 79), (4, 78), (8, 76), (12, 71))]
def himno(a, b, g=1.0):
    for k in range(round((b - a) * 16)):
        t = (a + k / 16) * C; s = round(t / S) % 16; c = round(t / S) // 16 % 4
        for p, m in HIMNO[c]:
            if p == s: put(mel, acorde([m - 12, m], N * 1.35, 900, 7500), t, .20 * g); toca("solo", 81, m, t, N * .95, 92 * g)
def impacto(t, g=.55): put(fx, golpe(), t, g); perc(49, t, 116, "plato", 16); perc(57, t, 90, "plato", 16); r = raiz(t); toca("guitI", 30, [r, r + 7, r + 12], t, N * 1.5, 124); toca("guitD", 30, [r, r + 7, r + 12], t + .009, N * 1.5, 122)
def redoble(a, b, n):
    for k in range(n): u = (k / n) ** .8; perc(38, (a + (b - a) * u) * C, 52 + 72 * k / n, "rock", 16)
bombos = []
# 0: el tanque — guitarra y bombo solos
impacto(0); tecno(0, 1.25, False, False); riff(0, 1.25, False); arpegio(.5, 1.5, 350, 2200, .8); put(fx, riser(1.5), 1.3 * C - 1.1, .24); redoble(1, 1.47, 14)
# 1.5 y 3: entra la banda
tecno(1.5, 4.25); riff(1.5, 4.25); bajeo(1.5, 4.25); arpegio(1.5, 4.25, 900, 2600, .7); redoble(4.25, 4.48, 7); put(fx, click(1500), 3 * C + 1.0, .4)
# 4.5: 24 horas — respiro electrónico; 6: el público
tecno(4.5, 7.2); arpegio(4.5, 6, 600, 4200, 1.2); bajeo(4.5, 7.2); riff(5.5, 7.2); [put(fx, click(1200 + 45 * k), 4.5 * C + .2 + .042 * k, .09) for k in range(24)]; put(fx, riser(1.3), 7.5 * C - 1.35, .26); redoble(7, 7.47, 14)
# 7.5: clientes — estribillo completo
tecno(7.5, 11.75); riff(7.5, 11.75, True, 1.02); bajeo(7.5, 11.75, 1.05); himno(7.5, 11.75); arpegio(7.5, 11.75, 1200, 3600, .55); redoble(11.7, 11.97, 8)
for k in range(12): t = (7.5 + k * .375) * C; put(fx, golpe(), t, .30); put(fx, fuera(.3), t - .13, .22)
for k in range(4): put(fx, golpe(), (1.5 + k * .375) * C, .28)                  # tipos de negocio
# 12: las estaciones; 13.25: tres pasos, un golpe por paso; 14.75: cierre
tecno(12, 13); riff(12, 13); bajeo(12, 13); himno(12, 13); redoble(13, 13.22, 6)
tecno(13.25, 14.5); bajeo(13.25, 14.5); arpegio(13.25, 14.75, 700, 4400, 1.1); riff(14, 14.5); [(put(fx, golpe(), (13.5 + k * .25) * C, .34), put(fx, click(1300 + 200 * k), (13.5 + k * .25) * C, .4)) for k in range(3)]; redoble(14.4, 14.72, 12); put(fx, riser(1), 14.75 * C - 1.05, .24)
tecno(14.75, 16); riff(14.75, 16); bajeo(14.75, 16); himno(14.75, 16, 1.05); arpegio(14.75, 16, 1500, 4200, .6); redoble(15.7, 15.97, 9); impacto(16 * C, .7); put(sub, b808(28, 1.4), 16 * C, .6); put(bat, kick(), 16 * C, 1)
for a in CORTES[1:]: impacto(a * C, .42); put(fx, fuera(), a * C - .2, .22)
# ---- Mezcla ----
duck = np.ones(L); t = T(.24); c = 1 - .55 * np.exp(-t * 16) * np.minimum(1, (.24 - t) / .04)
for k in bombos: i = int(k * SR); duck[i:i + len(c)] = np.minimum(duck[i:i + len(c)], c)
D = duck[:, None]; eq = lambda x, f, k: np.stack([filt(x[:, c], f, k) for c in (0, 1)], 1)
def ampli(g):
    """Distorsión con sobremuestreo y altavoz de 4x12."""
    x = nivel(banda(g), .16).mean(1); x = filt(x, 110, "high"); y = resample_poly(np.tanh(resample_poly(x, 4, 1) * 7), 1, 4)[:L]; y = filt(filt(y, 95, "high"), 5200, "low", 4); return y + .55 * filt(y, [1700, 3400], "band", 1) - .25 * filt(y, [380, 620], "band", 1)
gi, gd = ampli("guitI"), ampli("guitD"); guit = np.stack([gi * .92 + gd * .22, gd * .92 + gi * .22], 1)
rms = lambda x: np.sqrt((x[int(15 * SR):int(22 * SR)] ** 2).mean()) + 1e-9; fijo = lambda x, db: x * 10 ** (db / 20) / rms(x)
solo = fijo(mel, -20.5) + fijo(eq(banda("solo"), 300, "high"), -27); n = T(.9); ir = np.stack([filt(rng.normal(size=len(n)), [400, 7500], "band") * np.exp(-n * 7) for _ in range(2)], 1); ir /= np.sqrt((ir ** 2).sum(0))
rock = fijo(banda("rock"), -19.5) + nivel(banda("plato"), .045); rev = np.stack([fftconvolve((solo + rock * .5 + guit * 0)[:, c], ir[:, c])[:L] for c in (0, 1)], 1)
bajos = np.repeat(filt(sub.mean(1), 32, "high")[:, None], 2, 1); guit = fijo(guit, -18.5); bajos = fijo(bajos, -20); bt = fijo(bat, -16)
x = np.tanh((bt + rock) * 1.2) + (guit + solo + rev * .18) * (.45 + .55 * D) + bajos * D + fx * .75
x = x[:SR * DUR]; x = np.tanh(x * 1.25 / np.percentile(abs(x), 99.6)); x[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR))[:, None] ** 1.5; x *= .84 / abs(x).max()
print({k: round(float(20 * np.log10(rms(v))), 1) for k, v in dict(bat=bt, rock=rock, guit=guit, solo=solo, bajos=bajos * D).items()})
with wave.open(sys.argv[1], "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
