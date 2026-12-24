"""Pantallas GMP en la isla de una estación de combustible, en 3D (Blender/Cycles), siguiendo las fotos de assets/.  python totem3d.py heroe|fila TEXTURAS SALIDA INI FIN [--paso 1 --res 60 --spp 16]   1 unidad = 1 m"""
import argparse, math
from pathlib import Path
import bpy
ap = argparse.ArgumentParser(); [ap.add_argument(n) for n in ("escena", "tex", "out")]; ap.add_argument("ini", type=int); ap.add_argument("fin", type=int)
ap.add_argument("--esquinas", action="store_true"); ap.add_argument("--paso", type=int, default=1); ap.add_argument("--res", type=int, default=60); ap.add_argument("--spp", type=int, default=16); A = ap.parse_args()
TEX = Path(A.tex).resolve(); OUT = Path(A.out).resolve(); OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def lin(c): return tuple(((v / 255) / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in c) + (1,)
def suave(p): p = max(0, min(1, p)); return p * p * (3 - 2 * p)
def sale(p, k=3): return 1 - (1 - max(0, min(1, p))) ** k
def mat(n, c, rug=.4, met=0.0, capa=0.0, emi=0.0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = lin(c); b.inputs["Roughness"].default_value = rug; b.inputs["Metallic"].default_value = met; b.inputs["Coat Weight"].default_value = capa
    if emi: b.inputs["Emission Color"].default_value = lin(c); b.inputs["Emission Strength"].default_value = emi
    return m
def fuerza(m): return m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
def vacio(loc=(0, 0, 0), rz=0): o = bpy.data.objects.new("g", None); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (0, 0, math.radians(rz)); return o
def caja(sx, sy, sz, m, g, loc, b=.012, seg=4):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = (sx, sy, sz); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m)
    if b: d = o.modifiers.new("b", "BEVEL"); d.width = b; d.segments = seg; d.limit_method = "ANGLE"
    for f in o.data.polygons: f.use_smooth = True
    if b: n = o.modifiers.new("n", "WEIGHTED_NORMAL")
    o.location = loc; o.parent = g; return o
def plano(w, h, m, g, loc, rx=90): bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; o.scale = (w, h, 1); o.rotation_euler = (math.radians(rx), 0, 0); o.location = loc; o.parent = g; o.data.materials.append(m); return o
def imagen(ruta, k=1.0, alfa=False):
    m = bpy.data.materials.new("img"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(ruta)); b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Roughness"].default_value = .12
    nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = k
    if alfa: nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    return m, t
NEGRO = mat("negro", (15, 16, 19), .38, .2, .3); BISEL = mat("bisel", (4, 4, 6), .08, 0, 1); AZUL = mat("azul", (10, 44, 176), .24, .1, .8); GRIS = mat("gris", (176, 180, 188), .42, .15, .2); BLANCO = mat("blanco", (226, 230, 236), .35, 0, .3); ACERO = mat("acero", (170, 175, 184), .28, 1)
NEON = mat("neon", (8, 70, 255), .4, 0, 0, 9); FOCO = mat("foco", (255, 248, 236), .4, 0, 0, 22); GOMA = mat("goma", (14, 14, 15), .45); NARANJA = mat("naranja", (255, 84, 14), .45); ROJO = mat("rojo", (214, 22, 30), .4); COLORES = [mat("p" + str(n), c, .3, 0, .5) for n, c in enumerate(((22, 150, 62), (232, 186, 20), (206, 30, 36)))]
def malla(verts, caras, m, g, suaviza=False):
    me = bpy.data.meshes.new("m"); me.from_pydata(verts, [], caras); me.materials.append(m); o = bpy.data.objects.new("m", me); sc.collection.objects.link(o); o.parent = g
    for p in me.polygons: p.use_smooth = suaviza
    return o
def prisma(pts, z0, z1, m, g, b=.02):
    """Contorno (x, y) extruido en z."""
    n = len(pts); o = malla([(x, y, z0) for x, y in pts] + [(x, y, z1) for x, y in pts], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(a, (a + 1) % n, (a + 1) % n + n, a + n) for a in range(n)], m, g)
    if b: d = o.modifiers.new("b", "BEVEL"); d.width = b; d.segments = 3; d.limit_method = "ANGLE"; d.angle_limit = math.radians(50)
    return o
def pastilla(hw, y0, y1): return [(hw * math.cos(a), y1 - hw + hw * math.sin(a)) for a in [math.pi * k / 20 for k in range(21)]] + [(hw * math.cos(a), y0 + hw + hw * math.sin(a)) for a in [math.pi + math.pi * k / 20 for k in range(21)]]
def tubo(pts, r, m, g):
    c = bpy.data.curves.new("t", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 3; c.resolution_u = 10; s = c.splines.new("NURBS"); s.points.add(len(pts) - 1); s.use_endpoint_u = True; s.order_u = 4
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    c.materials.append(m); o = bpy.data.objects.new("t", c); sc.collection.objects.link(o); o.parent = g
def facetas(w, h, m0, g, loc, lado, semilla):
    """Triángulos en tonos de azul que cubren una cara de la columna, como el vinilo real."""
    import random; r = random.Random(semilla); n = max(2, round(h / .42)); q = [[(-w / 2 + (0 if a == 0 else w if a == 2 else w * r.uniform(.3, .7)), h * (k + (r.uniform(-.25, .25) if 0 < k < n and a == 1 else 0)) / n) for a in range(3)] for k in range(n + 1)]
    for k in range(n):
        for a in range(2):
            for t in ((q[k][a], q[k][a + 1], q[k + 1][a]), (q[k][a + 1], q[k + 1][a + 1], q[k + 1][a])):
                o = malla([((u, 0, v) if lado == "f" else (0, u, v)) for u, v in t], [(0, 1, 2)], r.choice(TONOS), g); o.location = loc
TONOS = [mat("az" + str(n), c, .22, 0, .9) for n, c in enumerate(((6, 30, 140), (10, 48, 186), (14, 66, 214), (22, 92, 232), (8, 38, 160), (34, 112, 240)))]
def columna(g, x, y, w, d, z0, z1, sem=1): caja(w, d, z1 - z0, AZUL, g, (x, y, (z0 + z1) / 2), .006); facetas(w, z1 - z0, AZUL, g, (x, y - d / 2 - .002, z0), "f", sem); [facetas(d, z1 - z0, AZUL, g, (x + s * (w / 2 + .002), y, z0), "l", sem + 5 + s) for s in (-1, 1)]
PANT = []
def kiosco(g, tex, k):
    """Pantalla GMP: cuerpo negro de esquinas redondas, pantalla arriba y logo abajo."""
    caja(.98, .26, 2.12, NEGRO, g, (0, 0, 1.25), .035, 5); caja(1.04, .36, .09, NEGRO, g, (0, -.02, .215), .012); caja(.80, .02, 1.40, BISEL, g, (0, -.126, 1.52), .006); m, t = imagen(tex, k); PANT.append(plano(.762, 1.355, m, g, (0, -.1375, 1.52))); l, _ = imagen(TEX / "logo.png", 1.0, True); plano(.70, .245, l, g, (0, -.1315, .60)); return m, t
def dispensador(g, y):
    caja(.86, .92, 1.86, GRIS, g, (0, y, 1.09), .03); caja(.98, 1.04, .13, BLANCO, g, (0, y, 2.06), .02); caja(.80, .80, .05, ACERO, g, (0, y, .19), .01)
    for s in (-1, 1):
        x = s * .435; caja(.03, .74, .78, NEGRO, g, (x, y, 1.42), .012); caja(.012, .34, .20, mat("lcd", (150, 196, 224), .2, 0, 0, 1.2), g, (x + s * .014, y, 1.62), .006); caja(.012, .16, .18, ACERO, g, (x + s * .014, y - .22, 1.33), .006); caja(.02, .74, .62, BLANCO, g, (x, y, .62), .01)
        for a in range(5): malla([(x + s * .0125, y - .34 + .15 * a, .34), (x + s * .0125, y - .20 + .15 * a, .34), (x + s * .0125, y - .28 + .15 * a, .52 + .08 * (a % 3))], [(0, 1, 2)], TONOS[3 + a % 3], g)
        for n in range(3):
            v = y - .30 + .15 * n; X = x + s * .075; caja(.09, .07, .17, COLORES[n], g, (X, v, 1.06), .02); caja(.05, .045, .20, GOMA, g, (X + s * .01, v, .92), .015)
            tubo([(x + s * .03, v, 2.0), (X + s * .05, v, 1.98), (X + s * .07, v - .01, 1.6), (X + s * .09, v - .05, .9), (X + s * .15, v - .13, .36), (X + s * .13, v - .06, .24), (X + s * .07, v + .03, .42), (X + s * .01, v, .72), (X, v, .88)], .017, GOMA, g); [caja(.045, .045, .03, BLANCO, g, (X + s * .068, v - .008, z), .006) for z in (1.74, 1.82)]
def isla(tex, x, y, num, k=1.0, conos=True):
    """Isla completa de la estación: base azul, pantalla GMP en la punta, columna, dispensador, viga y número."""
    g = vacio((x, y, 0)); prisma(pastilla(.68, -.62, 3.3), 0, .17, AZUL, g, .025); mt = kiosco(g, tex, k); columna(g, 0, .42, .60, .44, .17, 5.2, num); dispensador(g, 1.36); columna(g, 0, 2.12, .16, .2, .17, 3.0, num + 9)
    prisma([(-.62, -.35), (0, -.62), (.62, -.35), (.62, 3.1), (-.62, 3.1)], 2.72, 2.90, GRIS, g, .015); caja(.34, .34, 2.6, BLANCO, g, (0, 2.95, 1.45), .1, 6)
    for a in (-.1, 1.3, 2.3): caja(.13, .13, .012, FOCO, g, (0, a, 2.714), 0) if a > 0 else [caja(.1, .1, .012, FOCO, g, (b, a, 2.714), 0) for b in (-.36, .36)]
    caja(.42, .30, .62, AZUL, g, (-.62, 2.95, 2.62), .02); u = bpy.data.curves.new("n", "FONT"); u.body = str(num); u.size = .5; u.align_x = "CENTER"; u.align_y = "CENTER"; u.extrude = .004; u.font = bpy.data.fonts.load(str(Path(__file__).parent / "assets/Poppins-Bold.ttf"), check_existing=True); u.materials.append(mat("num", (240, 246, 255), .4, 0, 0, .8)); o = bpy.data.objects.new("n", u); sc.collection.objects.link(o); o.parent = g; o.location = (-.62, 2.793, 2.62); o.rotation_euler = (math.radians(90), 0, 0)
    if conos:
        for a, b in ((.98, -.10), (.98, .72)): q = vacio((x + a, y + b, 0)); bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=.15, radius2=.025, depth=.66, location=(0, 0, .35)); o = bpy.context.object; o.data.materials.append(NARANJA); o.parent = q; [setattr(p, "use_smooth", True) for p in o.data.polygons]; caja(.36, .36, .035, NARANJA, q, (0, 0, .018), .01)
    return mt
def suelo():
    """Concreto pulido con juntas."""
    m = mat("suelo", (124, 118, 110), .3, 0, .15); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new; c = N("ShaderNodeTexCoord"); L = nt.links.new
    n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = .9; n.inputs["Detail"].default_value = 8; r = N("ShaderNodeMapRange"); r.inputs["From Min"].default_value = .35; r.inputs["From Max"].default_value = .68; r.inputs["To Min"].default_value = .13; r.inputs["To Max"].default_value = .42; L(c.outputs["Object"], n.inputs["Vector"]); L(n.outputs[0], r.inputs["Value"]); L(r.outputs[0], b.inputs["Roughness"])
    k = N("ShaderNodeTexBrick"); k.offset = 0; k.inputs["Scale"].default_value = 1; k.inputs["Brick Width"].default_value = 3.4; k.inputs["Row Height"].default_value = 3.4; k.inputs["Mortar Size"].default_value = .010; k.inputs["Color1"].default_value = lin((128, 122, 113)); k.inputs["Color2"].default_value = lin((116, 111, 104)); k.inputs["Mortar"].default_value = lin((52, 50, 48)); L(c.outputs["Object"], k.inputs["Vector"]); L(k.outputs["Color"], b.inputs["Base Color"])
    f = N("ShaderNodeTexNoise"); f.inputs["Scale"].default_value = 55; L(c.outputs["Object"], f.inputs["Vector"]); u = N("ShaderNodeBump"); u.inputs["Strength"].default_value = .10; L(f.outputs[0], u.inputs["Height"]); L(u.outputs[0], b.inputs["Normal"])
    malla([(-60, -40, 0), (60, -40, 0), (60, 70, 0), (-60, 70, 0)], [(0, 1, 2, 3)], m, vacio())
def luz(loc, mira, e, t, col=(1, 1, 1)):
    from mathutils import Vector
    d = bpy.data.lights.new("l", "AREA"); d.energy = e; d.size = t; d.color = col; o = bpy.data.objects.new("l", d); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return d
def camara(mm): d = bpy.data.cameras.new("c"); d.lens = mm; d.sensor_fit = "VERTICAL"; d.sensor_height = 36; o = bpy.data.objects.new("c", d); sc.collection.objects.link(o); sc.camera = o; return o
def apunta(o, p, q, f=None, n=2.0):
    from mathutils import Vector
    o.location = p; v = Vector(q) - Vector(p); o.rotation_euler = v.to_track_quat("-Z", "Y").to_euler(); o.data.dof.use_dof = True; o.data.dof.aperture_fstop = n; o.data.dof.focus_distance = (Vector(f or q) - Vector(p)).length
def ambiente():
    """Techo blanco de tablillas con borde de luz azul, y de fondo las palmeras y el edificio de la foto de la estación."""
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = lin((9, 13, 26)); w.node_tree.nodes["Background"].inputs[1].default_value = .5; suelo(); g = vacio()
    m = mat("techo", (222, 220, 214), .5); nt = m.node_tree; c = nt.nodes.new("ShaderNodeTexCoord"); v = nt.nodes.new("ShaderNodeTexWave"); v.bands_direction = "X"; v.wave_profile = "SAW"; v.inputs["Scale"].default_value = .55; r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = lin((120, 118, 114)); r.color_ramp.elements[1].position = .07; r.color_ramp.elements[1].color = lin((224, 222, 216)); nt.links.new(c.outputs["Object"], v.inputs["Vector"]); nt.links.new(v.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    prisma([(-16, -9), (4.6, -9), (4.6, 13), (-16, 13)], 5.2, 5.75, m, g, 0); caja(.05, 22, .09, NEON, g, (4.64, 2, 5.26), 0); caja(20.6, .05, .09, NEON, g, (-5.7, 13.04, 5.26), 0)
    for x in (-10.5, -6.9, -3.2, -1.7, 1.9):
        for y in (-3.4, .2, 3.9, 7.6, 11): caja(.44, .44, .03, FOCO, g, (x, y, 5.19), .004)
    for x, y, e in ((-1.6, -3.2, 300), (2.0, -1.2, 230), (-5, 3.5, 420), (1.6, 6, 300), (-5, 9.5, 320)): luz((x, y, 5.1), (x, y, 0), e, 1.5, (1, .955, .89))
    luz((3.4, -6, 2.6), (0, 0, 1.3), 90, 2.6, (.70, .82, 1))
    from PIL import Image
    im = Image.open(Path(__file__).parent / "assets/estacion-6.webp").convert("RGB"); D = OUT / "fondo"; D.mkdir(exist_ok=True); p = str(D / f"p{A.escena}.png"); a = im.crop((500, 440, 760, 690)); t = Image.new("RGB", (520, 250)); t.paste(a, (0, 0)); t.paste(a.transpose(0), (260, 0)); t.save(p)
    M, _ = imagen(p, .9)
    for n in range(-3, 4): plano(18.7, 9, M, g, (18.7 * n - 5, 30 + .01 * n, 4.35))
def heroe():
    ambiente(); isla(TEX / "tema1.png", -5.0, 5.2, 1); isla(TEX / "tema2.png", -9.6, 9.8, 4, conos=False); m, t = isla(TEX / "um_0000.png", 0, 0, 2, 0); c = camara(33)
    def f(i):
        q = sale(i / 70, 3); fuerza(m).default_value = 1.05 * (0 if i < 4 else 1 if (i // 2) % 2 == 0 or i > 11 else .25); t.image = bpy.data.images.load(str(TEX / f"um_{min(95, i):04d}.png"), check_existing=True)
        a = math.radians(-52 + 20 * q + 7 * i / 90); d = 4.7 + .5 * q; apunta(c, (d * math.sin(a), -d * math.cos(a), 1.0 + .5 * q), (-.12, .25, 1.52 + .12 * q), (0, -.15, 1.5), 3.2)
    return f
def fila():
    ambiente(); T_ = [isla(TEX / f"tema{n}.png", x, y, k, conos=n < 2)[0] for n, x, y, k in ((0, .9, 0, 2), (1, -3.6, 3.6, 1), (3, -8.1, 7.2, 4), (2, .9, 8.6, 3))]; c = camara(30)
    def f(i):
        for k, m in enumerate(T_): j = i - 3 - 6 * k; fuerza(m).default_value = 0 if j < 0 else 1.05 * (1 if j > 5 or j % 2 == 0 else .3)
        p = suave(i / 89); apunta(c, (-1.3 + 1.0 * p, -6.5 + 1.2 * p, 1.15 + .75 * p), (-.02 + .16 * p, 1.5, 1.86 - .1 * p), (.5, .2, 1.5), 5)
    return f
f = dict(heroe=heroe, fila=fila)[A.escena]()
r = sc.render; r.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.samples = A.spp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .06; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.denoising_prefilter = "FAST"; cy.max_bounces = 4; cy.glossy_bounces = 3; cy.diffuse_bounces = 2; cy.transparent_max_bounces = 6; cy.sample_clamp_indirect = 3; cy.caustics_reflective = cy.caustics_refractive = False
r.use_persistent_data = True; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, A.res; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.compression = 20; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = .25
if A.esquinas:                               # solo guarda dónde cae cada pantalla en cada cuadro, para proyectar contenido nítido en el montaje
    import json; from bpy_extras.object_utils import world_to_camera_view as wc; from mathutils import Vector; R = []
    for i in range(A.ini, A.fin + 1): f(i); bpy.context.view_layer.update(); R.append([[[round(p.x * 1080, 2), round((1 - p.y) * 1920, 2)] for p in (wc(sc, sc.camera, o.matrix_world @ Vector(v)) for v in ((-.5, .5, 0), (.5, .5, 0), (.5, -.5, 0), (-.5, -.5, 0)))] for o in PANT])
    (OUT / f"{A.escena}.json").write_text(json.dumps(R)); raise SystemExit
for i in range(A.ini, A.fin + 1, A.paso):
    d = OUT / f"{A.escena}_{i:04d}.png"
    if d.exists(): continue
    sc.frame_set(i); f(i); r.filepath = str(d); bpy.ops.render.render(write_still=True)
