"""La foto original de la estación 4 trae el anuncio mal escrito ("FIJA O CON"): se le monta el anuncio correcto de United Mobile, tomado de la foto real 5.
Las letras de GLOBAL MEDIA PARTNERS vuelven a la foto original, porque la IA deforma las más pequeñas.  Correr una vez, después de mejora_ia.py."""
import cv2, numpy as np
from pathlib import Path
A = Path(__file__).parent / "assets"; IA = A / "ia"
o = cv2.imread(str(A / "estacion-4.webp")); a = cv2.imread(str(IA / "4.jpg")).astype(np.float32); f = cv2.imread(str(IA / "unitedmobile.jpg")); H, W = a.shape[:2]
BIEN = np.float32([(586, 596), (1101, 666), (1098, 1632), (573, 1662)]); AQUI = np.float32([(224, 966), (519, 1025), (508, 1575), (200, 1610)])
def pega(a, n, p, r):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(p)], 255, cv2.LINE_AA); m = (cv2.GaussianBlur(m, (0, 0), r).astype(np.float32) / 255)[..., None]; return a * (1 - m) + n.astype(np.float32) * m
s = 3; g = cv2.warpPerspective(f, cv2.getPerspectiveTransform(BIEN, AQUI * s), (W * s, 1700 * s), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); g = cv2.resize(g, (W, 1700), interpolation=cv2.INTER_AREA); g = np.vstack([g, np.zeros((H - 1700, W, 3), np.uint8)])
a = pega(a, g, AQUI, .8); a = pega(a, cv2.resize(o, (W, H), interpolation=cv2.INTER_LANCZOS4), [(188, 1690), (516, 1655), (516, 1740), (188, 1800)], 5)
cv2.imwrite(str(IA / "4.jpg"), np.clip(a, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
