"""Prepara las escenas hechas con IA (tótem con pantalla en blanco) para el anuncio: pantalla a 9:16, techo extendido y logo de GMP.  escenas_ia.py CARPETA_PNG  →  assets/escenas/"""
from anuncio_gmp import *
ALTO = 560          # px que se añaden arriba para el titular
# esquinas de la pantalla generada (TL TR BR BL) y alto que se deja para que los anuncios no se estiren
ESC = {"noche": ([(443, 611), (825, 647), (825, 1484), (442, 1491)], .845), "dia": ([(511, 526), (1021, 565), (1019, 1595), (504, 1600)], .895)}
def corta(q, k): (a, b_, c, d) = [np.array(p, float) for p in q]; return [a, b_, b_ + (c - b_) * k, a + (d - a) * k]
def prepara(n, D):
    a = cv2.imread(str(Path(D) / f"{n}.png")); q, k = ESC[n]; v = corta(q, k); h, w = a.shape[:2]
    def masc(p, r): m = np.zeros((h, w), "u1"); cv2.fillPoly(m, [np.int32(np.round(p))], 255, cv2.LINE_AA); return (cv2.GaussianBlur(m, (0, 0), r).astype("f4") / 255)[..., None] if r else (m.astype("f4") / 255)[..., None]
    yb = int(max(q[2][1], q[3][1])); y0 = int(min(v[2][1], v[3][1])) - 6; tira = yb - y0 + 26; f = a.copy(); f[y0:y0 + tira] = a[yb + 24:yb + 24 + tira]          # el sobrante de abajo se rellena con el panel negro real
    m = masc([(v[3][0] - 16, v[3][1]), (v[2][0] + 16, v[2][1]), (q[2][0] + 16, yb + 16), (q[3][0] - 16, yb + 16)], 2); a = a * (1 - m) + f * m
    e = lambda p, d: [(p[0][0] - d, p[0][1] - d), (p[1][0] + d, p[1][1] - d), (p[2][0] + d, p[2][1] + d), (p[3][0] - d, p[3][1] + d)]; m = masc(e(v, 11), 1); a = a * (1 - m) + np.float32([10, 9, 9]) * m
    a = np.clip(a, 0, 255).astype("u1"); t = cv2.GaussianBlur(a[:ALTO][::-1], (0, 0), 26); r = np.linspace(0, 1, ALTO)[:, None, None]; sup = a[:ALTO][::-1]; a = np.vstack([sup * r ** 3 + t * (1 - r ** 3), a]).astype("u1")
    v = [(x, y + ALTO) for x, y in v]; s = sk.Surface.MakeRaster(sk.ImageInfo.Make(w, h + ALTO, sk.kRGBA_8888_ColorType, sk.kPremul_AlphaType)); c = s.getCanvas(); c.drawImage(sk.Image.fromarray(np.ascontiguousarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGBA)), sk.kRGBA_8888_ColorType), 0, 0)
    M = sk.Matrix(); M.setPolyToPoly([sk.Point(0, 0), sk.Point(W, 0), sk.Point(W, HH), sk.Point(0, HH)], [sk.Point(*p) for p in v]); c.concat(M); cv2.imwrite(str(G / f"assets/escenas/{n}-liso.jpg"), a, [cv2.IMWRITE_JPEG_QUALITY, 94]); logo_gmp(c, 540, 2330, 800, (226, 230, 240), 1)
    o = cv2.cvtColor(s.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType), cv2.COLOR_RGBA2BGR); cv2.imwrite(str(G / f"assets/escenas/{n}.jpg"), o, [cv2.IMWRITE_JPEG_QUALITY, 94]); print(n, o.shape, [(round(float(x) / 2, 1), round(float(y) / 2, 1)) for x, y in v]); return v
def limpia():
    """Diseños sacados de fotos de pantallas: se quitan reflejos y velos grises para que se vean como el arte original."""
    J = [cv2.IMWRITE_JPEG_QUALITY, 94]; C = G / "assets/clientes"
    a = cv2.imread(str(G / "assets/ia/cargex.jpg")).astype("f4"); v = np.float32([(196, 140), (738, 140), (720, 1096), (208, 1096)]) * 2; a = cv2.warpPerspective(a, cv2.getPerspectiveTransform(v, np.float32([[0, 0], [W, 0], [W, HH], [0, HH]])), (W, HH), flags=cv2.INTER_CUBIC); x = a.max(2)
    # Cargex: su pantalla refleja la calle; se conservan solo sus letras, logos y camión sobre su azul oscuro
    f = np.float32([52, 30, 26]) * np.linspace(.75, 1.15, HH)[:, None, None] * np.ones((1, W, 1), "f4"); k = np.clip((x - 150) / 60, 0, 1); k[560:1055] = 0; k[1400:1560] = 0; k[1395:1610] = 0; k[:180] = 0; k[1610:1740, :260] = 0; k[1100:1290, 290:420] = 0; k[1100:1290, 830:1030] = 0; k[1100:1290, 420:830] = np.clip((x[1100:1290, 420:830] - 205) / 30, 0, 1); k[1040:1145, :250] = 0; k[1190:1260, :84] = 0; k[:, :12] = 0; k[:, W - 12:] = 0; k[:40] = 0
    q = np.zeros((HH, W), "u1"); cv2.fillPoly(q, [np.int32([(268, 1068), (1036, 1068), (1036, 1298), (268, 1298)])], 255, cv2.LINE_AA); q = (q / 255.)[..., None]; f = f * (1 - q) + np.float32([168, 62, 34]) * q; o = f * (1 - k[..., None]) + a * k[..., None]
    cv2.rectangle(o, (70, 62), (W - 70, 70), (190, 160, 60), -1); cv2.rectangle(o, (40, 1576), (W - 40, 1582), (30, 140, 240), -1); cv2.imwrite(str(C / "limpio-cargex.jpg"), np.clip(o, 0, 255).astype("u1"), J)
    for n, lo, hi, m in (("imagine", 62, 238, 26), ("lendian", 16, 246, 14)):
        a = cv2.imread(str(G / f"assets/clientes/arte-{n}.jpg")); a = cv2.resize(a[m * 2:HH - m * 2, m:W - m], (W, HH), interpolation=cv2.INTER_CUBIC).astype("f4"); cv2.imwrite(str(C / f"limpio-{n}.jpg"), np.clip((a - lo) * 255 / (hi - lo), 0, 255).astype("u1"), J)
if __name__ == "__main__": [prepara(n, sys.argv[1]) for n in ESC]; limpia()
