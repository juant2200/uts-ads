"""Equipos 3D animados (Blender/Cycles, fondo transparente).
python equipos3d.py ESCENA TEXTURAS SALIDA INICIO FIN [--paso 1] [--res 60] [--spp 14]     1 unidad = 10 cm, cámara mirando a +Y."""
import argparse, json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector, Euler
H = Path(__file__).resolve().parent
ap = argparse.ArgumentParser(); ap.add_argument("escena"); ap.add_argument("tex"); ap.add_argument("out")
ap.add_argument("ini", type=int); ap.add_argument("fin", type=int); ap.add_argument("--paso", type=int, default=1); ap.add_argument("--res", type=int, default=60); ap.add_argument("--spp", type=int, default=14)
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
def losa(name, w, h, d, r, m, parent=None, bevel=.0, loc=(0, 0, 0)):
    """Rectángulo redondeado extruido, de pie en XZ, frente hacia -Y."""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; sp = cu.splines.new("POLY")
    pts = []
    R = r if isinstance(r, tuple) else (r,) * 4          # sup. der., sup. izq., inf. izq., inf. der.
    for r, sx, sz, a0 in zip(R, (1, -1, -1, 1), (1, 1, -1, -1), (0, 90, 180, 270)):
        cx, cz = sx * (w / 2 - r), sz * (h / 2 - r)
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
        for r, sx, sy, a0 in zip(r if isinstance(r, tuple) else (r,) * 4, (1, -1, -1, 1), (1, 1, -1, -1), (0, 90, 180, 270)):
            cx, cy = sx * (w / 2 - r), sy * (h / 2 - r)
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

def suave(p): p = max(0, min(1, p)); return p * p * (3 - 2 * p)
def sale(p, k=4): return 1 - (1 - max(0, min(1, p))) ** k
def rad(*a): return tuple(math.radians(v) for v in a)
def entorno(nombre, k=1.0):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes["Background"]; bg.inputs[1].default_value = k * .52
    t = nt.nodes.new("ShaderNodeTexEnvironment"); t.image = bpy.data.images.load(str(TEX / nombre)); m = nt.nodes.new("ShaderNodeMapping"); c = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(c.outputs["Generated"], m.inputs[0]); nt.links.new(m.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], bg.inputs[0]); return lambda g: setattr(m.inputs["Rotation"], "default_value", (0, 0, math.radians(g)))

NEGRO = mat("negro", (3, 3, 5), .05, 0, 1); MATE = mat("mate", (4, 4, 6), .6); PLATA = mat("plata", (214, 217, 222), .20, 1.0); ARO = mat("aro", (196, 201, 210), .14, 1.0)
AZUL = mat("azul", (18, 34, 110), .08, .6, 1); VIOLETA = mat("viol", (74, 30, 110), .08, .6, 1); FLASH = mat("flash", (255, 246, 222), .22, 0, .6); TECLA = mat("tecla", (20, 21, 25), .5); GRIS = mat("gris", (58, 60, 66), .5, .4)
def vidrio():
    """Cristal barato en ruido: transparente de frente, reflejo en ángulo."""
    m = bpy.data.materials.new("vid"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); x = nt.nodes.new("ShaderNodeMixShader")
    f = nt.nodes.new("ShaderNodeFresnel"); f.inputs[0].default_value = 1.45; a = nt.nodes.new("ShaderNodeBsdfTransparent"); g = nt.nodes.new("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value = .02; g.inputs["Color"].default_value = (.86, .9, 1, 1)
    nt.links.new(f.outputs[0], x.inputs[0]); nt.links.new(a.outputs[0], x.inputs[1]); nt.links.new(g.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0]); return m
VIDRIO = vidrio()
def aclara(c, k): return tuple(v + (232 - v) * k for v in c)

def anillo(R, r, dep, m, g, loc, b=.003):
    cu = bpy.data.curves.new("anillo", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"
    for q in (R - b, r + b):
        sp = cu.splines.new("POLY"); sp.points.add(63); sp.use_cyclic_u = True
        for k, p in enumerate(sp.points): p.co = (q * math.cos(k * math.pi / 32), q * math.sin(k * math.pi / 32), 0, 1)
    cu.extrude = max(0, dep / 2 - b); cu.bevel_depth = b; cu.bevel_resolution = 4; cu.materials.append(m); o = link(bpy.data.objects.new("anillo", cu), g); o.rotation_euler = (math.pi / 2, 0, 0); o.location = loc
def disco(R, dep, m, g, loc): return losa("disco", 2 * R, 2 * R, dep, R * .999, m, g, min(.002, dep / 3), loc)
def lente(g, x, z, R, y, aro=None):
    """y = altura de la superficie. Barril de metal, interior hundido, elementos ópticos y cristal."""
    anillo(R, R * .865, .040, aro or ARO, g, (x, y + .006, z), .005); disco(R * .88, .006, MATE, g, (x, y + .001, z))
    anillo(R * .80, R * .70, .010, NEGRO, g, (x, y + .006, z), .002); anillo(R * .60, R * .50, .012, AZUL, g, (x, y + .004, z), .003); anillo(R * .42, R * .30, .012, VIOLETA, g, (x, y + .003, z), .003)
    disco(R * .28, .010, NEGRO, g, (x, y + .004, z)); disco(R * .87, .003, VIDRIO, g, (x, y + .019, z))
def punto(g, x, z, r, y, m): anillo(r * 1.18, r * .96, .010, ARO, g, (x, y, z), .002); disco(r, .008, m, g, (x, y + .001, z))

MODELOS = {  # espalda, marco, radio de esquina
    "ip16": ((190, 172, 150), (200, 184, 164), .128), "ip17": ((226, 98, 30), (232, 112, 46), .128), "ip18": ((104, 20, 40), (128, 34, 56), .128),
    "s25": ((150, 162, 180), (188, 196, 208), .066), "s26": ((84, 74, 156), (150, 142, 206), .090), "a15": ((34, 48, 96), (112, 126, 166), .095), "a17": ((128, 172, 220), (176, 204, 234), .095)}
def celular(kind, tex=None, brillo=1.0):
    esp, met, R = MODELOS[kind]; w, h, d = .778, 1.634, .083; ip = kind[:2] == "ip"; g = vacio(); y = d / 2; t = h / 2
    M = mat("m" + kind, aclara(met, .12), .24, 1.0); E = mat("e" + kind, esp, .30, .35, .25); uni = kind in ("ip17", "ip18")
    if uni: M = E = mat("u" + kind, met, .30, .92)
    losa("marco", w, h, d, R, M, g, .024)
    losa("filo", w - .030, h - .030, .012, R - .015, mat("filo" + kind, aclara(met, .55), .16, 1.0), g, .003, (0, -y + .004, 0))      # filo claro alrededor de la pantalla
    losa("frente", w - .038, h - .038, .012, R - .019, NEGRO, g, .003, (0, -y + .0015, 0)); losa("espalda", w - .034, h - .034, .012, R - .017, E, g, .004, (0, y - .002, 0))
    pw = w - .064; plano("pantalla", pw, h - .064, pantalla("p" + kind, tex, brillo), g, (0, -y - .0050, 0), r=R - .032)
    for sx, zs in ((1, ((.33, .19), (.02, .10))), (-1, ((.44, .07), (.26, .12), (.10, .12))) if ip else (1, ((.36, .24), (.10, .12)))):
        for z0, l in zs: losa("boton", .018, l, .030, .0088, M, g, .004, (sx * (w / 2 + .002), 0, z0))
    banda = mat("banda" + kind, aclara(met, .30), .5)
    for z0 in (t - .20, -t + .20):
        for sx in (-1, 1): losa("antena", .0022, .012, d * .72, .001, banda, g, .0004, (sx * w / 2, 0, z0))
    if uni:
        losa("meseta", w - .030, .43, .056, .118, M, g, .022, (0, y + .008, t - .232)); losa("panel", w - .094, .95, .010, .075, mat("pn" + kind, aclara(esp, .10), .38, .2, .2), g, .003, (0, y + .0012, -.235)); s = y + .036
        for x, z in ((.258, t - .135), (.258, t - .330), (.075, t - .232)): lente(g, x, z, .089, s)
        punto(g, -.262, t - .135, .026, s, FLASH); punto(g, -.262, t - .330, .024, s, NEGRO); punto(g, -.262, t - .232, .008, s, MATE)
    elif kind == "ip16":
        losa("modulo", .455, .455, .048, .125, E, g, .018, (.135, y + .006, t - .262)); s = y + .030
        for x, z in ((.237, t - .160), (.237, t - .364), (.036, t - .262)): lente(g, x, z, .089, s, M)
        punto(g, .036, t - .115, .026, s, FLASH); punto(g, .036, t - .410, .024, s, NEGRO)
    elif kind in ("s25", "s26"):
        zs = (t - .172, t - .392, t - .612); s = y + (.026 if kind == "s26" else .006)
        if kind == "s26": losa("isla", .222, .675, .040, .110, M, g, .012, (.238, y + .006, zs[1]))
        for z in zs: lente(g, .238, z, .088, s, None if kind == "s26" else NEGRO)
        lente(g, .055, zs[1] + .012, .050, y + .004, NEGRO if kind == "s25" else None); punto(g, .055, zs[0] + .01, .024, y + .004, FLASH); punto(g, .055, zs[0] + .105, .013, y + .004, NEGRO)
    else:
        s = y + .004; zs = (t - .165, t - .340, t - .515) if kind == "a17" else (t - .165, t - .370, t - .575)
        if kind == "a17": losa("isla", .182, .545, .034, .090, mat("isa", (92, 132, 178), .22, .6, .4), g, .010, (.250, y + .006, zs[1])); s = y + .022
        for z in zs: lente(g, .250, z, .066 if kind == "a17" else .078, s)
        punto(g, .100, zs[0], .022, y + .004, FLASH)
    return g

def plegable():
    g = vacio(); w, h, d = .83, 1.18, .050; M = mat("mp", (208, 212, 220), .22, 1.0); img = pantalla("pd", "duo.png", 1.0); H_ = []
    for s in (-1, 1):
        t = vacio((0, 0, 0), (0, 0, 0), g); H_.append(t); q = lambda r, i=.004: (r, i, i, r) if s > 0 else (i, r, r, i)
        losa("marco", w, h, d, q(.115), M, t, .004, (s * w / 2, d / 2, 0)); losa("bisel", w - .012, h - .022, .006, q(.105), NEGRO, t, .001, (s * (w - .012) / 2, .001, 0))
        a = w - .034; p = plano("pantalla", a, h - .066, img, t, (s * a / 2, -.0035, 0), r=q(.085, .0005))
        for l in p.data.uv_layers[0].data: l.uv = (l.uv[0] / 2 + (.5 if s > 0 else 0), l.uv[1])
        losa("espalda", w - .03, h - .03, .006, q(.10), mat("ep", (228, 231, 238), .30, .2, .4), t, .002, (s * w / 2, d, 0))
    return g, H_
def tableta():
    g = vacio(); w, h, d = 1.70, 2.24, .056; losa("marco", w, h, d, .115, PLATA, g, .016, (0, 0, h / 2)); losa("frente", w - .022, h - .022, .008, .104, NEGRO, g, .002, (0, -d / 2 + .001, h / 2))
    plano("pantalla", w - .125, h - .125, pantalla("pt", "ipad.png", 1.0), g, (0, -d / 2 - .0042, h / 2), r=.055); return g
def laptop():
    g = vacio(); w, p = 3.1, 2.16; b = losa("base", w, p, .085, .13, PLATA, g, .026, (0, 0, .055)); b.rotation_euler = (0, 0, 0)
    f = losa("cama", 2.72, .98, .004, .04, MATE, g, .001, (0, .44, .0975)); f.rotation_euler = (0, 0, 0)
    for j in range(5):
        n = 14 if j < 4 else 9
        for k in range(n):
            an = .172 if j < 4 else (.172 if k != 4 else .93); x = -1.27 + k * .1955 if j < 4 else (-1.27 + k * .1955 if k < 4 else (0 if k == 4 else .59 + (k - 5) * .1955 + .1))
            caja("t", an, .165, .014, TECLA, g, (x, .82 - j * .190, .104), .008)
    plano("track", 1.10, .66, mat("tr", (202, 205, 211), .30, .8), g, (0, -.62, .0985), (0, 0, 0), .05)
    t = vacio((0, p / 2 - .02, .10), (0, 0, 0), g); losa("tapa", w, 2.02, .040, .12, PLATA, t, .012, (0, 0, 1.02)); losa("bisel", w - .020, 1.998, .006, .112, NEGRO, t, .001, (0, -.0195, 1.02))
    plano("pantalla", w - .090, 1.905, pantalla("pl", "mac.png", 1.0), t, (0, -.0235, 1.03), r=.060); return g, t
def tele():
    g = vacio(); w, h = 3.6, 2.05; C = mat("tvm", (74, 77, 84), .22, 1.0); losa("marco", w, h, .055, .022, C, g, .006, (0, 0, 1.32)); losa("frente", w - .012, h - .012, .006, .018, NEGRO, g, .001, (0, -.027, 1.32))
    m = pantalla("ptv", "tv.png", 1.0); plano("pantalla", w - .030, h - .030, m, g, (0, -.031, 1.32), r=.012)
    losa("cuello", .34, .30, .05, .02, C, g, .006, (0, .05, .20)); k = losa("pie", 1.15, .62, .022, .06, C, g, .006, (0, .05, .03)); k.rotation_euler = (0, 0, 0); return g, m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
def elipsoide(R, e, m, g, loc=(0, 0, 0), corte=None):
    """Superelipsoide liso (e < 1 = más cuadrado). corte=(zmin, zmax) deja una parte, tapada."""
    import bmesh
    me = bpy.data.meshes.new("sup"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=64, radius=1); S_ = lambda v, q: math.copysign(abs(v) ** q, v)
    for v in bm.verts:
        ph = math.asin(max(-1, min(1, v.co.z))); th = math.atan2(v.co.y, v.co.x); v.co = (R[0] * S_(math.cos(ph), e) * S_(math.cos(th), e), R[1] * S_(math.cos(ph), e) * S_(math.sin(th), e), R[2] * S_(math.sin(ph), e))
    for z, up in ((corte[0], -1), (corte[1], 1)) if corte else ():
        r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, up), clear_outer=True); bmesh.ops.holes_fill(bm, edges=[e_ for e_ in bm.edges if e_.is_boundary])
    for f in bm.faces: f.smooth = len(f.verts) < 6
    bm.to_mesh(me); bm.free(); me.materials.append(m); o = link(bpy.data.objects.new("sup", me), g); o.location = loc; return o
def audifonos():
    g = vacio(); B = mat("bl", (226, 228, 233), .16, 0, .6); I = mat("int", (226, 228, 234), .28); R = (.66, .27, .50)
    elipsoide(R, .62, B, g, (0, 0, .50), (-.6, .20)); elipsoide((.60, .22, .02), .62, I, g, (0, 0, .700)); disco(.018, .01, mat("led", (60, 220, 120), .3), g, (0, -.272, .47))
    t = vacio((0, .24, .72), (0, 0, 0), g); elipsoide(R, .62, B, t, (0, -.24, -.22), (.215, .6)); BB = []
    for s in (-1, 1):
        a = vacio((s * .29, 0, .75), (0, 0, 0), g); BB.append(a); elipsoide((.150, .135, .165), .95, B, a, (0, 0, .30)); v = elipsoide((.075, .10, .085), 1, mat("sil", (236, 237, 241), .45), a, (-s * .10, -.115, .315)); v.rotation_euler = rad(0, 0, s * 38)
        x = disco(.040, .012, GRIS, a, (-s * .135, -.205, .322)); x.rotation_euler = rad(90, 0, -s * 38 + 0)
        losa("tallo", .098, .50, .098, .048, B, a, .046, (s * .050, .01, .06)); disco(.040, .012, ARO, a, (s * .050, .01, -.19)).rotation_euler = (0, 0, 0); losa("rej", .028, .085, .02, .013, GRIS, a, .003, (s * .010, -.118, .345))
    return g, t, BB

# ---- Tomas -------------------------------------------------------------------------------
MB = []
def macros():
    """Cuatro planos macro de 15 cuadros."""
    env = entorno("oscuro.hdr", .95); c = camara(80, 3.5); A_ = [celular("ip17"), celular("ip17", "iphone.png", 1.1), celular("s26"), celular("ip17", "iphone.png", 1.1)]
    def f(i):
        k, p = min(3, i // 15), (i % 15) / 14; [setattr(o, "location", (0, 0, 0) if n == k else (0, 0, -300 - 9 * n)) for n, o in enumerate(A_)]; t = A_[k]
        if k == 0: t.rotation_euler = rad(0, -8, 180 - 30 + 12 * p); mira(c, (.10 - .20 * p, -1.75, .74), (-.12, 0, .56), (-.12, -.09, .58)); env(-70 + 60 * p)
        if k == 1: t.rotation_euler = rad(6, 14, -66 + 12 * p); mira(c, (.42, -1.7, .10 + .26 * p), (.10, 0, .20 + .10 * p), (.16, -.22, .2)); env(20 + 70 * p)
        if k == 2: t.rotation_euler = rad(0, 12, 180 + 28 - 14 * p); mira(c, (-.05, -1.7, .92 - .30 * p), (-.16, 0, .50 - .10 * p), (-.2, -.09, .45)); env(-20 - 70 * p)
        if k == 3: t.rotation_euler = rad(-10, -16, 32 - 14 * p); mira(c, (-.25 + .20 * p, -1.8, .82), (.02, 0, .50), (0, -.05, .55)); env(60 * p)
    return f
def giro():
    env = entorno("oscuro.hdr", 1.0); c = camara(60); t = celular("ip17", "iphone.png", 1.1); MB.extend((c, t))
    def f(i):
        p = min(1, i / 40); q = sale(p, 3.2); t.rotation_euler = rad(12 * (1 - q), -14 * (1 - q), 560 * (1 - q) - 12 * (1 - suave((i - 38) / 21))); u = suave((i - 38) / 21)
        mira(c, (0, -3.0 - 1.5 * q - .0 * u, 0), (0, 0, 0)); env(40 - i)
    return f
def grupo(items, luz="oscuro.hdr", dist=6.6, giro_=170, n=60, k=1.0, incl=0):
    def g():
        env = entorno(luz, k); c = camara(60); O = [(celular(e), x, y, a) for e, x, y, a in items]
        def f(i):
            for j, (o, x, y, a) in enumerate(O):
                q = sale((i - 3 * j) / 30, 4); o.rotation_euler = rad(incl * (1 - q), 0, 180 + a + (giro_ if j % 2 == 0 else -giro_) * (1 - q) + 9 * i / n * (1 if a < 0 else -1 if a > 0 else 1)); o.location = (x, y, 0)
            mira(c, (.18 - .36 * i / n, -dist, .10), (0, 0, 0)); env(-50 + 100 * i / n)
        return f
    return g
def duo():
    env = entorno("oscuro.hdr", .9); c = camara(60); g, H_ = plegable()
    def f(i):
        q = suave(i / 24); a = 88 * (1 - q) + 3; H_[0].rotation_euler = rad(0, 0, a); H_[1].rotation_euler = rad(0, 0, -a); g.rotation_euler = rad(-4, 0, -38 * (1 - sale(i / 30)) + 10 - 14 * i / 44); mira(c, (0, -5.9 + .25 * i / 44, .35), (0, 0, 0)); env(30 - i)
    return f
def mac():
    env = entorno("claro.hdr", .75); c = camara(60); l, tapa = laptop(); t = tableta(); t.scale = (.78,) * 3
    def f(i):
        q = suave(i / 22); tapa.rotation_euler = rad(89 * (1 - q) - 16 * q, 0, 0); l.rotation_euler = rad(0, 0, -34 + 14 * sale(i / 40)); l.location = (.18, 0, 0)
        r = sale((i - 10) / 22); t.location = (-.98 - 3.2 * (1 - r), -1.75, 0); t.rotation_euler = rad(-6, 0, 60 * (1 - r) + 16); mira(c, (0, -13.2 + .5 * i / 44, 3.3), (0, 0, .90)); env(20 + i)
    return f
def buds():
    env = entorno("claro.hdr", 1.05); c = camara(70); g, t, BB = audifonos()
    def f(i):
        q = suave(i / 11); t.rotation_euler = rad(-78 * q, 0, 0); g.rotation_euler = rad(0, 0, -30 + 22 * sale(i / 29))
        for k, a in enumerate(BB): r = sale((i - 5 - 2 * k) / 16); s = 2 * k - 1; a.location = (s * (.29 + .10 * r), -.02 * r, .72 - .42 * (1 - r) + .40 * r); a.rotation_euler = rad(0, s * 10 * r, s * 26 * r)
        mira(c, (0, -5.6, 1.55), (0, 0, .90)); env(-20 + 2 * i)
    return f
def tv():
    env = entorno("claro.hdr", .6); c = camara(60); g, em = tele()
    def f(i): em.default_value = 1.05 * suave((i - 4) / 8); g.rotation_euler = rad(0, 0, -30 + 20 * sale(i / 29)); mira(c, (0, -13.6, 1.9), (0, 0, 1.25)); env(i * 2)
    return f
ESCENAS = dict(macros=macros, giro=giro, duo=duo, mac=mac, buds=buds, tv=tv, iphones=grupo((("ip16", -.66, .42, 14), ("ip18", .66, .42, -14), ("ip17", 0, -.18, 8)), dist=6.5),
    galaxy=grupo((("s25", -.47, .1, 14), ("s26", .47, -.1, -14)), dist=5.7, n=45), galaxya=grupo((("a15", -.47, .1, 14), ("a17", .47, -.1, -14)), "claro.hdr", 5.7, 120, 30, .75))
f = ESCENAS[A.escena]()
r = sc.render; r.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.samples = A.spp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .06; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.denoising_prefilter = "FAST"; cy.denoising_quality = "FAST"
cy.max_bounces = 4; cy.glossy_bounces = 3; cy.diffuse_bounces = 2; cy.transparent_max_bounces = 8; cy.transmission_bounces = 2; cy.sample_clamp_indirect = 4; cy.caustics_reflective = cy.caustics_refractive = False
r.use_persistent_data = True; r.film_transparent = True; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, A.res; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.image_settings.compression = 30
sc.view_settings.view_transform = "Standard"
if MB:
    for k in range(-1, 62):
        f(k)
        for o in MB: o.keyframe_insert("location", frame=k); o.keyframe_insert("rotation_euler", frame=k)
    r.use_motion_blur = True; r.motion_blur_shutter = .45
for i in range(A.ini, A.fin + 1, A.paso):
    d = OUT / f"{A.escena}_{i:04d}.png"
    if d.exists(): continue
    sc.frame_set(i); f(i); r.filepath = str(d); bpy.ops.render.render(write_still=True)
