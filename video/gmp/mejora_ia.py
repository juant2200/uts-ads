"""Junta la salida 4x de Real-ESRGAN con la foto original y la deja lista para el anuncio.  mejora_ia.py FOTOS X4  →  assets/ia/ , assets/clientes/
La IA corre aparte (pesos oficiales RealESRGAN_x4plus); aquí se mezcla un 15 % de la foto original para que no quede plástica."""
import sys, cv2, numpy as np
from pathlib import Path
from clientes import A, FOTO, QUAD, LOGO
G = Path(__file__).parent; J = [cv2.IMWRITE_JPEG_QUALITY, 92]
def mezcla(orig, x4, f):
    a, b = cv2.imread(str(orig)), cv2.imread(str(x4)); t = (a.shape[1] * f, a.shape[0] * f); return cv2.addWeighted(cv2.resize(b, t, interpolation=cv2.INTER_AREA), .85, cv2.resize(a, t, interpolation=cv2.INTER_LANCZOS4), .15, 0)
if __name__ == "__main__":
    D, X = Path(sys.argv[1]), Path(sys.argv[2]); (G / "assets/ia").mkdir(exist_ok=True)
    for n, k in FOTO.items():
        if (X / f"{k}.png").exists(): cv2.imwrite(str(G / f"assets/ia/{n}.jpg"), mezcla(D / f"{k}.jpg", X / f"{k}.png", 2), J)
    for k in (4, 6):
        if (X / f"e{k}.png").exists(): cv2.imwrite(str(G / f"assets/ia/{k}.jpg"), mezcla(G / f"assets/estacion-{k}.webp", X / f"e{k}.png", 2), J)
    for n, (k, *q) in QUAD.items():
        if (X / f"{k}.png").exists(): m = cv2.getPerspectiveTransform(np.float32(q) * 4, np.float32([[0, 0], [1080, 0], [1080, 1920], [0, 1920]])); cv2.imwrite(str(A / f"arte-{n}.jpg"), cv2.warpPerspective(cv2.imread(str(X / f"{k}.png")), m, (1080, 1920), flags=cv2.INTER_AREA), J)
    if (X / "14.png").exists():
        im = cv2.imread(str(X / "14.png"))
        for n, (x0, y0, x1, y1) in LOGO.items(): a = im[y0 * 4:y1 * 4, x0 * 4:x1 * 4].astype("f4"); al = np.clip((a.max(2) - 34) / 50, 0, 1); cv2.imwrite(str(A / f"logo-{n}.png"), np.dstack([a, al * 255]).astype("u1"))
    if (X / "11.png").exists(): u = cv2.imread(str(X / "11.png")); cv2.imwrite(str(A / "logo-united-petroleum.png"), u[325 * 4:428 * 4, 885 * 4:1195 * 4]); cv2.imwrite(str(A / "trama-united-petroleum.png"), u[432 * 4:528 * 4, 884 * 4:1196 * 4])
