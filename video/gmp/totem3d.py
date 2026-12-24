"""Tótems GMP en 3D (Blender/Cycles).  python totem3d.py heroe|fila TEXTURAS SALIDA INI FIN [--paso 1 --res 60 --spp 16]   1 unidad = 1 m"""
import argparse, math
from pathlib import Path
import bpy
ap = argparse.ArgumentParser(); [ap.add_argument(n) for n in ("escena", "tex", "out")]; ap.add_argument("ini", type=int); ap.add_argument("fin", type=int)
ap.add_argument("--paso", type=int, default=1); ap.add_argument("--res", type=int, default=60); ap.add_argument("--spp", type=int, default=16); A = ap.parse_args()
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
NEGRO = mat("negro", (12, 13, 16), .30, .55, .5); BISEL = mat("bisel", (4, 4, 6), .08, 0, 1); AZUL = mat("azul", (8, 48, 190), .22, .2, .8); ACERO = mat("acero", (190, 194, 202), .22, 1); NEON = mat("neon", (8, 70, 255), .4, 0, 0, 6.5); CALIDA = mat("calida", (255, 214, 160), .4, 0, 0, 9); BLANCA = mat("blanca", (235, 242, 255), .4, 0, 0, 16)
def totem(tex, loc=(0, 0, 0), rz=0, k=1.6):
    """Kiosco negro con pantalla vertical, logo abajo y base con luz, como los de las estaciones."""
    g = vacio(loc, rz); caja(1.0, .30, 2.34, NEGRO, g, (0, 0, 1.31), .022); caja(1.42, .72, .10, AZUL, g, (0, 0, .05), .04); caja(1.432, .732, .016, NEON, g, (0, 0, .092), .004); caja(1.40, .70, .03, NEGRO, g, (0, 0, .110), .01); caja(1.10, .38, .07, NEGRO, g, (0, 0, .145), .012)
    caja(.83, .02, 1.45, BISEL, g, (0, -.148, 1.66), .006); m, t = imagen(tex, k); plano(.765, 1.36, m, g, (0, -.1595, 1.66)); l, _ = imagen(TEX / "logo.png", 1.5, True); plano(.66, .231, l, g, (0, -.1515, .56))
    for s in (-1, 1): caja(.010, .012, 2.10, NEON, g, (s * .503, -.10, 1.33), .003)
    return g, m, t
def columna(x, y):
    g = vacio((x, y, 0)); caja(.62, .5, 5.2, AZUL, g, (0, 0, 2.6), .01); import random; r = random.Random(4)
    for n in range(26):                      # facetas azules de la columna
        me = bpy.data.meshes.new("f"); u = r.uniform(-.31, .1); z = r.uniform(.2, 4.9); w = r.uniform(.12, .31); h = r.uniform(.2, .55); me.from_pydata([(u, 0, z), (min(.31, u + w), 0, z + h * r.random()), (u + w * r.random(), 0, z + h)], [], [(0, 1, 2)]); me.materials.append(mat("fa", (r.randint(10, 40), r.randint(70, 150), r.randint(215, 255)), .25, .1, .6)); o = bpy.data.objects.new("f", me); sc.collection.objects.link(o); o.parent = g; o.location = (0, -.2515 - n * .0002, 0)
    return g
def suelo():
    m = mat("suelo", (26, 28, 34), .2, 0, .4); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.6; n.inputs["Detail"].default_value = 6; c = nt.nodes.new("ShaderNodeTexCoord"); r = nt.nodes.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = .35; r.inputs["From Max"].default_value = .68; r.inputs["To Min"].default_value = .06; r.inputs["To Max"].default_value = .42
    nt.links.new(c.outputs["Object"], n.inputs["Vector"]); nt.links.new(n.outputs[0], r.inputs["Value"]); nt.links.new(r.outputs[0], b.inputs["Roughness"]); f = nt.nodes.new("ShaderNodeTexNoise"); f.inputs["Scale"].default_value = 45; nt.links.new(c.outputs["Object"], f.inputs["Vector"]); u = nt.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = .06; nt.links.new(f.outputs[0], u.inputs["Height"]); nt.links.new(u.outputs[0], b.inputs["Normal"])
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; o.data.transform(__import__("mathutils").Matrix.Scale(80, 4)); o.data.materials.append(m)
def luz(loc, mira, e, t, col=(1, 1, 1)):
    from mathutils import Vector
    d = bpy.data.lights.new("l", "AREA"); d.energy = e; d.size = t; d.color = col; o = bpy.data.objects.new("l", d); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return d
def camara(mm): d = bpy.data.cameras.new("c"); d.lens = mm; d.sensor_fit = "VERTICAL"; d.sensor_height = 36; o = bpy.data.objects.new("c", d); sc.collection.objects.link(o); sc.camera = o; return o
def apunta(o, p, q, f=None, n=2.0):
    from mathutils import Vector
    o.location = p; v = Vector(q) - Vector(p); o.rotation_euler = v.to_track_quat("-Z", "Y").to_euler(); o.data.dof.use_dof = True; o.data.dof.aperture_fstop = n; o.data.dof.focus_distance = (Vector(f or q) - Vector(p)).length
def ambiente():
    import random; r = random.Random(2); w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = lin((10, 16, 34)); w.node_tree.nodes["Background"].inputs[1].default_value = .35; suelo()
    T = mat("techo", (150, 154, 162), .6); g = vacio(); caja(16, 11, .3, T, g, (0, 7.5, 5.35), .02)
    for x in (-8, 8): caja(.05, 11, .07, NEON, g, (x, 7.5, 5.16), .01)
    caja(16, .05, .07, NEON, g, (0, 1.98, 5.24), .01)
    for x in (-5, -1.7, 1.7, 5):
        for y in (4, 8): caja(.55, .3, .02, BLANCA, g, (x, y, 5.19), .004)
    for n in range(46): x, y, z = r.uniform(-26, 26), r.uniform(22, 44), r.uniform(.6, 6.5); caja(.22, .05, .22, (CALIDA, CALIDA, NEON, BLANCA)[n % 4], g, (x, y, z), 0)
    luz((-3.4, -4.2, 4.4), (0, 0, 1.2), 210, 2.2, (.75, .86, 1)); luz((4.4, -1.5, 3.2), (0, 0, 1.2), 160, 1.4, (.35, .55, 1)); luz((0, 3.2, 4.9), (0, 0, 1), 260, 3, (1, .93, .84))
def heroe():
    ambiente(); columna(0, 1.0); columna(-4.4, 6.5); columna(4.2, 9); totem(TEX / "tema1.png", (-4.4, 5.4, 0), 8, 1.3); totem(TEX / "tema2.png", (4.2, 7.9, 0), -8, 1.3); g, m, t = totem(TEX / "um_0000.png", k=0); c = camara(40)
    def f(i):
        q = sale(i / 62, 3); e = 0 if i < 4 else (1.0 if (i // 2) % 2 == 0 or i > 11 else .25); fuerza(m).default_value = 1.35 * e; t.image = bpy.data.images.load(str(TEX / f"um_{min(95, i):04d}.png"), check_existing=True)
        a = math.radians(-46 * (1 - q) + 9 - 7 * i / 90); d = 4.1 + 1.55 * q; apunta(c, (d * math.sin(a), -d * math.cos(a), .42 + .72 * q), (0, 0, 1.36 + .22 * q), (0, -.15, 1.5), 2.4)
    return f
def fila():
    ambiente(); T_ = []
    for k in range(5): x, y = -1.25 + .0 * k, 0; T_.append(totem(TEX / f"tema{(k + 1) % 4 if k else 0}.png", (-.95 + 1.02 * k, 2.35 * k, 0), 14, 1.35)); columna(-.95 + 1.02 * k + .15, 2.35 * k + .95) if k in (0, 2, 4) else None
    c = camara(38)
    def f(i):
        for k, (_, m, _t) in enumerate(T_): j = i - 3 - 6 * k; fuerza(m).default_value = 0 if j < 0 else 1.35 * (1 if j > 5 or j % 2 == 0 else .3)
        p = suave(i / 89); apunta(c, (-2.0 + .75 * p, -5.5 + .75 * p, 1.0 + .5 * p), (.02 + .05 * p, 1.4, 1.72), (-.5 + 1.2 * p, .4 + 1.6 * p, 1.6), 3.2)
    return f
f = dict(heroe=heroe, fila=fila)[A.escena]()
r = sc.render; r.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.samples = A.spp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .06; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.denoising_prefilter = "FAST"; cy.max_bounces = 4; cy.glossy_bounces = 3; cy.diffuse_bounces = 2; cy.transparent_max_bounces = 6; cy.sample_clamp_indirect = 3; cy.caustics_reflective = cy.caustics_refractive = False
r.use_persistent_data = True; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, A.res; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.compression = 20; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = .35
for i in range(A.ini, A.fin + 1, A.paso):
    d = OUT / f"{A.escena}_{i:04d}.png"
    if d.exists(): continue
    sc.frame_set(i); f(i); r.filepath = str(d); bpy.ops.render.render(write_still=True)
