"""Una publicación por cliente, con su diseño original en la pantalla de la estación.  artes_clientes.py CARPETA [hoja.png]"""
from artes_gmp import *
import unicodedata, re
def plano_cliente(c, H, n):
    """Foto de la estación con la pantalla entera a la vista; si no cubre el ancho, los lados se completan con la misma foto desenfocada."""
    nom, k, cx, z, y0, d = CLIENTES[n]; a = H > 1500; dib = (lambda c: arte_cliente(c, d)) if d else None; ys = [p[1] for p in FOTOS[k]] if k in FOTOS else [160, 1100] if k == "cargex" else [291, 831]; top = 480 if a else 365
    if not a: z = min(z, (H - 190 - 40 - top) / (max(ys) - min(ys)))
    im = foto(k); w = im.width() / 2; cy = min(ys) + (960 - top) / z; izq, der = 540 - cx * z, 540 + (w - cx) * z
    if izq > 0 or der < W:
        p = sk.Paint(); p.setImageFilter(sk.ImageFilters.Blur(70, 70, sk.TileMode.kClamp)); c.saveLayer(sk.Rect.MakeWH(W, HH), p); estacion(c, k, cx, cy, z * 1.75); c.restore(); c.drawRect(sk.Rect.MakeWH(W, HH), paint((2, 5, 14), .62)); c.saveLayer(sk.Rect.MakeWH(W, HH), None); estacion(c, k, cx, cy, z, dib); f = 90 / W; g0, g1 = max(0, izq) / W, min(W, der) / W
        m = sk.Paint(); m.setBlendMode(sk.BlendMode.kDstIn); m.setShader(sk.GradientShader.MakeLinear([(0, 0), (W, 0)], [sk.Color(0, 0, 0, 0 if izq > 0 else 255), sk.ColorBLACK, sk.ColorBLACK, sk.Color(0, 0, 0, 0 if der < W else 255)], [g0, g0 + f, g1 - f, g1])); c.drawRect(sk.Rect.MakeWH(W, HH), m); c.restore()
    else: estacion(c, k, cx, cy, z, dib)
    y = 320 if a else 230; sombra(c, top - 90, top + 10, 255, True); logo_gmp(c, 540, 140 if a else 92, 250 if a else 210); s = min(100 if a else 84, 100 * 940 / ink(nom.upper(), 100, "ExtraBold").path.computeTightBounds().width()); text(c, "NUESTRO CLIENTE", 540, y - 20, 50 if a else 44, WHITE, 1, "ExtraBold"); text(c, nom.upper(), 540, y + s * .82, s, CEL, 1, "ExtraBold")
def clave(s): return re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", s.lower().replace("'", "")).encode("ascii", "ignore").decode()).strip("-")
if __name__ == "__main__":
    o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); hoja = Image.new("RGB", (10 * 330, 1010))
    for n, x in enumerate(CLIENTES):
        for H, y in ((1350, 0), (1920, 420)): im = arte(lambda c, H: plano_cliente(c, H, n), H); im.save(o / f"gmp-cliente-{clave(x[0])}-1080x{H}.jpg", quality=95, subsampling=0, dpi=(72, 72)); hoja.paste(im.resize((324, H * 324 // 1080)), (n * 330, y))
    if len(sys.argv) > 2: hoja.save(sys.argv[2])
