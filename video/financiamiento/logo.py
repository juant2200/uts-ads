"""Extrae el logo oficial del banner con fondo transparente, sin redibujarlo."""
from pathlib import Path
import cv2, numpy as np
A = Path(__file__).parent / "assets"
im = cv2.imread(str(A / "banner-original.jpg"))[:, :, ::-1]
x0, y0, x1, y1 = 340, 88, 954, 310
K = 3
big = cv2.resize(im[y0:y1, x0:x1], None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC).astype("f4")
bg = np.array([20, 41, 92], "f4")
yy, xx = np.mgrid[0:big.shape[0], 0:big.shape[1]] / K
xx += x0; yy += y0
out = np.zeros(big.shape[:2] + (4,), "f4")
for fg, where in (((0, 139, 207), (yy < 200) & (xx < 839)),
                  ((173, 211, 238), yy >= 200),
                  ((255, 42, 26), (yy < 202) & (xx >= 839))):
    d = np.array(fg, "f4") - bg
    a = np.clip(((big - bg) @ d / (d @ d) - .42) / .3, 0, 1)
    a = cv2.GaussianBlur(a, (0, 0), 1.1)
    a = np.clip((a - .5) * 1.8 + .5, 0, 1) * where
    out[where, :3] = fg
    out[..., 3] = np.maximum(out[..., 3], a * 255)
cv2.imwrite(str(A / "logo.png"), out[:, :, [2, 1, 0, 3]].astype("u1"))
