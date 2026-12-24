"""Prepara los diseños originales de los clientes a partir de las fotos reales.  clientes.py CARPETA_FOTOS  →  assets/clientes/"""
import sys, cv2, numpy as np
from pathlib import Path
A = Path(__file__).parent / "assets/clientes"
FOTO = {"cargex": 7, "lendian": 8, "sunrise": 9, "unitedmobile": 10, "jjms": 12, "imagine": 13}          # fotos tal cual, con su anuncio en la pantalla
QUAD = {"wendys": (14, (190, 76), (673, 123), (673, 934), (190, 942)), "um-credito": (11, (230, 262), (512, 313), (510, 906), (217, 914)), "lendian": (8, (231, 238), (633, 231), (624, 936), (253, 938)),
        "sunrise": (9, (277, 424), (577, 423), (572, 977), (273, 972)), "jjms": (12, (267, 276), (630, 246), (630, 909), (288, 906)), "imagine": (13, (312, 249), (648, 296), (648, 917), (328, 956))}
LOGO = {"wendys": (870, 272, 1125, 500), "gor": (850, 568, 1140, 735), "vistacana": (835, 800, 1160, 980)}          # x0, y0, x1, y1 en la imagen 14 (sobre negro)
def fino(a, k=.6, s=1.6): return cv2.addWeighted(a, 1 + k, cv2.GaussianBlur(a, (0, 0), s), -k, 0)
if __name__ == "__main__":
    D = Path(sys.argv[1]); A.mkdir(parents=True, exist_ok=True); im = {k: cv2.imread(str(D / f"{k}.jpg")) for k in range(7, 15)}; J = [cv2.IMWRITE_JPEG_QUALITY, 93]
    for n, k in FOTO.items(): cv2.imwrite(str(A / f"foto-{n}.jpg"), im[k], J)
    for n, (k, *q) in QUAD.items(): m = cv2.getPerspectiveTransform(np.float32(q), np.float32([[0, 0], [1080, 0], [1080, 1920], [0, 1920]])); cv2.imwrite(str(A / f"arte-{n}.jpg"), fino(cv2.warpPerspective(im[k], m, (1080, 1920), flags=cv2.INTER_LANCZOS4)), J)
    for n, (x0, y0, x1, y1) in LOGO.items():
        a = fino(cv2.resize(im[14][y0:y1, x0:x1], None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC), .5, 2).astype("f4"); al = np.clip((a.max(2) - 34) / 50, 0, 1); cv2.imwrite(str(A / f"logo-{n}.png"), np.dstack([a, al * 255]).astype("u1"))
    u = im[11]; cv2.imwrite(str(A / "logo-united-petroleum.png"), fino(cv2.resize(u[325:428, 885:1195], None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC), .5, 2)); cv2.imwrite(str(A / "trama-united-petroleum.png"), cv2.resize(u[432:528, 884:1196], None, fx=3.5, fy=3.5, interpolation=cv2.INTER_CUBIC))
