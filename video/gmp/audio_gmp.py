"""Música original del anuncio de GMP: mismo dembow e instrumentos que ../financiamiento/audio.py, con otros acordes, otro gancho y 24 s.  Uso: audio_gmp.py salida.wav"""
import sys
from pathlib import Path
sys.argv = [sys.argv[0], sys.argv[1], "fiesta"]
src = (Path(__file__).parent.parent / "financiamiento/audio.py").read_text(); i, j = src.index("# 0–4 s:"), src.index("# ---- Mezcla ----")
exec(compile(src[:i].replace("DUR, B = 48000, 30, .5", "DUR, B = 48000, 24, .5"), "base", "exec"))
# Re menor: Dm – Bb – C – A
ACO = [(26, [57, 62, 65]), (34, [58, 62, 65]), (24, [55, 60, 64]), (33, [57, 61, 64])]
GANCHO = [((0, 69), (2, 74), (3, 77), (6, 76), (8, 74), (11, 69), (14, 72)), ((0, 70), (2, 74), (3, 77), (6, 79), (8, 77), (11, 74)),
          ((0, 67), (2, 72), (3, 76), (6, 74), (8, 72), (11, 76), (14, 79)), ((0, 81), (3, 79), (6, 76), (8, 73), (10, 76), (11, 69))]
ALTO = lambda k: [m + 12 for m in ACO[k][1]]
golpetazo(0, ALTO(0), .9); ritmo(0, 2.75, False); [toca("piano", 1, [m + 12 for m in ACO[int(t // 2)][1]], t, .12, 92) for t in (0, .375, .75, 1.0, 1.375, 1.75, 2.0, 2.375)]     # 0–3: el tanque
put(fx, riser(1.4), 1.6, .24); redoble(2, 2.9, 14); eh(2.5, 57, .2); eh(2.75, 57, .2)
ritmo(3, 5.75); tema(3, 5.75); golpetazo(3, ALTO(1), .3); redoble(5.5, 5.95, 7)          # 3–6: el tótem se enciende
for k, t in enumerate((3.13, 3.2, 3.33)): put(fx, click(900 + 500 * k), t, .2)
ritmo(6, 6.99); tema(6, 6.99, .9, False); put(fx, click(1500), 7.0, .5); golpetazo(7.25, ALTO(3), .35)          # 6–9: toque en «saltar», corte y rompe
eh(7.25, 57, .4, 1.3); put(fx, fuera(.5), 7.45, .3); ritmo(7.5, 8.75); tema(7.5, 8.75); redoble(8.5, 8.95, 7)
ritmo(9, 14.75); tema(9, 14.75); put(fx, riser(.9), 9.2, .16); put(fx, fuera(.6), 9.95, .34)          # 9–15: día/noche y público
for k in range(18): put(fx, click(1300 + 60 * k), 9.2 + .055 * k, .10)
for k in range(4): toca("pagos", 9, 81 + (0, 3, 5, 10)[k], 12.3 + .25 * k, .3, 104)
put(fx, riser(1.2), 13.75, .24); redoble(14, 14.9, 14)
ritmo(15, 17.5); tema(15, 17.5, 1.05); [put(fx, click(800 + 250 * k), 15.1 + .2 * k, .22) for k in range(5)]; put(fx, riser(1.0), 16.95, .26); redoble(17, 17.9, 14)
golpetazo(18, ALTO(1), .9); [put(bat, bombo(), 18 + x, .95) for x in (0, .75)]; bombos += [18, 18.75]; redoble(18.5, 18.95, 7)      # 18–24: logo y cierre
ritmo(19, 22); tema(19, 22, 1.05); ritmo(22, 23, False); [eh(22 + x, 57, .2) for x in (.25, .5, .75)]
golpetazo(22, ALTO(0), .3); golpetazo(23, ALTO(0), .8); put(sub, b808(ACO[0][0], .9), 23, .6); eh(23, 57, .4, 1.3)
for t in (3, 9, 15, 18): put(fx, golpe(), t, .5); perc(49, t, 100, "plato")
for t in (3, 6, 9, 12, 15, 18): put(fx, fuera(), t - .20, .20)
exec(compile(src[j:], "mezcla", "exec"))
