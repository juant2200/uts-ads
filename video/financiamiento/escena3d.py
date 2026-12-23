"""Escenas 3D en Blender/Cycles.  python escena3d.py ESCENA TEXTURAS SALIDA cuadros... [--res 100] [--spp 48]
Escenas: heroe, frente, cero, equipos.  1 unidad = 10 cm, Z arriba, cámara mirando a +Y."""
import argparse, json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler
H = Path(__file__).resolve().parent
ap = argparse.ArgumentParser(); ap.add_argument("escena"); ap.add_argument("tex"); ap.add_argument("out")
ap.add_argument("cuadros", nargs="+", type=int); ap.add_argument("--res", type=int, default=100); ap.add_argument("--spp", type=int, default=48)
A = ap.parse_args(); TEX, OUT = Path(A.tex).resolve(), Path(A.out).resolve(); OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def link(o, parent=None):
    sc.collection.objects.link(o); o.parent = parent; return o
def lin(c): return tuple(((x / 255) / 12.92 if x / 255 <= .04045 else ((x / 255 + .055) / 1.055) ** 2.4) for x in c) + (1,)

def mat(name, base=(200, 200, 200), rough=.4, metal=0., coat=0., spec=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(base); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat; b.inputs["Specular IOR Level"].default_value = spec
    return m
def pantalla(name, img, k=1.0):
    m = mat(name, (3, 3, 4), .045, 0, 0, .5); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    if img:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(TEX / img)); t.extension = "EXTEND"
        nt.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = k
    return m
def foto(name, file, k=1.0, tint=(255, 255, 255)):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(H / "fotos" / file))
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs[1].default_value = k; o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(t.outputs[0], x.inputs[6]); x.inputs[7].default_value = lin(tint); nt.links.new(x.outputs[2], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0]); return m

def losa(name, w, h, d, r, m, parent=None, bevel=.0, loc=(0, 0, 0)):
    """Rectángulo redondeado extruido, de pie en XZ, frente hacia -Y."""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; sp = cu.splines.new("POLY")
    pts = []
    for cx, cz, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        for i in range(17):
            a = math.radians(a0 + i * 90 / 16); pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    sp.points.add(len(pts) - 1)
    for p, (x, y) in zip(sp.points, pts): p.co = (x, y, 0, 1)
    sp.use_cyclic_u = True; cu.extrude = max(0, d / 2 - bevel); cu.bevel_depth = bevel; cu.bevel_resolution = 6; cu.offset = -bevel
    o = bpy.data.objects.new(name, cu); o.data.materials.append(m); link(o, parent); o.rotation_euler = (math.pi / 2, 0, 0); o.location = loc
    return o
def plano(name, w, h, m, parent=None, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), r=0.0):
    """Plano con UV; con r > 0 lleva esquinas redondeadas."""
    vs = []
    if r:
        for cx, cy, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
            for i in range(13):
                a = math.radians(a0 + i * 7.5); vs.append((cx + r * math.cos(a), cy + r * math.sin(a), 0))
    else: vs = [(-w/2, -h/2, 0), (w/2, -h/2, 0), (w/2, h/2, 0), (-w/2, h/2, 0)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], [list(range(len(vs)))]); uv = me.uv_layers.new()
    for l in me.loops: v = me.vertices[l.vertex_index].co; uv.data[l.index].uv = (v.x / w + .5, v.y / h + .5)
    me.materials.append(m); o = link(bpy.data.objects.new(name, me), parent); o.location = loc; o.rotation_euler = rot; return o
def caja(name, w, d, h, m, parent=None, loc=(0, 0, 0), b=.004):
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * w, v.co.y * d, v.co.z * h))
    bm.to_mesh(me); bm.free(); me.materials.append(m); o = link(bpy.data.objects.new(name, me), parent); o.location = loc
    if b: k = o.modifiers.new("b", "BEVEL"); k.width = b; k.segments = 3
    return o
def vacio(loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    o = link(bpy.data.objects.new("grupo", None), parent); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; return o
def luz(loc, hacia, size, w, color=(255, 255, 255), sy=None):
    l = bpy.data.lights.new("luz", "AREA"); l.energy = w; l.color = lin(color)[:3]; l.shape = "RECTANGLE"; l.size = size; l.size_y = sy or size
    o = link(bpy.data.objects.new("luz", l)); o.location = loc; o.rotation_euler = (Vector(hacia) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
def camara(lens, fstop=None):
    c = bpy.data.cameras.new("cam"); c.lens = lens; c.sensor_fit = "VERTICAL"; c.sensor_height = 36
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop
    o = link(bpy.data.objects.new("cam", c)); sc.camera = o; return o
def mira(cam, loc, a, foco=None):
    cam.location = loc; cam.rotation_euler = (Vector(a) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam.data.dof.focus_distance = (Vector(foco or a) - Vector(loc)).length
def mundo(c, k):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = lin(c); w.node_tree.nodes["Background"].inputs[1].default_value = k

MARCO = mat("aluminio", (54, 66, 92), .24, 1.0); NEGRO = mat("vidrio", (2, 2, 3), .04, 0, 1); ALU = mat("plata", (196, 200, 208), .28, 1.0); TECLA = mat("tecla", (16, 17, 20), .5)

def telefono(tex="telefono.png", k=1.0):
    """7.4 x 16 cm, genérico, borde inferior en z=0."""
    g = vacio(); w, h, d = .74, 1.60, .082; z = h / 2
    losa("cuerpo", w, h, d, .105, MARCO, g, .018, (0, 0, z))
    losa("cristal", w - .022, h - .022, .012, .096, NEGRO, g, .004, (0, -d / 2 + .002, z))
    plano("pantalla", w - .056, (w - .056) * 1600 / 720, pantalla("pant", tex, k), g, (0, -d / 2 - .0050, z), r=.078)
    for y0, l in ((1.12, .2), (.88, .11)): caja("boton", .012, .026, l, MARCO, g, (w / 2 + .003, 0, y0))
    return g
def tableta(k=1.0):
    g = vacio(); w, h, d = 1.66, 2.16, .07; z = h / 2
    losa("cuerpo", w, h, d, .11, ALU, g, .016, (0, 0, z)); losa("cristal", w - .02, h - .02, .01, .1, NEGRO, g, .003, (0, -d / 2 + .002, z))
    plano("pantalla", w - .14, (w - .14) * 4 / 3, pantalla("pt", "tableta.png", k), g, (0, -d / 2 - .0045, z), r=.035); return g
def laptop(k=1.0, ang=18):
    g = vacio(); w, dp = 3.1, 2.15
    b = losa("base", w, dp, .09, .12, ALU, g, .02, (0, 0, .06)); b.rotation_euler = (0, 0, 0)
    for f in range(5):
        for c in range(14): caja("t", .172, .165, .02, TECLA, g, (-w / 2 + .33 + c * .188, .62 - f * .185, .108), .006)
    plano("track", 1.05, .66, mat("tr", (176, 180, 188), .35, .8), g, (0, -.68, .1062), (0, 0, 0), .04)
    t = vacio((0, dp / 2 - .03, .09), (-ang, 0, 0), g)
    losa("tapa", w, 2.05, .05, .11, ALU, t, .014, (0, 0, 1.03)); losa("bisel", w - .03, 2.02, .008, .1, NEGRO, t, .002, (0, -.026, 1.03))
    plano("pantalla", w - .16, (w - .16) * 10 / 16, pantalla("pl", "laptop.png", k), t, (0, -.0315, 1.06), r=.03); return g

def madera(name="madera", a=(30, 17, 10), b=(74, 43, 24), rough=.28):
    m = mat(name, a, rough, 0, .35); nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.55, 7, 1)
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 2.2; n.inputs["Detail"].default_value = 12; n.inputs["Distortion"].default_value = .7
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[1].position = .7
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = lin(a), lin(b)
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .12; bp.inputs["Distance"].default_value = .01
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs["Vector"]); nt.links.new(n.outputs[0], r.inputs[0])
    nt.links.new(r.outputs[0], p.inputs["Base Color"]); nt.links.new(n.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], p.inputs["Normal"]); return m
def piedra(rough=.18, a=(14, 20, 36), b=(26, 36, 60)):
    m = madera("piedra", a, b, rough); [setattr(n.inputs["Scale"], "default_value", (1, 1, 1)) for n in m.node_tree.nodes if n.type == "MAPPING"]; return m
def ease(p): p = max(0, min(1, p)); return 1 - (1 - p) ** 3
def suave(p): p = max(0, min(1, p)); return p * p * (3 - 2 * p)

def heroe():
    plano("mesa", 16, 8, madera(), loc=(0, 1.2, 0), rot=(0, 0, 0))
    plano("fondo", 15, 10, foto("ff", "light_bulb_by_kari_shea.jpg", .85, (255, 238, 225)), loc=(1.2, 8.5, 3.3))
    t = telefono(k=1.15); mundo((40, 60, 110), .18)
    luz((-2.6, -1.6, 2.6), (0, 0, .8), 1.6, 70, (255, 226, 196)); luz((2.7, .9, 1.7), (0, 0, .8), .7, 75, (120, 175, 255), 2.4); luz((0, -3.6, 3.4), (0, 0, .7), 2.4, 28)
    c = camara(62, 2.0)
    def f(i):
        p = i / 119; q = ease(p)
        t.rotation_euler = (math.radians(-3), 0, math.radians(-40 + 30 * q)); t.location = (0, 0, .003)
        mira(c, (.75 - .75 * q, -5.2 + .75 * suave(p), 1.12 - .1 * q), (0, 0, 1.02 + .06 * q), (0, -.05, .9))
    return f
def frente():
    plano("mesa", 16, 8, madera(), loc=(0, 1.2, 0), rot=(0, 0, 0))
    plano("fondo", 15, 10, foto("ff", "light_bulb_by_kari_shea.jpg", .6, (190, 205, 240)), loc=(1.2, 8.5, 3.3))
    t = telefono(None); mundo((40, 60, 110), .2)
    luz((-2.8, -1.2, 2.2), (0, 0, .8), 1.2, 60, (255, 226, 196)); luz((2.7, .9, 1.7), (0, 0, .8), .7, 80, (120, 175, 255), 2.4)
    c = camara(62, 2.0)
    def f(i):
        t.location = (0, 0, .004); mira(c, (0, -5.0, .93), (0, 0, .93), (0, -.05, .9))
        from bpy_extras.object_utils import world_to_camera_view as w2c
        bpy.context.view_layer.update(); s = next(o for o in bpy.data.objects if o.name.startswith("pantalla")); xs = [w2c(sc, c, s.matrix_world @ v.co) for v in s.data.vertices]
        json.dump([min(v.x for v in xs), 1 - max(v.y for v in xs), max(v.x for v in xs), 1 - min(v.y for v in xs)], open(OUT / "pantalla.json", "w"))
    return f
def cero():
    plano("piso", 30, 30, piedra(.13), loc=(0, 4, 0), rot=(0, 0, 0)); mundo((18, 40, 100), .35)
    fnt = bpy.data.fonts.load(str(H / "assets/InterDisplay-Bold.otf")); g = vacio()
    for s, x, m, z in (("0", -.53, mat("blanco", (244, 247, 252), .16, 0, 1), 2.0), ("%", .60, mat("azul", (0, 104, 214), .2, 0, .5), 1.72)):
        cu = bpy.data.curves.new(s, "FONT"); cu.body = s; cu.font = fnt; cu.size = z; cu.extrude = .17; cu.bevel_depth = .032; cu.bevel_resolution = 6; cu.align_x = "CENTER"; cu.resolution_u = 24
        cu.materials.append(m); o = link(bpy.data.objects.new(s, cu), g); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (x, 0, .06)
    luz((-3, -2.4, 3.6), (0, 0, .7), 2, 190); luz((3.4, 1.4, 2.4), (0, 0, .7), 1, 230, (90, 160, 255), 3); plano("ciclo", 40, 24, mat("ciclo", (20, 48, 128), .7), loc=(0, 9, 11)); luz((0, 4.5, 6.5), (0, 9, 2.2), 5, 620, (120, 160, 255), 1.5).visible_glossy = False; luz((0, 4.5, 4.2), (0, 0, .8), 4, 160, (120, 170, 255), 1).visible_glossy = False; luz((0, -4.5, .8), (0, 0, .7), 3, 75)
    c = camara(47, 4)
    def f(i):
        p = i / 80; g.rotation_euler = (0, 0, math.radians(26 * (1 - ease(p * 1.5)) - 5 * p)); mira(c, (0, -6.4 + .5 * p, 1.25), (0, 0, .42), (0, -.2, .7))
    return f
def equipos():
    plano("mesa", 24, 16, piedra(.3, (196, 190, 180), (228, 223, 214)), loc=(0, -1.6, 0), rot=(0, 0, 0))
    plano("fondo", 26, 14.6, foto("ff", "playa_desenfocada.jpg", 1.15), loc=(3.2, 11, 3.6)); mundo((150, 190, 235), .55)
    l = laptop(1.25); l.location = (.18, .9, 0); l.rotation_euler = (0, 0, math.radians(-5))
    b = tableta(1.2); b.scale = (.72,) * 3; b.rotation_euler = (math.radians(-9), 0, math.radians(16)); b.location = (-1.0, -.95, .006)
    t = telefono(k=1.2); t.rotation_euler = (math.radians(-6), 0, math.radians(-15)); t.location = (1.02, -1.25, .005)
    luz((-4, -3, 4.6), (0, 0, .6), 1.6, 330, (255, 240, 218)); luz((4, -1, 3), (0, 0, .6), 2, 90, (190, 220, 255))
    c = camara(45, 3.2)
    def f(i):
        p = suave(i / 98); mira(c, (-1.0 + 1.6 * p, -9.3 + .6 * p, 2.35), (0, 0, 1.12), (0, -1.0, .9))
    return f

# ---- Estilo minimalista: fondo transparente, tiras de luz, macros y giro -------------------
ANIM = []
TITANIO = mat("titanio", (92, 108, 138), .22, 1.0); ESPALDA = mat("espalda", (22, 40, 78), .34, .55, .25)
def telefono_pro(tex="telefono.png", k=1.1, esp=None, met=None):
    """Teléfono genérico con espalda y módulo de cámaras. Centro en el origen."""
    g = vacio(); w, h, d = .74, 1.60, .080
    losa("cuerpo", w, h, d, .105, met or TITANIO, g, .016); losa("cristal", w - .020, h - .020, .012, .097, NEGRO, g, .004, (0, -d / 2 + .002, 0))
    losa("espalda", w - .020, h - .020, .012, .097, esp or ESPALDA, g, .004, (0, d / 2 - .002, 0))
    plano("pantalla", w - .050, (w - .050) * 1600 / 720, pantalla("pant", tex, k), g, (0, -d / 2 - .0050, 0), r=.078)
    for z0, l in ((.33, .2), (.10, .11)): losa("boton", .02, l, .03, .009, met or TITANIO, g, .004, (w / 2 + .001, 0, z0))
    losa("modulo", .60, .22, .05, .11, met or TITANIO, g, .012, (0, d / 2 + .012, .56)); losa("tapa", .575, .195, .01, .097, NEGRO, g, .003, (0, d / 2 + .036, .56))
    aro = mat("aro", (150, 164, 190), .16, 1.0); azul = mat("ar", (9, 15, 46), .05, .4, 1); viol = mat("ar2", (30, 14, 50), .05, .4, 1)
    for x, q in ((-.185, 1), (0, 1), (.185, .55)):
        y = d / 2 + .042
        for rad, dep, m, dy in ((.082 * q, .016, aro, 0), (.070 * q, .017, NEGRO, .0012), (.046 * q, .018, azul, .0018), (.030 * q, .019, viol, .0024), (.015 * q, .020, NEGRO, .003)):
            losa("lente", rad * 2, rad * 2, dep, rad * .999, m, g, .002, (x, y + dy, .56))
    return g
def tira(loc, hacia, a, b, w, color=(255, 255, 255)):
    o = luz(loc, hacia, a, w, color, b); o.visible_camera = False; return o
def nada(): mundo((0, 0, 0), 0); sc.render.film_transparent = True

def canto():
    nada(); t = telefono_pro(None); c = camara(70, 2.8); l = tira((3, 0, 0), (0, 0, 0), .5, 1.6, 60); l2 = tira((1.5, -3.2, 1.6), (.3, 0, .2), .25, 3, 34, (150, 190, 255)); ANIM.extend((c, l, t))
    def f(i):
        p = i / 29; t.rotation_euler = (math.radians(8), math.radians(24), math.radians(-58 + 10 * p)); mira(c, (.55 - .25 * p, -2.0, .30 + .16 * p), (.18, 0, .18 + .05 * p), (.30, -.2, .2))
        z = -2.0 + 3.0 * suave(p); l.location = (2.6, -1.4, z); l.rotation_euler = (Vector((.3, 0, .2)) - l.location).to_track_quat("-Z", "Y").to_euler()
    return f
def lente():
    nada(); t = modelo("ip17"); c = camara(75, 3.2); l = tira((0, 0, 0), (0, 0, 0), .45, 2.4, 38); l2 = tira((-1.6, -2.4, 2.2), (0, 0, .5), .3, 2, 22, (120, 165, 255)); ANIM.extend((c, l, t))
    def f(i):
        p = i / 29; t.rotation_euler = (0, math.radians(-10), math.radians(180 - 34 + 24 * p)); mira(c, (-.15 + .2 * p, -2.1 + .25 * p, .74), (.02, 0, .50), (-.05, -.1, .57))
        l.location = (-3.4 + 2.9 * suave(p), -1.7, 1.5); l.rotation_euler = (Vector((0, 0, .5)) - l.location).to_track_quat("-Z", "Y").to_euler()
    return f
def giro():
    nada(); t = modelo("ip17", "iphone.png", 1.1); c = camara(60); ANIM.extend((c, t))
    tira((-2.2, -1.6, .2), (0, 0, 0), .35, 3.4, 60); tira((2.2, -1.2, .2), (0, 0, 0), .35, 3.4, 60, (165, 200, 255)); tira((0, -3.5, 3), (0, 0, 0), 2.5, .5, 26); tira((0, 2.5, 1.5), (0, 0, 0), 3, .4, 60)
    def f(i):
        p = max(0, min(1, i / 36)); q = 1 - (1 - p) ** 3.2; u = i / 59
        t.rotation_euler = (math.radians(14 * (1 - q)), math.radians(-16 * (1 - q)), math.radians(520 * (1 - q) - 14 + 10 * u)); mira(c, (0, -3.1 - 1.25 * q + .2 * u, 0), (0, 0, 0))
    return f
def fila():
    """Cinco acabados en abanico, de espaldas, con un barrido de luz."""
    nada(); c = camara(52, 5.6); ANIM.append(c)
    cols = [((150, 156, 168), (190, 196, 206)), ((14, 82, 190), (70, 130, 220)), ((205, 26, 30), (225, 80, 76)), ((22, 40, 78), (92, 108, 138)), ((20, 21, 25), (90, 92, 100))]
    for n, (e, m) in enumerate(cols):
        t = telefono_pro(None, esp=mat("esp%d" % n, e, .32, .5, .25), met=mat("met%d" % n, m, .22, 1.0)); x = n - 2
        t.location = (x * .60, abs(x) * .30, 0); t.rotation_euler = (0, math.radians(0), math.radians(180 - 30 * (1 if x > 0 else -1 if x < 0 else 0) - 4 * x))
    l = tira((0, -3, 1), (0, 0, 0), .5, 3.4, 48); tira((0, -4, 3.4), (0, 0, 0), 5, .8, 90); tira((-3.4, -1.5, .4), (0, 0, 0), .4, 3, 40, (150, 190, 255)); tira((3.4, -1.5, .4), (0, 0, 0), .4, 3, 40, (255, 190, 180)); ANIM.append(l)
    def f(i):
        p = i / 59; mira(c, (-.9 + 1.8 * suave(p), -6.0 + .5 * p, .25), (0, 0, .04), (0, 0, .5))
        l.location = (-3.6 + 7.2 * p, -2.6, 1.0); l.rotation_euler = (Vector((0, 0, .1)) - l.location).to_track_quat("-Z", "Y").to_euler()
    return f
def solo(que):
    def g():
        nada(); mundo((235, 240, 250), .4)
        tira((-3, -2.6, 3), (0, 0, .8), 2, 2, 90).visible_glossy = False; tira((3, -2, 2), (0, 0, .8), 1, 3, 70, (225, 236, 255))
        c = camara(60)
        def f(i):
            if que == "tel": o = telefono_pro(k=1.1); o.rotation_euler = (0, 0, math.radians(-24)); mira(c, (0, -5, 0), (0, 0, 0))
            if que == "frontal": o = telefono_pro(None); mira(c, (0, -5, 0), (0, 0, 0)); marca(c)
            if que == "tab": o = tableta(1.1); o.rotation_euler = (0, 0, math.radians(22)); mira(c, (0, -6.6, 1.08), (0, 0, 1.08))
            if que == "lap": o = laptop(1.1); o.rotation_euler = (0, 0, math.radians(-20)); mira(c, (0, -13.0, 3.1), (0, 0, .95))
        return f
    return g
def marca(c):
    from bpy_extras.object_utils import world_to_camera_view as w2c
    bpy.context.view_layer.update(); s = next(o for o in bpy.data.objects if o.name.startswith("pantalla")); xs = [w2c(sc, c, s.matrix_world @ v.co) for v in s.data.vertices]
    json.dump([min(v.x for v in xs), 1 - max(v.y for v in xs), max(v.x for v in xs), 1 - min(v.y for v in xs)], open(OUT / "pantalla.json", "w"))

# ---- Familias de producto: formas y cámaras propias de cada línea, sin logotipos --------------
ARO = mat("aro_", (160, 170, 186), .18, 1.0); LAZUL = mat("lz", (8, 13, 40), .05, .4, 1); LVIOL = mat("lv", (26, 13, 44), .05, .4, 1); FLASH = mat("fl", (250, 240, 214), .3)
def ojo(g, x, z, r, y, aro=ARO):
    for q, dep, m, dy in ((1, .022, aro, 0), (.86, .023, NEGRO, .0012), (.58, .024, LAZUL, .0018), (.38, .025, LVIOL, .0024), (.18, .026, NEGRO, .003)):
        losa("lente", 2 * r * q, 2 * r * q, dep, r * q * .999, m, g, .003, (x, y + dy, z))
MODELOS = {  # cuerpo (espalda), metal, radio de esquina, rugosidad
    "ip16": ((196, 170, 142), (176, 148, 120), .125), "ip17": ((214, 92, 28), (226, 104, 40), .125), "ip18": ((92, 16, 34), (112, 26, 46), .125),
    "s25": ((126, 140, 160), (120, 130, 146), .07), "s26": ((70, 62, 128), (92, 84, 150), .085),
    "a10": ((178, 24, 34), (190, 40, 48), .10), "a15": ((28, 40, 78), (52, 66, 104), .095), "a17": ((112, 158, 206), (132, 172, 212), .095)}
def modelo(kind, tex=None, k=1.1):
    esp, met, R = MODELOS[kind]; w, h, d = .78, 1.63, .084; ip, eco = kind[:2] == "ip", kind[0] == "a"; g = vacio()
    M = mat("m" + kind, met, .30 if ip else .24, 1.0 if not eco else .2); E = mat("e" + kind, esp, .36 if ip else .28, .5 if ip else .35, .15 if ip else .35)
    if kind in ("ip17", "ip18"): E = mat("e" + kind, met, .34, .85)
    losa("cuerpo", w, h, d, R, M, g, .016); losa("cristal", w - .018, h - .018, .012, R - .008, NEGRO, g, .004, (0, -d / 2 + .002, 0)); losa("espalda", w - .016, h - .016, .012, R - .008, E, g, .004, (0, d / 2 - .002, 0))
    b = .044 if not eco else .064; pw = w - b; ph = h - b - (.03 if eco else 0); plano("pantalla", pw, ph, pantalla("pt" + kind, tex, k), g, (0, -d / 2 - .0050, 0), r=R - .024)
    for z0, l in ((.34, .2), (.10, .11)): losa("boton", .02, l, .03, .009, M, g, .004, (w / 2 + .001, 0, z0))
    y = d / 2; t = h / 2
    if kind in ("ip17", "ip18"):
        losa("meseta", w - .035, .44, .05, .115, M, g, .016, (0, y + .012, t - .245)); losa("panel", w - .10, .92, .012, .07, mat("pn" + kind, esp, .42, .25, .2), g, .003, (0, y + .0015, -.25))
        for x, z in ((.265, t - .145), (.265, t - .345), (.07, t - .245)): ojo(g, x, z, .092, y + .040)
        losa("flash", .05, .05, .02, .024, FLASH, g, .003, (-.27, y + .030, t - .145)); losa("lidar", .05, .05, .02, .024, NEGRO, g, .003, (-.27, y + .030, t - .345))
    elif kind == "ip16":
        losa("modulo", .47, .47, .045, .12, E, g, .012, (.125, y + .010, t - .27))
        for x, z in ((.235, t - .165), (.235, t - .375), (.03, t - .27)): ojo(g, x, z, .092, y + .034)
        losa("flash", .05, .05, .02, .024, FLASH, g, .003, (.03, y + .024, t - .115)); losa("lidar", .05, .05, .02, .024, NEGRO, g, .003, (.03, y + .024, t - .425))
    elif kind in ("s25", "s26"):
        zs = (t - .175, t - .40, t - .625)
        if kind == "s26": losa("isla", .235, .70, .035, .115, M, g, .010, (.235, y + .010, zs[1]))
        for z in zs: ojo(g, .235, z, .092, y + (.030 if kind == "s26" else .012), NEGRO if kind == "s25" else ARO)
        ojo(g, .055, zs[1] + .03, .052, y + .004); losa("flash", .05, .05, .02, .024, FLASH, g, .003, (.055, y + .002, zs[0] + .02))
    else:
        zs = {"a17": (t - .165, t - .335, t - .505), "a15": (t - .165, t - .375, t - .585), "a10": (t - .16,)}[kind]
        if kind == "a17": losa("isla", .19, .56, .03, .094, mat("is17", (70, 104, 144), .3, .5), g, .008, (.245, y + .008, zs[1]))
        for z in zs: ojo(g, .245, z, .066 if kind == "a17" else .078, y + (.022 if kind == "a17" else .008))
        losa("flash", .045, .045, .02, .021, FLASH, g, .003, (.09, y + .002, zs[0]))
    return g
def plegable():
    """Abierto como libro, con una sola foto que cruza el pliegue."""
    g = vacio(); w, h, d = .82, 1.19, .056; m = mat("pl", (206, 208, 214), .24, 1.0); img = pantalla("plp", "plegable.png", 1.1)
    for s in (-1, 1):
        t = vacio((0, 0, 0), (0, 0, s * 9), g)          # las hojas giran hacia el espectador
        losa("cuerpo", w, h, d, .10, m, t, .012, (s * w / 2, 0, 0)); losa("cr", w - .014, h - .016, .008, .095, NEGRO, t, .003, (s * w / 2, -d / 2 + .001, 0))
        p = plano("pantalla", w - .018, h - .05, img, t, (s * (w / 2 - .008), -d / 2 - .0045, 0), r=.0)
        for l in p.data.uv_layers[0].data: l.uv = (l.uv[0] / 2 + (.5 if s > 0 else 0), l.uv[1])
    return g
def tele():
    g = vacio(); w, h = 3.5, 1.99; losa("marco", w, h, .06, .02, mat("tv", (20, 21, 24), .3, .8), g, .006, (0, 0, 1.25))
    plano("pantalla", w - .03, h - .035, pantalla("tvp", "tele.png", 1.15), g, (0, -.036, 1.255), r=.012)
    for x in (-1.15, 1.15): caja("pie", .05, .62, .03, mat("pie", (40, 42, 48), .3, .9), g, (x, 0, .02), .008); caja("pie2", .05, .05, .24, mat("pie", (40, 42, 48), .3, .9), g, (x, 0, .13), .008)
    return g
def buds():
    """Estuche abierto con dos audífonos inalámbricos."""
    g = vacio(); m = mat("blanco", (238, 240, 244), .16, 0, .6); gris = mat("rej", (60, 62, 68), .5, .6)
    losa("estuche", 1.30, .86, .52, .33, m, g, .20, (0, 0, .43)); losa("hueco", 1.0, .30, .02, .149, gris, g, .004, (0, 0, .858)).rotation_euler = (0, 0, 0)
    t = vacio((0, .24, .86), (-62, 0, 0), g); losa("tapa", 1.30, .44, .52, .21, m, t, .20, (0, -.22, .20))
    def esf(r, loc, sc_, mm, p):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=r, location=(0, 0, 0)); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.parent = p; o.location = loc; o.scale = sc_; o.data.materials.append(mm); return o
    for s in (-1, 1):
        a = vacio((s * .30, -.02, 1.22), (0, s * 8, s * 18), g)
        esf(.165, (0, 0, .16), (1, .9, 1), m, a); esf(.10, (-s * .13, -.07, .17), (1, .9, 1), gris, a); losa("tallo", .115, .56, .115, .056, m, a, .055, (s * .045, 0, -.12)); losa("punta", .09, .03, .09, .0149, gris, a, .004, (s * .045, 0, -.40))
    return g
def familia():
    nada(); mundo((235, 240, 250), .4); c = camara(60)
    tira((-3, -2.6, 3), (0, 0, 0), 2, 2, 90).visible_glossy = False; tira((3, -2, 1), (0, 0, 0), 1, 3, 60, (225, 236, 255)); tira((-2.3, -2.5, 1.5), (0, 0, .3), .28, 2.6, 7); tira((-1.6, 3.2, 2.4), (0, 0, .2), 1.6, 3, 110); tira((2.4, 2.6, 0), (0, 0, 0), .5, 3, 40)
def prod(kind):
    def g():
        familia(); c = sc.camera
        def f(i):
            z = 0
            if kind == "duo": o = plegable(); mira(c, (0, -5.4, .5), (0, -.1, 0))
            elif kind == "tele": o = tele(); o.rotation_euler = (0, 0, math.radians(-14)); mira(c, (0, -13.2, 1.7), (0, 0, 1.2))
            elif kind == "buds": o = buds(); o.rotation_euler = (0, 0, math.radians(-16)); mira(c, (0, -6.6, 2.0), (0, 0, .78))
            else: o = modelo(kind); o.rotation_euler = (0, 0, math.radians(180 - 20)); mira(c, (0, -5, 0), (0, 0, 0))
        return f
    return g
PROD = {k: prod(k) for k in (*MODELOS, "duo", "tele", "buds")}

f = dict(**PROD, canto=canto, lente=lente, fila=fila, giro=giro, tel=solo("tel"), frontal=solo("frontal"), tab=solo("tab"), lap=solo("lap"), heroe=heroe, frente=frente, cero=cero, equipos=equipos)[A.escena]()
r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, A.res
cy = sc.cycles; cy.device = "CPU"; cy.samples = A.spp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"
cy.max_bounces = 6; cy.diffuse_bounces = 2; cy.glossy_bounces = 4; cy.transmission_bounces = 2; cy.sample_clamp_indirect = 4; cy.caustics_reflective = False; r.use_persistent_data = True
sc.view_settings.view_transform = "Standard"; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.threads_mode = "FIXED"; r.threads = 4
if ANIM:                                     # animación real para el desenfoque de movimiento
    for k in range(-1, 62):
        f(k)
        for o in ANIM: o.keyframe_insert("location", frame=k); o.keyframe_insert("rotation_euler", frame=k)
        sc.camera.data.dof.keyframe_insert("focus_distance", frame=k)
    r.use_motion_blur = True; r.motion_blur_shutter = .45
if r.film_transparent: r.image_settings.color_mode = "RGBA"
for i in A.cuadros:
    p = OUT / f"{A.escena}_{i:04d}.png"
    if p.exists(): continue
    sc.frame_set(i) if ANIM else f(i)
    r.filepath = str(p); bpy.ops.render.render(write_still=True)
