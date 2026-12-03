"""SEAT 14 – díl 1, náhled úvodních 4 s (Blender 5.x, headless).

Spuštění:  python3 build_scene.py [--frames 1-120] [--scale 100] [--samples 24] [--out DIR] [--style toon]
(bpy jako modul: pip install bpy==5.2.5, nebo `blender -b -P build_scene.py -- ...`)

Scéna se staví celá kódem. Kolekce: bus_interior, outside, characters, extras,
props, camera_rig, lighting. Set autobusu je znovupoužitelný pro celou sérii.

Záběry (30 fps, 120 snímků):
Vše POV Eliho (sedadlo 14, poslední řada vlevo):
  A  0,00–1,20 s  pohled dopředu uličkou: plný autobus, Theo se otočí přes opěradlo
  B  1,20–2,80 s  zaostření na záda řidiče → vyšívka PRICE
  C  2,80–4,00 s  zpětné zrcátko: oči řidiče z cesty → přímo na Eliho (3,2 s)
"""
import bpy, bmesh, math, random, sys, os
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
def arg(name, default):
    return argv[argv.index(name) + 1] if name in argv else default

FPS = 30
F_END = 120
CUT_B, CUT_C = 37, 85          # první snímek záběru B a C
EYE = (-0.36, -4.33, 1.36)       # Eliho oči (POV), sedadlo 14
MIRROR = (-0.28, 4.98, 1.74)     # střed zpětného zrcátka
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = arg('--out', os.path.join(HERE, 'frames'))
FONT = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
rnd = random.Random(14)
TOON = arg('--style', 'real') == 'toon'   # --style toon = kreslený styl (ploché barvy + obrysy)
TOON_L = Vector((0.35, -0.25, 0.9)).normalized()  # směr „světla“ pro hranici stínu

# ------------------------------------------------------------------ util
def hexc(h, a=1.0):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*c, a)

MATS = {}
def mat(hex_, rough=0.85, emit=0.0, metal=0.0, fog=False):
    key = (hex_, rough, emit, metal, fog)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(f'm_{hex_}_{len(MATS)}')
    m.use_nodes = True
    nt = m.node_tree
    if TOON and not fog and not (metal and rough < 0.1):
        toon_nodes(nt, hex_)
        MATS[key] = m
        return m
    bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = hexc(hex_)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    if emit:
        bsdf.inputs['Emission Color'].default_value = hexc(hex_)
        bsdf.inputs['Emission Strength'].default_value = emit
    if fog:  # krajina za okny: plochá barva, do dálky mizí v mlze
        out = nt.nodes['Material Output']
        nt.nodes.remove(bsdf)
        em = nt.nodes.new('ShaderNodeEmission')
        cam = nt.nodes.new('ShaderNodeCameraData')
        mr = nt.nodes.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value = 12
        mr.inputs['From Max'].default_value = 150
        mix = nt.nodes.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        mix.inputs['A'].default_value = hexc(hex_)
        mix.inputs['B'].default_value = hexc('#b9c0c2')
        nt.links.new(cam.outputs['View Distance'], mr.inputs['Value'])
        nt.links.new(mr.outputs['Result'], mix.inputs['Factor'])
        nt.links.new(mix.outputs['Result'], em.inputs['Color'])
        em.inputs['Strength'].default_value = 0.75
        nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
    MATS[key] = m
    return m

def toon_nodes(nt, hex_):
    """Plochá barva přes Emission, 2 tóny: stín podle normály ke světlu a podle AO."""
    N = nt.nodes
    N.remove(N['Principled BSDF'])
    out = N['Material Output']
    geo = N.new('ShaderNodeNewGeometry')
    dot = N.new('ShaderNodeVectorMath')
    dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = TOON_L
    nt.links.new(geo.outputs['Normal'], dot.inputs[0])
    lt = N.new('ShaderNodeMath')
    lt.operation = 'LESS_THAN'
    lt.inputs[1].default_value = 0.0
    nt.links.new(dot.outputs['Value'], lt.inputs[0])
    ao = N.new('ShaderNodeAmbientOcclusion')
    ao.samples = 8
    ao.inputs['Distance'].default_value = 0.12
    aol = N.new('ShaderNodeMath')
    aol.operation = 'LESS_THAN'
    aol.inputs[1].default_value = 0.45
    nt.links.new(ao.outputs['AO'], aol.inputs[0])
    mx = N.new('ShaderNodeMath')
    mx.operation = 'MAXIMUM'
    nt.links.new(lt.outputs[0], mx.inputs[0])
    nt.links.new(aol.outputs[0], mx.inputs[1])
    c = hexc(hex_)
    mix = N.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = c
    mix.inputs['B'].default_value = (c[0] * 0.75, c[1] * 0.75, c[2] * 0.75, 1)
    nt.links.new(mx.outputs[0], mix.inputs['Factor'])
    em = N.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = 1.0
    nt.links.new(mix.outputs['Result'], em.inputs['Color'])
    nt.links.new(em.outputs['Emission'], out.inputs['Surface'])

def toon_outlines(px=0.008):
    """Obrysy obráceným obalem: Solidify s otočenými normálami + černý materiál; otočené normály → viditelná je jen vzdálená strana obalu."""
    m = bpy.data.materials.new('toon_outline')
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.remove(N['Principled BSDF'])
    geo = N.new('ShaderNodeNewGeometry')
    tr = N.new('ShaderNodeBsdfTransparent')
    em = N.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (0.01, 0.012, 0.012, 1)
    ms = N.new('ShaderNodeMixShader')
    L.new(geo.outputs['Backfacing'], ms.inputs['Fac'])
    L.new(tr.outputs['BSDF'], ms.inputs[2])
    L.new(em.outputs['Emission'], ms.inputs[1])
    L.new(ms.outputs['Shader'], N['Material Output'].inputs['Surface'])
    bpy.context.view_layer.update()
    skip = set(COLL['outside'].all_objects) if 'outside' in COLL else set()
    for ob in list(bpy.data.objects):
        if ob.type != 'MESH' or ob in skip or ob.name == 'mirror_glass':
            continue
        sc = ob.matrix_world.to_scale()
        k = max(1e-4, (abs(sc.x) + abs(sc.y) + abs(sc.z)) / 3)
        dims = [d for d in ob.dimensions if d > 1e-4]
        if not dims:
            continue
        w = ob.get('ol') or min(px, 0.12 * min(dims))  # malé věci (oči, odlesky) jen tenký obrys; 'ol' = ruční tloušťka
        if w < 0.0008 or ('ol' not in ob and w < 0.0015):
            continue
        ob.data.materials.append(m)
        s = ob.modifiers.new('toon_hull', 'SOLIDIFY')
        s.thickness = w / k
        s.offset = 1.0
        s.use_flip_normals = True
        s.use_rim = False
        s.material_offset = len(ob.data.materials) - 1

COLL = {}
def coll(name):
    if name not in COLL:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
        COLL[name] = c
    return COLL[name]

def link(ob, c):
    for u in list(ob.users_collection):
        u.objects.unlink(ob)
    coll(c).objects.link(ob)
    return ob

def mesh_ob(name, verts, faces, m, c, parent=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    coll(c).objects.link(ob)
    ob.data.materials.append(m)
    if parent:
        ob.parent = parent
    return ob

def box(name, loc, size, m, c, bevel=0.0, parent=None, rot=(0, 0, 0), sub=0):
    sx, sy, sz = (s / 2 for s in size)
    v = [(x, y, z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    ob = mesh_ob(name, v, f, m, c, parent)
    ob.location = loc
    ob.rotation_euler = rot
    if bevel:
        b = ob.modifiers.new('bev', 'BEVEL')
        b.width = bevel
        b.segments = 3
    if sub:
        s = ob.modifiers.new('sub', 'SUBSURF')
        s.levels = s.render_levels = sub
    for p in ob.data.polygons:
        p.use_smooth = bool(bevel or sub)
    return ob

def sphere(name, loc, r, m, c, parent=None, scale=(1, 1, 1), seg=24):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    coll(c).objects.link(ob)
    ob.data.materials.append(m)
    if parent:
        ob.parent = parent
    ob.location = loc
    ob.scale = scale
    return ob

def cyl(name, a, b, r, m, c, parent=None, seg=16):
    a, b = Vector(a), Vector(b)
    d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=d.length)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    coll(c).objects.link(ob)
    ob.data.materials.append(m)
    if parent:
        ob.parent = parent
    ob.location = (a + b) / 2
    ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return ob

def torus(name, loc, R, r, m, c, parent=None, rot=(0, 0, 0)):
    bm = bmesh.new()
    me = bpy.data.meshes.new(name)
    # ručně: kruh × kruh
    U, V = 32, 10
    verts, faces = [], []
    for i in range(U):
        a = 2 * math.pi * i / U
        for j in range(V):
            b = 2 * math.pi * j / V
            verts.append(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
    for i in range(U):
        for j in range(V):
            faces.append((i * V + j, ((i + 1) % U) * V + j, ((i + 1) % U) * V + (j + 1) % V, i * V + (j + 1) % V))
    bm.free()
    ob = mesh_ob(name, verts, faces, m, c, parent)
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.location = loc
    ob.rotation_euler = rot
    return ob

def empty(name, loc=(0, 0, 0), c='characters', parent=None, rot=(0, 0, 0)):
    ob = bpy.data.objects.new(name, None)
    coll(c).objects.link(ob)
    ob.parent = parent
    ob.location = loc
    ob.rotation_euler = rot
    return ob

def cut_cap(ob, keep):
    """Smaže vrcholy koule, pro které keep(x,y,z) vrátí False (čepice, vlasy)."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table()
    dead = [v for v in bm.verts if not keep(*v.co)]
    bmesh.ops.delete(bm, geom=dead, context='VERTS')
    bm.to_mesh(ob.data)
    bm.free()
    s = ob.modifiers.new('solid', 'SOLIDIFY')
    s.thickness = 0.008

def key(ob, path, frame, val, idx=None):
    if idx is None:
        setattr(ob, path, val)
        ob.keyframe_insert(path, frame=frame)
    else:
        getattr(ob, path)[idx] = val
        ob.keyframe_insert(path, index=idx, frame=frame)

# ------------------------------------------------------------------ scéna
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, F_END
    return sc

# Paleta (references/production.md)
SEAT = '#2f4f3a'; SEAT_DK = '#243d2d'; MIST = '#aab3b6'; FLEECE = '#2e3f3a'
THREAD = '#e9e2d2'; WALL = '#d8d3c4'; WALL_DK = '#b9b4a6'; YELLOW = '#e2a92a'
FLOOR = '#3b3f43'; RUBBER = '#4c5156'; METAL = '#9aa0a4'; DARK = '#26282b'
EYE_W = '#f4f1ea'; PUPIL = '#17161a'

HALF_W = 1.18      # vnitřní polovina šířky
WALL_H = 1.62      # kde začíná oblouk stropu
ROOF_H = 1.98
Y_BACK, Y_FRONT = -5.0, 5.4
ROWS = [-4.45 + i * 0.82 for i in range(10)]   # řady sedaček, poslední vzadu

def build_bus():
    C = 'bus_interior'
    # podlaha + protiskluzový pás v uličce
    box('floor', (0, 0.2, -0.02), (HALF_W * 2, Y_FRONT - Y_BACK + 0.4, 0.04), mat(FLOOR, 0.95), C)
    for i in range(int((Y_FRONT - Y_BACK) / 0.09)):
        box(f'rib{i}', (0, Y_BACK + 0.1 + i * 0.09, 0.004), (0.5, 0.035, 0.012), mat(RUBBER, 0.9), C)
    box('aisle_edgeL', (-0.27, 0.2, 0.004), (0.03, Y_FRONT - Y_BACK, 0.01), mat('#8a8f93', 0.6), C)
    box('aisle_edgeR', (0.27, 0.2, 0.004), (0.03, Y_FRONT - Y_BACK, 0.01), mat('#8a8f93', 0.6), C)
    # strop: oblouk
    n = 16
    vs, fs = [], []
    for yi, y in enumerate((Y_BACK, Y_FRONT)):
        for i in range(n + 1):
            a = math.pi * i / n
            vs.append((-HALF_W * math.cos(a), y, WALL_H + (ROOF_H - WALL_H) * math.sin(a)))
    for i in range(n):
        fs.append((i, i + 1, n + 2 + i, n + 1 + i))
    roof = mesh_ob('roof', vs, fs, mat('#e6e2d6', 0.9), C)
    for p in roof.data.polygons:
        p.use_smooth = True
    # žebra stropu
    for k, y in enumerate([Y_BACK + 0.4 + i * 0.82 for i in range(13)]):
        pts = [(-HALF_W * math.cos(math.pi * i / n), y, WALL_H + (ROOF_H - WALL_H) * math.sin(math.pi * i / n) - 0.01) for i in range(n + 1)]
        for i in range(n):
            cyl(f'rib_{k}_{i}', pts[i], pts[i + 1], 0.012, mat(WALL_DK, 0.7), C, seg=6)
    # boční stěny: spodní panel, okenní pás se sloupky, horní pás
    for side in (-1, 1):
        x = side * (HALF_W + 0.03)
        box(f'wall_low{side}', (x, 0.2, 0.39), (0.06, Y_FRONT - Y_BACK + 0.4, 0.78), mat(WALL, 0.9), C)
        box(f'wall_top{side}', (x, 0.2, 1.54), (0.06, Y_FRONT - Y_BACK + 0.4, 0.18), mat(WALL, 0.9), C)
        box(f'sill{side}', (side * (HALF_W - 0.01), 0.2, 0.8), (0.07, Y_FRONT - Y_BACK + 0.4, 0.045), mat(DARK, 0.6), C)
        box(f'head{side}', (side * (HALF_W - 0.005), 0.2, 1.445), (0.05, Y_FRONT - Y_BACK + 0.4, 0.03), mat(DARK, 0.6), C)
        # podélné žluté lemy
        box(f'stripe{side}', (side * (HALF_W - 0.02), 0.2, 0.84), (0.04, Y_FRONT - Y_BACK + 0.4, 0.03), mat(YELLOW, 0.6), C)
        for i, y in enumerate([Y_BACK + 0.12 + k * 0.82 for k in range(13)]):
            if y > Y_FRONT - 0.3:
                break
            box(f'post{side}_{i}', (x - side * 0.01, y, 1.12), (0.08, 0.1, 0.66), mat(YELLOW, 0.55), C, bevel=0.012)
            # okénko se dá stáhnout – horní příčka v půlce
            box(f'mid{side}_{i}', (x, y + 0.41, 1.16), (0.04, 0.72, 0.025), mat('#55595d', 0.4), C)
        # topení podél stěny
        box(f'heater{side}', (side * (HALF_W - 0.06), 0.0, 0.12), (0.1, Y_FRONT - Y_BACK - 1.2, 0.18), mat('#8e9396', 0.6), C, bevel=0.01)
        # tyč s madly u stropu
        cyl(f'rail{side}', (side * 0.62, Y_BACK + 0.2, 1.84), (side * 0.62, Y_FRONT - 0.6, 1.84), 0.016, mat(METAL, 0.3, metal=1), C)
        for i in range(12):
            y = Y_BACK + 0.6 + i * 0.82
            cyl(f'hanger{side}_{i}', (side * 0.62, y, 1.84), (side * 0.66, y, 1.9), 0.01, mat(METAL, 0.3, metal=1), C)
    # zadní stěna s nouzovými dveřmi
    yb = Y_BACK
    box('back_wall_L', (-0.78, yb - 0.03, 0.9), (0.8, 0.06, 1.8), mat(WALL, 0.9), C)
    box('back_wall_R', (0.78, yb - 0.03, 0.9), (0.8, 0.06, 1.8), mat(WALL, 0.9), C)
    box('back_win_L', (-0.78, yb - 0.02, 1.18), (0.56, 0.07, 0.5), mat('#c7ccce', 0.3, emit=1.4), C)
    box('back_win_R', (0.78, yb - 0.02, 1.18), (0.56, 0.07, 0.5), mat('#c7ccce', 0.3, emit=1.4), C)
    box('door', (0, yb - 0.02, 0.92), (0.74, 0.05, 1.84), mat('#cfc9b9', 0.8), C, bevel=0.01)
    box('door_win', (0, yb, 1.28), (0.5, 0.03, 0.56), mat('#c3c9cb', 0.3, emit=1.4), C)
    box('door_win_frame', (0, yb + 0.005, 1.28), (0.56, 0.02, 0.62), mat(DARK, 0.5), C)
    box('door_win', (0, yb + 0.01, 1.28), (0.5, 0.03, 0.56), mat('#c3c9cb', 0.3, emit=1.4), C)
    box('door_kick', (0, yb + 0.005, 0.2), (0.7, 0.02, 0.38), mat('#9a9584', 0.8), C)
    # červená páka
    box('lever_base', (0.24, yb + 0.03, 0.95), (0.08, 0.05, 0.12), mat('#7c7f82', 0.4, metal=1), C, bevel=0.01)
    cyl('lever', (0.24, yb + 0.06, 0.95), (-0.12, yb + 0.06, 0.88), 0.022, mat('#b0262a', 0.4), C)
    sphere('lever_knob', (-0.13, yb + 0.06, 0.88), 0.035, mat('#b0262a', 0.4), C)
    # nápis EMERGENCY EXIT
    box('exit_plate', (0, yb + 0.02, 1.71), (0.74, 0.02, 0.12), mat('#f2efe6', 0.6, emit=0.15), C)
    text('exit_txt', 'EMERGENCY EXIT', (0, yb + 0.035, 1.71), 0.068, mat('#b0262a', 0.5), C, rot=(math.radians(90), 0, math.radians(180)))
    # čelní stěna + čelní sklo
    yf = Y_FRONT
    box('front_low', (0, yf + 0.03, 0.45), (HALF_W * 2 + 0.1, 0.06, 0.9), mat('#3a3c40', 0.8), C)
    box('front_top', (0, yf + 0.03, 1.85), (HALF_W * 2 + 0.1, 0.06, 0.3), mat(WALL, 0.9), C)
    box('front_pillar', (0, yf + 0.02, 1.3), (0.08, 0.06, 0.85), mat(DARK, 0.6), C)
    box('dash', (-0.35, yf - 0.25, 0.92), (1.6, 0.5, 0.16), mat('#2b2d31', 0.8), C, bevel=0.03)
    box('dash_hood', (-0.6, yf - 0.4, 1.04), (0.55, 0.22, 0.1), mat('#232528', 0.8), C, bevel=0.03)
    torus('wheel', (-0.6, yf - 0.6, 1.05), 0.21, 0.02, mat('#1d1e21', 0.6), C, rot=(math.radians(55), 0, 0))
    cyl('column', (-0.6, yf - 0.55, 1.0), (-0.6, yf - 0.35, 0.85), 0.03, mat('#1d1e21', 0.6), C)
    # přepážka za řidičem a tyč u schodů
    box('barrier', (-0.62, yf - 1.55, 0.55), (0.9, 0.04, 0.6), mat('#c5c0b0', 0.7), C, bevel=0.01)
    cyl('barrier_bar', (0.0, yf - 1.55, 0.25), (-1.07, yf - 1.55, 0.85), 0.018, mat(METAL, 0.3, metal=1), C)
    cyl('stanchion', (0.0, yf - 1.55, 0.0), (0.0, yf - 1.55, 1.84), 0.02, mat(METAL, 0.3, metal=1), C)
    cyl('stanchion2', (0.3, yf - 1.3, 0.0), (0.3, yf - 1.3, 1.84), 0.02, mat(METAL, 0.3, metal=1), C)
    # sedačka řidiče
    box('drv_seat', (-0.6, yf - 1.05, 0.55), (0.52, 0.48, 0.1), mat('#1f2124', 0.8), C, bevel=0.03)
    box('drv_back', (-0.6, yf - 1.3, 0.76), (0.5, 0.1, 0.36), mat('#1f2124', 0.8), C, bevel=0.04)
    box('drv_post', (-0.6, yf - 1.05, 0.27), (0.12, 0.12, 0.5), mat('#3a3c40', 0.6), C)
    # sedačky
    for side in (-1, 1):
        for i, y in enumerate(ROWS):
            seat(f's{side}_{i}', side, y)

def seat(name, side, y):
    C = 'bus_interior'
    xc = side * 0.71
    box(name + '_cush', (xc, y + 0.02, 0.46), (0.9, 0.44, 0.13), mat(SEAT, 0.75), C, bevel=0.04)
    box(name + '_back', (xc, y - 0.2, 0.8), (0.92, 0.13, 0.62), mat(SEAT, 0.75), C, bevel=0.055, rot=(math.radians(-6), 0, 0))
    box(name + '_backrear', (xc, y - 0.272, 0.78), (0.86, 0.02, 0.52), mat(SEAT_DK, 0.8), C, rot=(math.radians(-6), 0, 0))
    box(name + '_seam', (xc, y - 0.135, 0.98), (0.88, 0.01, 0.012), mat(SEAT_DK, 0.8), C, rot=(math.radians(-6), 0, 0))
    cyl(name + '_leg', (side * 0.3, y - 0.05, 0.0), (side * 0.3, y - 0.05, 0.4), 0.02, mat(METAL, 0.35, metal=1), C, seg=8)
    cyl(name + '_foot', (side * 0.3, y - 0.2, 0.01), (side * 0.3, y + 0.15, 0.01), 0.02, mat(METAL, 0.35, metal=1), C, seg=8)

def text(name, body, loc, size, m, c, rot=(math.radians(90), 0, 0), parent=None, spacing=1.0):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.size = size
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    cu.extrude = 0.002
    cu.space_character = spacing
    try:
        cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    except Exception:
        pass
    ob = bpy.data.objects.new(name, cu)
    coll(c).objects.link(ob)
    ob.data.materials.append(m)
    ob.parent = parent
    ob.location = loc
    ob.rotation_euler = rot
    return ob

# ------------------------------------------------------------------ venku
SCENERY = None
def build_outside():
    global SCENERY
    C = 'outside'
    SCENERY = empty('scenery', c=C)
    box('ground', (0, 0, -0.95), (400, 400, 0.02), mat('#8c968b', fog=True), C)
    box('road', (0, 0, -0.93), (7.5, 400, 0.02), mat('#6b7072', fog=True), C)
    for i in range(40):  # středová čára
        box(f'line{i}', (0, -100 + i * 6, -0.915), (0.12, 2.5, 0.01), mat('#d9d6cc', fog=True), C, parent=SCENERY)
    hill_m = mat('#7f8a84', fog=True)
    for i in range(14):
        for side in (-1, 1):
            sphere(f'hill{side}_{i}', (side * rnd.uniform(70, 110), -150 + i * 25 + rnd.uniform(-8, 8), -12),
                   rnd.uniform(16, 26), hill_m, C, parent=SCENERY, scale=(1.6, 1.2, 0.8), seg=16)
    trunk = mat('#3d3a37', fog=True)
    for i in range(70):
        side = rnd.choice((-1, 1))
        x = side * rnd.uniform(5.5, 32)
        y = rnd.uniform(-140, 140)
        h = rnd.uniform(4, 8)
        cyl(f'tree{i}', (x, y, -0.95), (x, y, -0.95 + h), 0.09 + h * 0.012, trunk, C, parent=SCENERY, seg=6)
        for b in range(5):
            z0 = -0.95 + h * rnd.uniform(0.35, 0.85)
            a = rnd.uniform(0, 2 * math.pi)
            L = rnd.uniform(1.0, 2.2)
            cyl(f'br{i}_{b}', (x, y, z0), (x + math.cos(a) * L, y + math.sin(a) * L, z0 + L * rnd.uniform(0.5, 1.0)),
                0.035, trunk, C, parent=SCENERY, seg=5)
    for i in range(30):  # sloupy u silnice
        side = 1 if i % 2 else -1
        x = side * 4.6
        y = -140 + i * 10
        cyl(f'pole{i}', (x, y, -0.95), (x, y, 5.5), 0.08, mat('#4a4642', fog=True), C, parent=SCENERY, seg=6)
    # jízda: krajina ubíhá dozadu (-Y) ~ 11 m/s
    key(SCENERY, 'location', 1, 0, 1)
    key(SCENERY, 'location', F_END, -11 * F_END / FPS, 1)
    for fc in fcurves(SCENERY):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'

def fcurves(ob):
    """F-křivky objektu (Blender 5 má akce po vrstvách)."""
    ad = ob.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, 'fcurves') and len(getattr(act, 'fcurves', [])):
        return list(act.fcurves)
    out = []
    for layer in getattr(act, 'layers', []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                out += list(cb.fcurves)
    return out

# ------------------------------------------------------------------ postavy
KIDS = {}

def kid(name, loc, rot_z, skin, top, pants, hair, scale=1.0, c='characters', face=True, sweater=False):
    root = empty(name, loc, c, rot=(0, 0, rot_z))
    root.scale = (scale,) * 3
    sk = mat(skin, 0.7)
    tm = mat(top, 0.9)
    pm = mat(pants, 0.85)
    # nohy
    for s in (-1, 1):
        box(f'{name}_thigh{s}', (s * 0.085, 0.14, 0.07), (0.115, 0.34, 0.12), pm, c, sub=1, parent=root)
        box(f'{name}_shin{s}', (s * 0.085, 0.3, -0.17), (0.1, 0.11, 0.4), pm, c, sub=1, parent=root)
        box(f'{name}_shoe{s}', (s * 0.085, 0.34, -0.38), (0.11, 0.22, 0.08), mat('#2a2b2f', 0.6), c, bevel=0.02, parent=root)
    # trup
    torso = box(f'{name}_torso', (0, -0.04, 0.28), (0.34, 0.22, 0.44), tm, c, sub=2, parent=root)
    torso.scale = (1.05, 1.0, 1.0)
    # ruce
    for s in (-1, 1):
        box(f'{name}_uarm{s}', (s * 0.2, -0.02, 0.32), (0.085, 0.09, 0.26), tm, c, sub=2, parent=root, rot=(0, s * 0.12, 0))
        box(f'{name}_farm{s}', (s * 0.17, 0.1, 0.2), (0.08, 0.26, 0.08), tm, c, sub=2, parent=root)
        sphere(f'{name}_hand{s}', (s * 0.15, 0.24, 0.2), 0.042, sk, c, parent=root)
    if hair == 'eli':  # kapuce na zádech
        box(f'{name}_hood', (0, -0.15, 0.5), (0.26, 0.12, 0.14), tm, c, sub=2, parent=root)
        for s in (-1, 1):
            cyl(f'{name}_cord{s}', (s * 0.04, 0.07, 0.45), (s * 0.045, 0.085, 0.3), 0.006, mat(THREAD, 0.6), c, parent=root, seg=6)
    if sweater:
        box(f'{name}_collar', (0, -0.03, 0.5), (0.16, 0.14, 0.04), mat('#6f7276', 0.9), c, sub=1, parent=root)
    cyl(f'{name}_neck', (0, -0.03, 0.47), (0, -0.03, 0.56), 0.045, sk, c, parent=root)
    head = empty(f'{name}_head', (0, -0.03, 0.66), c, parent=root)
    sphere(f'{name}_skull', (0, 0, 0), 0.135, sk, c, parent=head, scale=(1, 0.98, 1.06), seg=32)
    for s in (-1, 1):
        sphere(f'{name}_ear{s}', (s * 0.133, -0.005, -0.005), 0.03, sk, c, parent=head, scale=(0.5, 1, 1))
    sphere(f'{name}_nose', (0, 0.134, -0.02), 0.018, mat(skin, 0.6), c, parent=head, scale=(1, 0.8, 1))
    eyes = {}
    if face:
        for s in (-1, 1):
            sphere(f'{name}_eyew{s}', (s * 0.05, 0.112, 0.018), 0.034, mat(EYE_W, 0.35), c, parent=head, scale=(1, 0.55, 1.15))
        gaze = empty(f'{name}_gaze', (0, 0, 0), c, parent=head)
        for s in (-1, 1):
            sphere(f'{name}_pupil{s}', (s * 0.05, 0.128, 0.018), 0.019, mat(PUPIL, 0.2), c, parent=gaze, scale=(1, 0.5, 1.15))
            sphere(f'{name}_glint{s}', (s * 0.05 + 0.007, 0.137, 0.03), 0.005, mat('#ffffff', 0.2, emit=2.0), c, parent=gaze)
        brows = []
        for s in (-1, 1):
            b = box(f'{name}_brow{s}', (s * 0.052, 0.122, 0.07), (0.055, 0.02, 0.014), mat('#2a1d17', 0.8), c, bevel=0.005, parent=head)
            brows.append(b)
        lids = []
        for s in (-1, 1):  # horní víčko pro přimhouření
            lid = sphere(f'{name}_lid{s}', (s * 0.05, 0.113, 0.06), 0.036, sk, c, parent=head, scale=(1.05, 0.6, 0.45))
            lids.append(lid)
        mouth = sphere(f'{name}_mouth', (0, 0.124, -0.062), 0.022, mat('#4a2a24', 0.6), c, parent=head, scale=(1, 0.35, 0.28))
        eyes = dict(gaze=gaze, brows=brows, lids=lids, mouth=mouth)
    hm = mat('#2a1d17', 0.9)
    if hair == 'eli':  # tmavé kudrny, nízká silueta
        r = random.Random(3)
        for i in range(70):
            th = r.uniform(0, 2 * math.pi)
            ph = r.uniform(0.0, 1.25)
            v = Vector((math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph)))
            if v.y > 0.35 and v.z < 0.75:
                continue
            sphere(f'{name}_curl{i}', tuple(v * 0.135), r.uniform(0.032, 0.042), hm, c, parent=head, seg=10)
    elif hair == 'nina':  # culíky s korálky, vysoká silueta
        cap = sphere(f'{name}_hair', (0, -0.006, 0.012), 0.141, hm, c, parent=head, scale=(1, 1, 1.06), seg=32)
        cut_cap(cap, lambda x, y, z: not (y > 0.02 and z < 0.07))
        for s in (-1, 1):
            sphere(f'{name}_puff{s}', (s * 0.13, -0.02, 0.15), 0.068, hm, c, parent=head, seg=16)
            sphere(f'{name}_puff2{s}', (s * 0.19, -0.03, 0.22), 0.05, hm, c, parent=head, seg=16)
            for k, col in enumerate(('#7d4bb3', '#e8c547', '#3f8fd0')):
                sphere(f'{name}_bead{s}_{k}', (s * (0.12 + k * 0.018), 0.0, 0.08 - k * 0.012), 0.017, mat(col, 0.3), c, parent=head, seg=12)
    elif hair == 'theo':  # kulich, vlasy schované, brýle
        cm = mat('#3b4a63', 0.95)
        cap = sphere(f'{name}_beanie', (0, -0.004, 0.02), 0.146, cm, c, parent=head, scale=(1, 1, 1.08), seg=32)
        cut_cap(cap, lambda x, y, z: z > 0.055 or (y < -0.02 and z > -0.02))
        torus(f'{name}_band', (0, -0.004, 0.065), 0.143, 0.02, mat('#33405a', 0.95), c, parent=head)
        sphere(f'{name}_pom', (0, -0.01, 0.175), 0.04, mat('#c9c4b8', 0.95), c, parent=head, seg=12)
        gm = mat('#1c1c1f', 0.4)
        for s in (-1, 1):
            torus(f'{name}_rim{s}', (s * 0.05, 0.142, 0.018), 0.042, 0.006, gm, c, parent=head, rot=(math.radians(90), 0, 0))
            cyl(f'{name}_temple{s}', (s * 0.092, 0.135, 0.022), (s * 0.13, 0.0, 0.03), 0.004, gm, c, parent=head, seg=6)
        cyl(f'{name}_bridge', (-0.012, 0.15, 0.022), (0.012, 0.15, 0.022), 0.005, gm, c, parent=head, seg=6)
    elif hair == 'extra':
        col = rnd.choice(('#2a1d17', '#5a3b22', '#b08a4f', '#1c1c1c'))
        cap = sphere(f'{name}_hair', (0, -0.01, 0.015), 0.142, mat(col, 0.9), c, parent=head, scale=(1, 1, 1.05), seg=24)
        cut_cap(cap, lambda x, y, z: not (y > 0.03 and z < 0.06))
    KIDS[name] = dict(root=root, head=head, **eyes)
    return KIDS[name]

DRV = {}
DRV_LID, DRV_BROW = 0.038, 0.047   # víčka napůl přes oči, obočí nízko

def mirror():
    """Zpětné zrcátko natočené tak, aby Eli ze sedadla 14 viděl oči řidiče."""
    C = 'bus_interior'
    M = Vector(MIRROR)
    eyes = Vector((-0.6, Y_FRONT - 1.05 - 0.03 + 0.1, 0.6 + 0.93 + 0.02))
    n = ((eyes - M).normalized() + (Vector(EYE) - M).normalized()).normalized()
    rot = n.to_track_quat('Z', 'Y').to_euler()
    glass = box('mirror_glass', tuple(M), (0.5, 0.16, 0.01), mat('#eef1f2', 0.02, metal=1.0), C, rot=rot)
    frame = box('mirror_frame', tuple(M - n * 0.012), (0.54, 0.2, 0.02), mat('#1d1e21', 0.6), C, bevel=0.02, rot=rot)
    cyl('mirror_stem', tuple(M - n * 0.02 + Vector((0, 0.02, 0.08))), (M.x, M.y + 0.15, ROOF_H - 0.03), 0.014, mat('#1d1e21', 0.6), C)
    return glass

def driver():
    C = 'characters'
    yf = Y_FRONT
    root = empty('driver', (-0.6, yf - 1.05, 0.6), C)
    fl = mat(FLEECE, 0.95)
    sk = mat('#b48463', 0.7)
    torso = box('drv_torso', (0, -0.05, 0.38), (0.5, 0.3, 0.62), fl, C, bevel=0.09, parent=root)
    box('drv_collar', (0, -0.06, 0.74), (0.26, 0.2, 0.12), fl, C, bevel=0.03, parent=root)
    box('drv_zipper_line', (0, -0.205, 0.38), (0.48, 0.004, 0.012), mat('#24332f', 0.9), C, parent=root)
    for s in (-1, 1):
        box(f'drv_uarm{s}', (s * 0.29, 0.0, 0.48), (0.13, 0.14, 0.34), fl, C, sub=2, parent=root, rot=(0.5, 0, s * -0.1))
        box(f'drv_farm{s}', (s * 0.23, 0.26, 0.42), (0.11, 0.34, 0.11), fl, C, sub=2, parent=root, rot=(-0.35, 0, s * 0.25))
        sphere(f'drv_hand{s}', (s * 0.17, 0.43, 0.47), 0.05, sk, C, parent=root)
    cyl('drv_neck', (0, -0.04, 0.68), (0, -0.04, 0.8), 0.06, sk, C, parent=root)
    head = empty('drv_head', (0, -0.03, 0.93), C, parent=root)
    sphere('drv_skull', (0, 0, 0), 0.115, sk, C, parent=head, scale=(1, 1.05, 1.12), seg=32)
    for s in (-1, 1):
        sphere(f'drv_ear{s}', (s * 0.115, -0.01, 0.0), 0.028, sk, C, parent=head, scale=(0.5, 1, 1))
    hair = sphere('drv_hair', (0, -0.008, 0.02), 0.12, mat('#2b2622', 0.95), C, parent=head, scale=(1, 1.05, 1.1), seg=32)
    cut_cap(hair, lambda x, y, z: (z > 0.058) or (y < -0.03 and z > -0.07))
    sphere('drv_nose', (0, 0.124, -0.015), 0.02, mat('#a87a5a', 0.6), C, parent=head, scale=(0.9, 0.9, 1.2))
    # záporák: úzký křivý úšklebek, svraštělé obočí do V, těžká víčka, kruhy pod očima, oči bez odlesku
    sphere('drv_mouth', (0.008, 0.113, -0.07), 0.026, mat('#4a2a22', 0.6), C, parent=head, scale=(1.15, 0.3, 0.1)).rotation_euler = (0, -0.18, 0)
    for s in (-1, 1):
        sphere(f'drv_eyew{s}', (s * 0.043, 0.1, 0.018), 0.029, mat('#e4ddcf', 0.35), C, parent=head, scale=(1, 0.55, 1.0))
        sphere(f'drv_bag{s}', (s * 0.044, 0.101, -0.006), 0.03, mat('#5f4a40', 0.7), C, parent=head, scale=(0.95, 0.5, 0.28))
        sphere(f'drv_lid{s}', (s * 0.043, 0.1, DRV_LID), 0.031, sk, C, parent=head, scale=(1.05, 0.62, 0.42))
        box(f'drv_brow{s}', (s * 0.045, 0.114, DRV_BROW), (0.058, 0.022, 0.018), mat('#1c1916', 0.8), C, bevel=0.006, parent=head,
            rot=(0, -s * 0.38, 0))
    gaze = empty('drv_gaze', (0, 0, 0), C, parent=head)
    for s in (-1, 1):
        sphere(f'drv_pupil{s}', (s * 0.043, 0.114, 0.012), 0.013, mat('#0b0b0c', 0.2), C, parent=gaze, scale=(1, 0.5, 1.0))
    DRV['gaze'], DRV['head'] = gaze, head
    # vyšívka PRICE na zádech
    ty = -0.205 - 0.002
    emb = empty('embroidery', (0, ty, 0.55), C, parent=root)
    text('price', 'PRICE', (0, -0.002, 0), 0.085, mat(THREAD, 0.7), C, parent=emb, spacing=1.15,
         rot=(math.radians(90), 0, 0))
    # prošitý rámeček (čárkovaný)
    W, H = 0.34, 0.12
    per = 2 * (W + H)
    n = 46
    for i in range(n):
        d = per * i / n
        if d < W: x, z, horiz = -W / 2 + d, H / 2, True
        elif d < W + H: x, z, horiz = W / 2, H / 2 - (d - W), False
        elif d < 2 * W + H: x, z, horiz = W / 2 - (d - W - H), -H / 2, True
        else: x, z, horiz = -W / 2, -H / 2 + (d - 2 * W - H), False
        box(f'stitch{i}', (x, -0.002, z), (0.012 if horiz else 0.004, 0.004, 0.004 if horiz else 0.012), mat(THREAD, 0.7), C, parent=emb)
    box('patch', (0, 0.0, 0), (W + 0.03, 0.002, H + 0.03), mat('#26352f', 0.95), C, parent=emb)
    return root, head

# ------------------------------------------------------------------ rekvizity
def props():
    C = 'props'
    bag_cols = ('#3e5c86', '#8a6d3b', '#6e3b4f', '#4d6b5e', '#5d5f8a')
    # batohy a bundy
    box('bag_eli', (-1.0, ROWS[0] + 0.02, 0.66), (0.3, 0.18, 0.38), mat('#3e5c86', 0.85), C, sub=2)
    box('bag_eli_pocket', (-1.0, ROWS[0] + 0.12, 0.6), (0.22, 0.06, 0.16), mat('#34507a', 0.85), C, sub=2)
    box('bag_nina', (1.02, ROWS[0] + 0.05, 0.64), (0.28, 0.17, 0.34), mat('#e0c27a', 0.85), C, sub=2)
    for i, y in enumerate(ROWS[3:9]):
        side = -1 if i % 2 else 1
        if i % 3 == 1:
            continue
        box(f'bag{i}', (side * rnd.uniform(0.85, 1.0), y + 0.0, 0.65), (0.28, 0.18, 0.34), mat(bag_cols[i % 5], 0.85), C, sub=2)
    # bunda přes opěradlo
    box('jacket_over', (0.55, ROWS[2] - 0.2, 1.14), (0.45, 0.2, 0.12), mat('#6d6a58', 0.9), C, sub=2)
    box('jacket_hang', (0.55, ROWS[2] - 0.29, 0.95), (0.42, 0.06, 0.4), mat('#6d6a58', 0.9), C, sub=2)

STRAPS = []
def straps():
    C = 'props'
    for side, y in ((1, -2.3), (-1, -0.65), (1, 1.0), (-1, 2.6)):
        pivot = empty(f'strap{y}', (side * 0.62, y, 1.84), C)
        box(f'strap_band{y}', (0, 0, -0.14), (0.035, 0.008, 0.28), mat('#2c2e31', 0.7), C, parent=pivot)
        torus(f'strap_ring{y}', (0, 0, -0.33), 0.06, 0.012, mat('#2c2e31', 0.5), C, parent=pivot, rot=(math.radians(90), 0, 0))
        STRAPS.append(pivot)

# ------------------------------------------------------------------ obsazení
def cast():
    # ELI: 14, poslední řada vlevo u okna (bus +Y = dopředu, vlevo = -X)
    eli = kid('eli', (-0.8, ROWS[0] + 0.02, 0.52), 0, '#7a4a2e', '#5f9a4e', '#3b4252', 'eli', scale=1.15)
    # NINA: poslední řada vpravo
    nina = kid('nina', (0.6, ROWS[0] + 0.02, 0.52), 0.1, '#c58c63', '#b8363d', '#2e3442', 'nina', scale=1.12)
    # THEO: předposlední řada vlevo, sedí bokem do uličky a otáčí se dozadu
    # (otočený čelem dozadu, klečí na sedačce a kouká přes opěradlo na Eliho)
    theo = kid('theo', (-0.66, ROWS[1] + 0.08, 0.7), math.radians(-160), '#e7bf9f', '#8a8e93', '#34383f', 'theo', sweater=True, scale=1.12)
    theo['head'].rotation_euler = (0.12, 0, math.radians(-12))
    for ob in bpy.data.objects:  # nohy jsou za opěradlem
        if ob.name.startswith(('theo_thigh', 'theo_shin', 'theo_shoe')):
            ob.hide_render = True
    # Eli je kamera (POV): tělo schované, vidět jsou jen rukávy a ruce na opěradle
    for ob in bpy.data.objects:
        if ob.name == 'eli' or ob.name.startswith('eli_'):
            ob.hide_render = True
    hood, sk = mat('#5f9a4e', 0.9), mat('#7a4a2e', 0.7)
    for i, (sh, hand) in enumerate((((-0.24, -4.3, 0.98), (-0.4, -3.9, 1.13)), ((-0.95, -4.3, 0.98), (-0.78, -3.9, 1.13)))):
        cyl(f'pov_sleeve{i}', sh, hand, 0.05, hood, 'characters')
        sphere(f'pov_hand{i}', hand, 0.047, sk, 'characters', scale=(1.1, 1.0, 0.8))
    # statisté vepředu (bez obličeje, budou rozostření)
    tops = ('#5b6f8f', '#8b7355', '#6b4f6b', '#4f6f6a', '#9a8f7a', '#5f5a7a', '#7a5a4f')
    spots = []
    for r in range(2, 10):
        for side in (-1, 1):
            if rnd.random() < 0.82:
                x = rnd.uniform(0.82, 0.95) if side < 0 else rnd.uniform(0.5, 0.92)
                spots.append((side * x, r))
    for i, (x, r) in enumerate(spots):
        k = kid(f'extra{i}', (x, ROWS[r] + 0.02, 0.52), rnd.uniform(-0.6, 0.6),
                rnd.choice(('#7a4a2e', '#c58c63', '#e7bf9f', '#a8714f')), tops[i % len(tops)], '#3a3f4a', 'extra',
                c='extras', face=False, scale=rnd.uniform(0.92, 1.05))
        KIDS[f'extra{i}']['phase'] = rnd.uniform(0, 6)
    return eli, nina, theo

# ------------------------------------------------------------------ animace postav
def t(f):
    return (f - 1) / FPS

def animate_faces(eli, nina, theo):
    g = eli['gaze']
    # A: Eli upřeně kouká dopředu přes opěradla; C: pohled se zaostří k řidiči
    for f, rx, rz in ((1, 0.02, -0.12), (CUT_C, 0.02, -0.12), (CUT_C + 9, 0.05, 0.02), (F_END, 0.05, 0.02)):
        key(g, 'rotation_euler', f, rx, 0)
        key(g, 'rotation_euler', f, rz, 2)
    for s, b in zip((-1, 1), eli['brows']):
        # klid → stažené obočí (přimhouření) v záběru C
        for f, rz, z in ((1, 0.0, 0.07), (CUT_C + 6, 0.0, 0.07), (CUT_C + 16, s * 0.32, 0.058), (F_END, s * 0.34, 0.056)):
            key(b, 'rotation_euler', f, rz, 1)
            key(b, 'location', f, z, 2)
    for lid in eli['lids']:
        for f, z in ((1, 0.064), (CUT_C + 6, 0.064), (CUT_C + 16, 0.05), (F_END, 0.049)):
            key(lid, 'location', f, z, 2)
    # mrknutí Eliho v záběru A
    for lid in eli['lids']:
        for f, z in ((14, 0.064), (16, 0.025), (18, 0.064)):
            key(lid, 'location', f, z, 2)
    # Nina zvědavě nakloněná, pohled dopředu
    key(nina['gaze'], 'rotation_euler', 1, -0.05, 2)
    key(nina['head'], 'rotation_euler', 1, -0.12, 1)
    for s, b in zip((-1, 1), nina['brows']):
        key(b, 'location', 1, 0.085, 2)
        key(b, 'rotation_euler', 1, -s * 0.15, 1)
    # Theo znuděný: přivřené oči, kouká na Eliho
    for lid in theo['lids']:
        key(lid, 'location', 1, 0.052, 2)
    key(theo['gaze'], 'rotation_euler', 1, 0.0, 2)
    key(theo['gaze'], 'rotation_euler', 1, -0.06, 0)
    # řidič: oči na silnici → ve 3,2 s přímo do zrcátka (na Eliho). Nic jiného se nehne.
    g = DRV['gaze']
    for f, rx, rz in ((1, -0.02, 0.0), (96, -0.02, 0.0), (104, 0.05, -0.09), (F_END, 0.05, -0.09)):
        key(g, 'rotation_euler', f, rx, 0)
        key(g, 'rotation_euler', f, rz, 2)
    for f, z in ((1, DRV_BROW), (97, DRV_BROW), (104, DRV_BROW - 0.006), (F_END, DRV_BROW - 0.007)):  # obočí se stáhne
        for s in (-1, 1):
            key(bpy.data.objects[f'drv_brow{s}'], 'location', f, z, 2)
    for f, z in ((1, DRV_LID), (89, DRV_LID), (91, 0.012), (93, DRV_LID), (104, DRV_LID - 0.004), (F_END, DRV_LID - 0.004)):  # mrknutí, pak přimhouří
        for s in (-1, 1):
            key(bpy.data.objects[f'drv_lid{s}'], 'location', f, z, 2)
    key(theo['mouth'], 'scale', 1, 1.3, 0)

def bus_motion():
    """Houpání postav a popruhů – autobus je v pohybu."""
    for f in range(1, F_END + 1, 2):
        tt = t(f)
        bump = sum(math.exp(-((tt - b) * 9) ** 2) for b in (0.9, 2.45))
        for i, p in enumerate(STRAPS):
            p.rotation_euler = (0.18 * math.sin(tt * 2.4 + i) + 0.25 * bump, 0.08 * math.sin(tt * 1.7 + i * 2), 0)
            p.keyframe_insert('rotation_euler', frame=f)
    # hlavy statistů: povídají si, kývají se
    for name, k in KIDS.items():
        ph = k.get('phase', 0.0)
        base = Euler(k['head'].rotation_euler)
        z0 = k['root'].location[2]
        for f in range(1, F_END + 1, 3):
            tt = t(f)
            bump = sum(math.exp(-((tt - b) * 9) ** 2) for b in (0.9, 2.45))
            k['root'].location[2] = z0 + 0.012 * bump + 0.003 * math.sin(tt * 9 + ph)
            k['root'].keyframe_insert('location', index=2, frame=f)
            amp = 0.12 if name.startswith('extra') else 0.025
            k['head'].rotation_euler = (base.x + amp * 0.4 * math.sin(tt * 3.1 + ph), base.y,
                                        base.z + amp * math.sin(tt * 1.3 + ph))
            k['head'].keyframe_insert('rotation_euler', frame=f)

# ------------------------------------------------------------------ kamera
def ease_out(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3

def ease_io(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)

def look(cam, loc, target, roll=0.0):
    d = Vector(target) - Vector(loc)
    q = d.to_track_quat('-Z', 'Y')
    e = q.to_euler()
    cam.location = loc
    cam.rotation_euler = e
    cam.rotation_euler.rotate_axis('Z', roll)

def build_camera(drv_head):
    cam_d = bpy.data.cameras.new('cam')
    cam = bpy.data.objects.new('cam', cam_d)
    coll('camera_rig').objects.link(cam)
    bpy.context.scene.camera = cam
    cam_d.sensor_fit = 'VERTICAL'
    cam_d.sensor_height = 24
    cam_d.dof.use_dof = True
    cam_d.clip_start = 0.02
    cam_d.clip_end = 400
    price = Vector((-0.6, Y_FRONT - 1.05 - 0.21, 0.6 + 0.55))
    eli_head = Vector((-0.8, ROWS[0] - 0.015, 0.52 + 0.69 * 1.15))
    for f in range(1, F_END + 1):
        tt = t(f)
        bump = sum(math.exp(-((tt - b) * 9) ** 2) for b in (0.9, 2.45))
        sway = Vector((0.006 * math.sin(tt * 2.1) + 0.003 * math.sin(tt * 5.3),
                       0, 0.005 * math.sin(tt * 3.7 + 1) + 0.015 * bump))
        roll = 0.006 * math.sin(tt * 1.6) + 0.004 * math.sin(tt * 4.1) + 0.01 * bump
        eye = Vector(EYE) + Vector((0.004 * math.sin(tt * 1.9), 0, 0.006 * math.sin(tt * 2.6)))  # dech
        if f < CUT_B:   # A: POV dopředu uličkou, pohled sjede z Thea na řidiče
            u = ease_io((f - 1) / (CUT_B - 1))
            loc = eye
            tgt = Vector((-0.6 + 0.2 * u, 4.0, 1.12 + 0.06 * u))
            lens, fd, fs = 15.5, 3.0 + 4 * u, 4.0
        elif f < CUT_C:  # B: zaostření na záda řidiče, PRICE
            u = (f - CUT_B) / (CUT_C - 1 - CUT_B)
            e = ease_out(u * 1.08)
            loc = eye + Vector((0.06 * e, 0.12 * e, 0.02 * e))
            tgt = Vector((-0.4, 4.0, 1.18)).lerp(price, e)
            lens = 15.5 + 82 * e
            fd = (loc - price).length
            fs = 2.8
        else:           # C: zpětné zrcátko, oči řidiče
            u = (f - CUT_C) / (F_END - CUT_C)
            loc = eye + Vector((0.06, 0.12, 0.02))
            tgt = Vector(MIRROR) + Vector((0.0, 0, -0.005))
            lens = 205 + 20 * ease_io(u)
            sway = sway * 0.4
            roll = roll * 0.4
            fd = (loc - Vector(MIRROR)).length + 0.75
            fs = 16.0
        look(cam, loc + sway, tgt, roll)
        cam_d.lens = lens
        cam_d.dof.focus_distance = fd
        cam_d.dof.aperture_fstop = fs
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_euler', frame=f)
        cam_d.keyframe_insert('lens', frame=f)
        cam_d.dof.keyframe_insert('focus_distance', frame=f)
        cam_d.dof.keyframe_insert('aperture_fstop', frame=f)
    for ob in (cam, cam_d):
        for fc in fcurves(ob):
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'
    return cam

# ------------------------------------------------------------------ světla a render
def lighting(sc):
    C = 'lighting'
    w = bpy.data.worlds.new('world')
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = hexc('#b9c0c2')
    bg.inputs['Strength'].default_value = 1.0
    def area(name, loc, rot, size, energy, col='#ffffff', sx=None):
        d = bpy.data.lights.new(name, 'AREA')
        d.energy = energy
        d.size = size
        if sx:
            d.shape = 'RECTANGLE'
            d.size_y = sx
        d.color = hexc(col)[:3]
        ob = bpy.data.objects.new(name, d)
        coll(C).objects.link(ob)
        ob.location = loc
        ob.rotation_euler = rot
        return ob
    # okenní světlo z obou stran (měkké, ranní)
    for side in (-1, 1):
        area(f'win{side}', (side * 1.9, 0, 1.15), (0, side * math.radians(90), 0), 11, 900, '#dfe6ea', sx=0.9)
    area('ceiling', (0, 0, 1.9), (0, 0, 0), 9, 380, '#fff4e0', sx=1.4)
    area('windshield', (0, Y_FRONT + 1.2, 1.4), (math.radians(90), 0, 0), 2.4, 260, '#e6ecef')
    area('back', (0, Y_BACK - 1.0, 1.3), (math.radians(-90), 0, 0), 2.0, 160, '#e6ecef')
    # měkké „klíčové“ světlo na Eliho obličej (záběr C)
    area('eli_key', (-0.3, ROWS[0] + 1.3, 1.5), (math.radians(-70), 0, math.radians(200)), 0.8, 18, '#fff1dc')

def render_settings(sc):
    if TOON:
        return render_toon(sc)
    r = sc.render
    r.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = int(arg('--samples', 24))
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.05
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 2
    sc.cycles.transparent_max_bounces = 2
    sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 0.0
    r.resolution_x, r.resolution_y = 1080, 1920
    r.resolution_percentage = int(arg('--scale', 100))
    r.film_transparent = False
    r.use_motion_blur = True
    r.motion_blur_shutter = 0.35
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.view_settings.exposure = 0.15
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_depth = '8'

def render_toon(sc):
    r = sc.render
    r.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = int(arg('--samples', 6))
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 2
    sc.cycles.diffuse_bounces = 1
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 0
    sc.cycles.transparent_max_bounces = 4
    sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    r.resolution_x, r.resolution_y = 1080, 1920
    r.resolution_percentage = int(arg('--scale', 100))
    r.film_transparent = False
    r.use_motion_blur = False
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = 0.0
    if sc.camera:
        sc.camera.data.dof.use_dof = False
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_depth = '8'

def build():
    sc = reset()
    build_bus()
    build_outside()
    props()
    straps()
    eli, nina, theo = cast()
    _, drv_head = driver()
    mirror()
    animate_faces(eli, nina, theo)
    bus_motion()
    build_camera(drv_head)
    lighting(sc)
    if TOON:
        toon_outlines(float(arg('--outline', 0.008)))
    render_settings(sc)
    return sc

if __name__ == '__main__':
    sc = build()
    if '--save' in argv:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'scene.blend'))
    fr = arg('--frames', None)
    if fr:
        if ',' in fr:
            frames = [int(x) for x in fr.split(',')]
        else:
            a, b = (fr.split('-') + [fr])[:2]
            frames = range(int(a), int(b) + 1)
        os.makedirs(OUT, exist_ok=True)
        for f in frames:
            sc.frame_set(f)
            sc.render.filepath = os.path.join(OUT, f'f{f:04d}.png')
            bpy.ops.render.render(write_still=True)
            print('frame', f, flush=True)
