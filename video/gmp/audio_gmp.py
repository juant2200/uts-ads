"""Música original del anuncio de GMP: mismo dembow e instrumentos que ../financiamiento/audio.py, con otros acordes, otro gancho y otra estructura (34 s).  Uso: audio_gmp.py salida.wav"""
import sys
from pathlib import Path
sys.argv = [sys.argv[0], sys.argv[1], "fiesta"]
src = (Path(__file__).parent.parent / "financiamiento/audio.py").read_text().replace("DUR, B = 48000, 30, .5", "DUR, B = 48000, 34, .5"); assert "48000, 34" in src; i, j = src.index("# 0–4 s:"), src.index("# ---- Mezcla ----")
exec(compile(src[:i], "base", "exec"))
# Re menor: Dm – Bb – C – A
ACO = [(26, [57, 62, 65]), (34, [58, 62, 65]), (24, [55, 60, 64]), (33, [57, 61, 64])]
GANCHO = [((0, 69), (2, 74), (3, 77), (6, 76), (8, 74), (11, 69), (14, 72)), ((0, 70), (2, 74), (3, 77), (6, 79), (8, 77), (11, 74)),
          ((0, 67), (2, 72), (3, 76), (6, 74), (8, 72), (11, 76), (14, 79)), ((0, 81), (3, 79), (6, 76), (8, 73), (10, 76), (11, 69))]
ALTO = lambda k: [m + 12 for m in ACO[k][1]]
golpetazo(0, ALTO(0), .9); ritmo(0, 2.25, False); [toca("piano", 1, [m + 12 for m in ACO[int(t // 2)][1]], t, .12, 92) for t in (0, .375, .75, 1.0, 1.375, 1.75, 2.0)]     # 0: el tanque
put(fx, riser(1.4), 1.1, .24); redoble(1.5, 2.4, 14); eh(2.0, 57, .2); eh(2.25, 57, .2)
ritmo(2.5, 5.25); tema(2.5, 5.25); golpetazo(2.5, ALTO(1), .3); redoble(5, 5.45, 7); [put(fx, click(900 + 500 * k), t, .2) for k, t in enumerate((2.63, 2.7, 2.83))]          # 2.5: la pantalla se enciende
ritmo(5.5, 7.75); tema(5.5, 7.75, 1, False); put(fx, riser(.55), 5.6, .2); put(fx, click(2400), 6.25, .4); eh(6.5, 57, .25); redoble(7.5, 7.95, 7)          # 5.5: aquí está la pantalla
ritmo(8, 8.99); tema(8, 8.99, .9, False); put(fx, click(1500), 9.0, .5); golpetazo(9.25, ALTO(0), .35); eh(9.25, 57, .4, 1.3); put(fx, fuera(.5), 9.45, .3); ritmo(9.5, 10.75); tema(9.5, 10.75); redoble(10.5, 10.95, 7)          # 8: saltar
ritmo(11, 15.25); tema(11, 15.25); put(fx, riser(.9), 11.1, .16); put(fx, fuera(.6), 11.95, .34); [put(fx, click(1300 + 45 * k), 11.2 + .042 * k, .10) for k in range(24)]          # 11: 24 horas y público
[toca("pagos", 9, 81 + (0, 3, 5, 10)[k], 13.8 + .25 * k, .3, 104) for k in range(4)]; put(fx, riser(1.2), 14.75, .24); redoble(15, 15.9, 14)
ritmo(16, 25.5); tema(16, 25.5, 1.05); put(fx, riser(.9), 25.05, .24); redoble(25.25, 25.95, 10)          # 16: un golpe por cliente
for k in range(10): t = 16 + k; put(fx, golpe(), t, .42); put(fx, fuera(), t - .14, .30); toca("pagos", 9, 79 + (0, 3, 5, 7, 10)[k % 5], t + .12, .5, 112)
ritmo(26, 28.5); tema(26, 28.5, 1.05); golpetazo(26, ALTO(3), .3); put(fx, riser(.9), 28.05, .26); redoble(28.25, 28.95, 10)          # 26: las estaciones
golpetazo(29, ALTO(0), .9); [put(bat, bombo(), 29 + x, .95) for x in (0, .75)]; bombos += [29, 29.75]; redoble(29.5, 29.95, 7)          # 29: cierre
ritmo(30, 32); tema(30, 32, 1.05); ritmo(32, 33, False); [eh(32 + x, 57, .2) for x in (.25, .5, .75)]
golpetazo(32, ALTO(0), .3); golpetazo(33, ALTO(0), .8); put(sub, b808(ACO[0][0], .9), 33, .6); eh(33, 57, .4, 1.3)
for t in (2.5, 8, 11, 16, 26, 29): put(fx, golpe(), t, .5); perc(49, t, 100, "plato")
for t in (2.5, 5.5, 8, 11, 13.5, 16, 26, 29): put(fx, fuera(), t - .20, .20)
exec(compile(src[j:], "mezcla", "exec"))
