"""SEAT 14 – díl 1 „The Porch Light“, celé video 180 s v kresleném stylu (bpy, Cycles CPU).

/tmp/bv/bin/python ep1.py [--shots 1-25] [--scale 60] [--out frames_ep1] [--test]
Bere set autobusu a postavy z ../preview_4s/build_scene.py (styl toon), přidá set III. dějství
(cesta, autobus zvenku, tmavý dům, dům se světlem, žena ve dveřích) a 25 záběrů podle beat sheetu
episodes/seat-14-part-1-the-porch-light.md. Snímky 15 fps; statické záběry se renderují jednou.
Notifikace, titulky a zvuk dělá compose_ep1.py.
--test vyrenderuje jen prostřední snímek každého záběru (kontrolní list).
"""
import sys, os, math, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'preview_4s'))
if '--style' not in sys.argv:
    sys.argv += ['--style', 'toon']
import build_scene as B
import bpy
from mathutils import Vector

FPS = 15
OUT = B.arg('--out', os.path.join(HERE, 'frames_ep1'))
G = -0.95                      # výška terénu venku
EYE = Vector(B.EYE)
YF, YB = B.Y_FRONT, B.Y_BACK

def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)

def ramp(t, a, b):
    return ease((t - a) / (b - a)) if b > a else float(t >= a)

# ------------------------------------------------------------------ set III. dějství
def ext_bus():
    C = 'act3'
    r = B.empty('xbus', (0, 0, 0), C)
    Y, BK, GL = B.mat(B.YELLOW, 0.6), B.mat('#1d1e21', 0.6), B.mat('#3b4448', 0.4)
    B.box('xb_body', (0, 0, 0.72), (2.5, 11.2, 2.6), Y, C, bevel=0.12, parent=r)
    for s in (-1, 1):
        B.box(f'xb_win{s}', (s * 1.255, -0.3, 1.25), (0.02, 9.2, 0.7), GL, C, parent=r)
        B.box(f'xb_strip{s}', (s * 1.255, 0, 0.5), (0.02, 11.0, 0.06), BK, C, parent=r)
        for y in (-3.6, 3.4):
            B.cyl(f'xb_wh{s}{y}', (s * 1.08, y, -0.45), (s * 1.3, y, -0.45), 0.5, BK, C, parent=r, seg=20)
        B.box(f'xb_tail{s}', (s * 0.95, -5.61, 0.3), (0.22, 0.02, 0.22), B.mat('#b0262a', 0.5), C, parent=r)
    B.box('xb_back_win', (0, -5.61, 1.25), (1.9, 0.02, 0.62), GL, C, parent=r)
    B.box('xb_front_win', (0, 5.61, 1.3), (2.2, 0.02, 0.8), GL, C, parent=r)
    B.box('xb_bumper', (0, -5.65, -0.35), (2.5, 0.12, 0.2), BK, C, parent=r)
    B.box('xb_bumper_f', (0, 5.65, -0.35), (2.5, 0.12, 0.2), BK, C, parent=r)
    B.box('xb_door_open', (1.256, 4.4, 0.55), (0.02, 0.9, 1.9), B.mat('#17181a', 0.6), C, parent=r)
    for i in range(5):  # siluety dětí za zadním oknem
        B.sphere(f'xb_kid{i}', (-0.8 + i * 0.4, -5.2, 1.15 + 0.06 * (i % 2)), 0.13, B.mat('#2c3236', 0.8), C, parent=r)
    return r

def house(name, x, y, lit):
    """Dům čelem k silnici (-X). Přední stěna s otvorem dveří, za ní chodba a tělo domu."""
    C = 'act3'
    wall, roof = B.mat('#cdc4b2' if lit else '#9a958c', 0.9), B.mat('#4a4440', 0.8)
    win = B.mat('#ffcf7a', emit=1.0) if lit else B.mat('#2b2f33', 0.5)
    H, W, D = 3.0, 9.0, 7.0
    fx = x                                   # čelní stěna
    for part, (yy, ww) in {'l': (y - 2.6, 3.8), 'r': (y + 2.6, 3.8)}.items():
        B.box(f'{name}_front{part}', (fx, yy, G + H / 2), (0.14, ww, H), wall, C)
    B.box(f'{name}_front_top', (fx, y, G + 2.55), (0.14, 1.4, 0.9), wall, C)
    B.box(f'{name}_body', (fx + 1.2 + D / 2, y, G + H / 2), (D, W, H), wall, C)
    for s in (-1, 1):
        B.box(f'{name}_side{s}', (fx + 0.6, y + s * (W / 2 - 0.07), G + H / 2), (1.2, 0.14, H), wall, C)
    v = [(fx - 0.5, y - W / 2 - 0.4, G + H), (fx - 0.5, y + W / 2 + 0.4, G + H), (fx + D + 1.7, y + W / 2 + 0.4, G + H),
         (fx + D + 1.7, y - W / 2 - 0.4, G + H), (fx + (D + 1.2) / 2, y - W / 2 - 0.4, G + H + 2.2), (fx + (D + 1.2) / 2, y + W / 2 + 0.4, G + H + 2.2)]
    B.mesh_ob(f'{name}_roof', v, [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)], roof, C)
    for yy in (y - 2.8, y + 2.8):
        B.box(f'{name}_win{yy}', (fx - 0.08, yy, G + 1.7), (0.04, 1.3, 1.1), win, C)
        B.box(f'{name}_winf{yy}', (fx - 0.06, yy, G + 1.7), (0.04, 1.45, 1.25), B.mat('#efebe2', 0.8), C)
    B.box(f'{name}_hall', (fx + 1.12, y, G + 1.1), (0.08, 1.3, 2.2), B.mat('#f2b660' if lit else '#2a2c2e', emit=1.0), C)
    hinge = B.empty(f'{name}_hinge', (fx - 0.02, y - 0.6, 0), C)
    B.box(f'{name}_door', (0, 0.6, G + 1.05), (0.07, 1.2, 2.1), B.mat('#5a3a2a', 0.8), C, bevel=0.01, parent=hinge)
    B.sphere(f'{name}_knob', (-0.05, 1.05, G + 1.0), 0.03, B.mat('#c9a24a', 0.4), C, parent=hinge)
    # veranda
    B.box(f'{name}_porch', (fx - 1.0, y, G + 0.12), (2.0, 4.0, 0.24), B.mat('#8a7a66', 0.9), C)
    B.box(f'{name}_step', (fx - 2.2, y, G + 0.06), (0.5, 1.6, 0.12), B.mat('#8a7a66', 0.9), C)
    for s in (-1, 1):
        B.box(f'{name}_post{s}', (fx - 1.9, y + s * 1.8, G + 1.3), (0.12, 0.12, 2.3), B.mat('#efebe2', 0.8), C)
    B.box(f'{name}_proof', (fx - 1.0, y, G + 2.5), (2.2, 4.2, 0.12), roof, C)
    if lit:
        B.sphere(f'{name}_lamp', (fx - 0.1, y + 0.95, G + 2.1), 0.09, B.mat('#ffe09a', emit=1.0), C)
        B.box(f'{name}_bell', (fx - 0.08, y + 0.85, G + 1.25), (0.03, 0.06, 0.08), B.mat('#d8d2c2', 0.5), C)
    return hinge

def woman(loc, rot_z):
    """Žena ve dveřích: stejná fleecová bunda depa jako řidič. Klidná, usměvavá."""
    C = 'act3'
    r = B.empty('woman', loc, C, rot=(0, 0, rot_z))
    fl, sk, hair = B.mat(B.FLEECE, 0.95), B.mat('#d9a882', 0.7), B.mat('#5a3d2b', 0.9)
    for s in (-1, 1):
        B.box(f'w_leg{s}', (s * 0.1, 0, 0.42), (0.14, 0.15, 0.84), B.mat('#2f3138', 0.85), C, sub=1, parent=r)
        B.box(f'w_uarm{s}', (s * 0.26, 0, 1.18), (0.11, 0.12, 0.34), fl, C, sub=2, parent=r)
        B.box(f'w_farm{s}', (s * 0.27, 0.02, 0.9), (0.1, 0.1, 0.3), fl, C, sub=2, parent=r)
        B.sphere(f'w_hand{s}', (s * 0.27, 0.03, 0.72), 0.045, sk, C, parent=r)
    B.box('w_torso', (0, 0, 1.1), (0.44, 0.26, 0.62), fl, C, sub=2, parent=r)
    B.box('w_zip', (0, 0.135, 1.1), (0.012, 0.004, 0.58), B.mat('#24332f', 0.9), C, parent=r)
    B.box('w_patch', (0.11, 0.135, 1.27), (0.1, 0.004, 0.05), B.mat(B.THREAD, 0.7), C, parent=r)
    B.cyl('w_neck', (0, 0, 1.4), (0, 0, 1.5), 0.05, sk, C, parent=r)
    h = B.empty('w_head', (0, 0.0, 1.62), C, parent=r)
    B.sphere('w_skull', (0, 0, 0), 0.115, sk, C, parent=h, scale=(1, 1.02, 1.12), seg=32)
    cap = B.sphere('w_hair', (0, -0.01, 0.02), 0.125, hair, C, parent=h, scale=(1.05, 1.05, 1.1), seg=32)
    B.cut_cap(cap, lambda x, y, z: z > 0.04 or y < -0.02)
    B.box('w_hair_back', (0, -0.08, -0.05), (0.24, 0.08, 0.2), hair, C, sub=2, parent=h)
    B.sphere('w_nose', (0, 0.12, -0.015), 0.017, B.mat('#c8946e', 0.6), C, parent=h)
    m = B.sphere('w_mouth', (0, 0.108, -0.062), 0.03, B.mat('#8a3b3b', 0.6), C, parent=h, scale=(1.2, 0.3, 0.1))
    for s in (-1, 1):
        B.sphere(f'w_eyew{s}', (s * 0.042, 0.098, 0.02), 0.026, B.mat(B.EYE_W, 0.35), C, parent=h, scale=(1, 0.55, 0.9))
        B.sphere(f'w_pupil{s}', (s * 0.042, 0.111, 0.018), 0.014, B.mat(B.PUPIL, 0.2), C, parent=h, scale=(1, 0.5, 1.1))
        B.box(f'w_brow{s}', (s * 0.043, 0.108, 0.058), (0.048, 0.015, 0.01), hair, C, bevel=0.004, parent=h, rot=(0, s * 0.06, 0))
        B.sphere(f'w_cheek{s}', (s * 0.062, 0.088, -0.03), 0.022, B.mat('#e0a088', 0.7), C, parent=h, scale=(1, 0.5, 0.7))
    return r, h, m

def sign(y):
    """Cedule SCHOOL → (doprava), kterou autobus mine. Rodič = ubíhající krajina."""
    C = 'outside'
    p = B.empty('sign', (-4.3, y, 0), C, parent=B.SCENERY)
    B.cyl('sign_pole', (0, 0, G), (0, 0, 1.6), 0.05, B.mat('#8c9094', 0.5), C, parent=p)
    B.box('sign_board', (0, 0, 1.7), (0.06, 1.6, 0.6), B.mat('#2f6b3a', 0.6), C, parent=p)
    B.text('sign_txt', 'SCHOOL', (0.04, 0.12, 1.66), 0.26, B.mat('#f2efe6', 0.6), C, parent=p,
           rot=(math.radians(90), 0, math.radians(90)))
    B.mesh_ob('sign_arrow', [(0.04, -0.55, 1.55), (0.04, -0.55, 1.85), (0.04, -0.75, 1.7)], [(0, 1, 2)], B.mat('#f2efe6', 0.6), C, parent=p)

def pov_rigs(cam):
    """Telefon v rukou, kapuce a volná ruka – vše přilepené ke kameře (souřadnice kamery: -Z dopředu, +Y nahoru)."""
    sk, sl = B.mat('#7a4a2e', 0.7), B.mat('#5f9a4e', 0.9)
    ph = B.empty('phone_rig', (0, -0.08, -0.3), 'phone', parent=cam, rot=(0.3, 0, 0))
    parts = [B.box('ph_body', (0, 0, 0), (0.07, 0.145, 0.009), B.mat('#1a1c1f', 0.4), 'phone', bevel=0.004, parent=ph),
             B.box('ph_screen', (0, 0.004, 0.0048), (0.062, 0.122, 0.001), B.mat('#cfe0e6', emit=1.0), 'phone', parent=ph)]
    for s in (-1, 1):
        parts.append(B.sphere(f'ph_hand{s}', (s * 0.04, -0.045, -0.006), 0.026, sk, 'phone', parent=ph, scale=(1, 1.4, 0.8)))
        parts.append(B.cyl(f'ph_sleeve{s}', (s * 0.045, -0.075, -0.012), (s * 0.12, -0.25, 0.08), 0.03, sl, 'phone', parent=ph))
    for o in parts:
        o['ol'] = 0.0012
    hood = B.torus('hood_rim', (0, 0.2, -0.05), 0.12, 0.03, B.mat('#4f8a40', 0.9), 'hood', parent=cam)
    hood['ol'] = 0.002
    hand = B.empty('bell_rig', (0.05, -0.15, -0.25), 'hand', parent=cam)
    for o in (B.sphere('bell_hand', (0, 0, 0), 0.028, sk, 'hand', parent=hand, scale=(1, 1, 1.4)),
              B.cyl('bell_sleeve', (0, 0, 0.03), (0.06, -0.06, 0.25), 0.032, sl, 'hand', parent=hand)):
        o['ol'] = 0.0015
    return ph, hood, hand

def headphones(head):
    m = B.mat('#222326', 0.5)
    B.torus('nina_band', (0, 0, 0.02), 0.145, 0.012, m, 'characters', parent=head, rot=(0, math.radians(90), 0))
    for s in (-1, 1):
        B.sphere(f'nina_cup{s}', (s * 0.14, 0, 0.0), 0.045, m, 'characters', parent=head, scale=(0.55, 1, 1))

def door_hinge():
    names = [o.name for o in bpy.data.objects if o.name.startswith(('door', 'lever'))]
    bpy.context.view_layer.update()
    h = B.empty('back_hinge', (-0.37, YB - 0.02, 0), 'bus_interior')
    bpy.context.view_layer.update()
    for n in names:
        o = bpy.data.objects[n]
        mw = o.matrix_world.copy()
        o.parent = h
        o.matrix_world = mw
    return h

# ------------------------------------------------------------------ stavba
def build():
    sc = B.reset()
    B.build_bus(); B.build_outside(); B.props(); B.straps()
    B.cast(); B.driver(); B.mirror()
    B.animate_faces(B.KIDS['eli'], B.KIDS['nina'], B.KIDS['theo'])
    B.bus_motion()
    B.build_camera(B.DRV['head'])
    B.lighting(sc)
    sign(80)
    S['xbus'] = ext_bus()
    house('dark', 10.0, 26.0, False)
    S['hinge'] = house('lit', 12.0, 60.0, True)
    S['woman'], S['w_head'], S['w_mouth'] = woman((12.7, 60.0, G), math.radians(90))
    S['phone'], S['hood'], S['hand'] = pov_rigs(sc.camera)
    headphones(B.KIDS['nina']['head'])
    S['bdoor'] = door_hinge()
    for o in list(bpy.data.objects):  # stromy, které by stály v domech nebo na cestě
        if o.name.startswith(('tree', 'br')) and o.type == 'MESH':
            p = o.matrix_world.translation if o.name.startswith('tree') else None
            if p is None:
                continue
            if 5.0 < p.x < 26 and 0 < p.y < 75:
                for q in [o] + [bpy.data.objects[n] for n in [f'br{o.name[4:]}_{b}' for b in range(5)] if n in bpy.data.objects]:
                    q.hide_render = True
    B.toon_outlines(float(B.arg('--outline', 0.008)))
    B.render_settings(sc)
    return sc

S = {}

# ------------------------------------------------------------------ pomocníci pro záběry
INT = ('bus_interior', 'characters', 'extras', 'props')
def vis(interior=True, phone=False, hood=False, hand=False):
    for n in INT:
        B.COLL[n].hide_render = not interior
    B.COLL['act3'].hide_render = interior
    B.COLL['phone'].hide_render = not phone
    B.COLL['hood'].hide_render = not hood
    B.COLL['hand'].hide_render = not hand
    for n in ('pov_sleeve0', 'pov_sleeve1', 'pov_hand0', 'pov_hand1'):
        bpy.data.objects[n].hide_render = phone

def cam(loc, tgt, lens, t=0.0, k=1.0, roll=0.0):
    sw = Vector((0.006 * math.sin(t * 2.1) + 0.003 * math.sin(t * 5.3), 0, 0.005 * math.sin(t * 3.7 + 1))) * k
    c = bpy.context.scene.camera
    B.look(c, Vector(loc) + sw, Vector(tgt), roll + 0.006 * math.sin(t * 1.6) * k)
    c.data.lens = lens
    h = 0.05 * 12 / lens                       # kapuce: dolní okraj ~ horních 12 % obrazu
    S['hood'].location = (0, 0.9 * h - 0.09, -0.05)  # obraz je v otvoru, horní okraj kryje obruč

def scenery(y):
    B.SCENERY.location.y = y

def drv(gaze_eli=0.0, stand=0.0, turn=0.0, point=0.0, count=0.0, mouth=0.0):
    root = bpy.data.objects['driver']
    root.location = (-0.6, YF - 1.05, 0.6 + 0.32 * stand)
    root.rotation_euler = (0, 0, math.pi * turn + count)
    g = B.DRV['gaze']
    g.rotation_euler = (-0.02 + 0.07 * gaze_eli, 0, -0.09 * gaze_eli)
    for s in (-1, 1):
        bpy.data.objects[f'drv_brow{s}'].location.z = B.DRV_BROW - 0.006 * gaze_eli
        bpy.data.objects[f'drv_lid{s}'].location.z = B.DRV_LID - 0.004 * gaze_eli
    fa, ha = bpy.data.objects['drv_farm1'], bpy.data.objects['drv_hand1']
    fa.location = Vector((0.23, 0.26, 0.42)).lerp(Vector((0.25, 0.32, 0.66)), point)
    fa.rotation_euler = (-0.35 - 1.0 * point, 0, 0.25 - 0.1 * point)
    ha.location = Vector((0.17, 0.43, 0.47)).lerp(Vector((0.24, 0.5, 0.8)), point)
    bpy.data.objects['drv_mouth'].scale = (1.15, 0.3, 0.1 + 0.18 * mouth)

def talk(t, a, b):
    return abs(math.sin((t - a) * 11)) if a < t < b else 0.0

def kid_z(name, dz):
    k = B.KIDS[name]['root']
    if 'z0' not in B.KIDS[name]:
        B.KIDS[name]['z0'] = k.location.z
    k.location.z = B.KIDS[name]['z0'] + dz

def phone(y=-0.08):
    S['phone'].location = (0, y, -0.3)

def extra_near(row, side):
    best = None
    for n, k in B.KIDS.items():
        if n.startswith('extra'):
            r = k['root'].location
            d = abs(r.y - B.ROWS[row]) + (0 if (r.x > 0) == (side > 0) else 9)
            if best is None or d < best[0]:
                best = (d, n)
    return best[1]

def heads(t):
    for n, k in B.KIDS.items():
        if n.startswith('extra'):
            if 'h0' not in k:
                k['h0'] = tuple(k['head'].rotation_euler)
            ph = k.get('phase', 0.0)
            x, y, z = k['h0']
            k['head'].rotation_euler = (x + 0.05 * math.sin(t * 3.1 + ph), y, z + 0.12 * math.sin(t * 1.3 + ph))

V = 11.0  # rychlost autobusu m/s
NINA = Vector((0.6, B.ROWS[0] - 0.1, 1.26))
PRICE = Vector((-0.6, YF - 1.26, 1.15))
AISLE = Vector((-0.45, 4.0, 1.1))
OUTEYE = G + 1.32

# ------------------------------------------------------------------ záběry: (začátek s, délka s, funkce(t, tl), statický)
def s_rehook(t, tl):
    vis(); scenery(30 - V * tl); heads(t); drv()
    cam(EYE, AISLE + Vector((0.1 * tl / 4, 0, 0)), 17 + 0.6 * tl, t)

def s_bag(t, tl):
    vis(phone=True); scenery(40 - V * tl); heads(t); drv()
    phone(-0.34 + 0.26 * ramp(tl, 0.5, 3.5))
    cam(EYE, Vector((-0.7, B.ROWS[0] + 0.7, 0.75)), 18, t)

def s_rule1(t, tl):
    hood = tl > 3.7
    vis(phone=True, hood=hood); scenery(20 - V * tl); heads(t); drv(); phone()
    cam(EYE, Vector((-0.62, B.ROWS[0] + 0.9, 0.8)), 18, t)
    if hood:
        S['hood'].location.y += 0.04 * (1 - ramp(tl, 3.7, 4.7))

def s_nina(t, tl):
    vis(hood=True); scenery(0 - V * tl); heads(t); drv()
    u = ramp(tl, 0.3, 2.0) - ramp(tl, 7.5, 9.5)
    cam(EYE, AISLE.lerp(NINA + Vector((0, 0.35, -0.05)), u), 17 + 6 * u, t)

def s_rule2(t, tl):
    hood = True
    if tl < 4:
        vis(phone=True, hood=hood); phone()
        cam(EYE, Vector((-0.62, B.ROWS[0] + 0.9, 0.8)), 18, t)
    else:
        vis(hood=hood)
        u = ramp(tl, 4.3, 9.5)
        cam(EYE, AISLE.lerp(PRICE, u), 17 + 45 * u, t, k=1 - 0.6 * u)
    scenery(35 - V * tl); heads(t); drv()

def s_mirror(t, tl):
    vis(); scenery(10 - V * tl); heads(t)
    drv(gaze_eli=ramp(tl, 0.3, 0.7), mouth=talk(tl, 1.6, 3.6))
    cam(EYE + Vector((0.06, 0.12, 0.02)), Vector(B.MIRROR), 200, t, k=0.4)

def s_sitdown(t, tl):
    vis(hood=True); scenery(-20 - V * tl); heads(t); drv(gaze_eli=1)
    kid_z(S['standing'], 0.28 * (1 - ramp(tl, 0.3, 1.6)))
    cam(EYE + Vector((0, 0, -0.06 * ramp(tl, 0.5, 2.5))), AISLE, 19, t)

def s_window(t, tl):
    vis(hood=True); scenery(-28.5 + 55 - V * tl); heads(t); drv()
    cam(EYE, Vector((-4.0, EYE.y + 2.6, 1.05)), 22, t)

def s_rule3(t, tl):
    vis(phone=True, hood=True); phone(); heads(t); drv()
    v = V * (1 - ramp(tl, 1.0, 4.0))
    S['scy'] = S.get('scy', 30.0)
    scenery(30 - V * min(tl, 1.0) - (V * 1.5 * ramp(tl, 1.0, 4.0)))
    cam(EYE, Vector((-0.62, B.ROWS[0] + 0.9, 0.8)), 18, t, k=v / V)

def s_count(t, tl):
    vis(hood=True); scenery(13.5); heads(t)
    st = ramp(tl, 0.0, 0.6)
    step = min(4, int(tl * 1.6))
    drv(stand=st, turn=st, point=ramp(tl, 0.4, 0.9), count=st * (-0.3 + 0.15 * step), gaze_eli=0.3,
        mouth=talk(tl, 0.3, 4.3) * ((tl - 0.3) % 1.36 < 1.1))  # „Eleven… twelve… thirteen…“
    cam(EYE, Vector((-0.5, YF - 1.2, 1.4)), 38, t, k=0.5)

def s_girl(t, tl):
    vis(hood=True); heads(t)
    drv(gaze_eli=1, mouth=talk(tl, 4.4, 6.6))  # „Not today, Jenna. Sit down.“
    kid_z(S['girl'], 0.3 * (ramp(tl, 1.0, 2.0) - ramp(tl, 5.0, 6.0)))
    scenery(13.5 - 0.5 * V * max(0.0, tl - 6.0) ** 2 / 2)
    cam(EYE, AISLE + Vector((0.3, 0, 0)), 26, t, k=0.5)

def s_rule4(t, tl):
    vis(phone=True, hood=True); phone(); heads(t); drv()
    scenery(-10 - V * tl)
    cam(EYE, Vector((-0.62, B.ROWS[0] + 0.9, 0.8)), 18, t)

def s_backdoor(t, tl):
    vis(hood=True); heads(t); drv()
    v = 1 - 0.7 * ramp(tl, 1.5, 3.0)
    scenery(-30 - V * (tl * v))
    u = ramp(tl, 0.0, 1.5)
    S['bdoor'].rotation_euler = (0, 0, -math.radians(100) * ramp(tl, 2.8, 3.8))
    if tl < 4.3:
        loc = EYE.lerp(Vector((-0.05, YB + 0.55, 1.3)), u)
        tgt = AISLE.lerp(Vector((0, YB - 3, 1.0)), u)
        jolt = 0.03 * math.exp(-((tl - 2.4) * 6) ** 2)
        cam(loc + Vector((0, 0, jolt)), tgt, 18, t)
    else:
        w = ramp(tl, 4.3, 6.0)
        cam(Vector((-0.05, YB + 0.55, 1.3)).lerp(Vector((0.4, YB - 1.6, OUTEYE)), w),
            Vector((0, YB - 3, 1.0)).lerp(Vector((1.5, YB - 12, OUTEYE)), w), 18, t, k=2)

def s_busaway(t, tl):
    vis(interior=False, hood=True); scenery(0)
    S['xbus'].location = (0, 2 + 2 * tl + 1.2 * tl * tl, G + 0.95)
    S['xbus'].rotation_euler = (0, 0, 0)
    cam(Vector((4.3, -8, OUTEYE)), Vector((0.5, 30, OUTEYE + 0.2)), 22, t)

def s_alone(t, tl):
    vis(interior=False, hood=True); scenery(0)
    S['xbus'].location = (0, 400, 0)
    cam(Vector((4.3, -8, OUTEYE)), Vector((1.0 - 0.3 * tl, 40, OUTEYE)), 20, t, k=1.3)

def s_rule5(t, tl):
    vis(interior=False, phone=True, hood=True); scenery(0); phone()
    cam(Vector((4.3, -8, OUTEYE)), Vector((4.3, -6.5, OUTEYE - 0.9)), 18, t)

def walk_cam(p0, p1, tl, dur, tgt_off, lens, t):
    u = tl / dur
    p = p0.lerp(p1, u)
    bob = 0.025 * abs(math.sin(tl * math.pi * 1.8))
    d = (p1 - p0).normalized()
    cam(p + Vector((0, 0, bob)), p + d * 10 + tgt_off, lens, t, k=1.5)

def s_walk(t, tl):
    vis(interior=False, hood=True); scenery(0)
    walk_cam(Vector((4.3, -8, OUTEYE)), Vector((7.0, 14, OUTEYE)), tl, 7, Vector((2.5, 0, -0.3)), 18, t)

def s_who(t, tl):
    vis(interior=False, phone=True, hood=True); scenery(0); phone()
    cam(Vector((7.0, 14, OUTEYE)), Vector((7.0, 15.4, OUTEYE - 0.9)), 18, t)

def s_tohouse(t, tl):
    vis(interior=False, hood=True); scenery(0)
    walk_cam(Vector((7.0, 22, OUTEYE)), Vector((8.0, 42, OUTEYE)), tl, 6, Vector((3.0, 6, 0.1)), 20, t)

def s_busback(t, tl):
    vis(interior=False, hood=True); scenery(0)
    S['xbus'].location = (1.9, 33, G + 0.95)
    p = Vector((8.0, 42, OUTEYE))
    u = ramp(tl, 0.2, 2.0)
    fwd, back = p + Vector((3, 10, 0.1)), Vector((1.9, 33.5, G + 1.0))
    cam(p, fwd.lerp(back, u), 20 + 22 * ramp(tl, 2.5, 9.0), t)

def s_porch(t, tl):
    vis(interior=False, hood=True, hand=tl > 3.6); scenery(0)
    S['hinge'].rotation_euler = (0, 0, 0)
    u = ramp(tl, 0.0, 3.4)
    p0, p1 = Vector((8.0, 56.5, OUTEYE)), Vector((11.25, 59.85, G + 0.24 + 1.3))
    p = p0.lerp(p1, u) + Vector((0, 0, 0.02 * abs(math.sin(tl * math.pi * 1.8)) * (1 - u)))
    tgt = Vector((12.0, 60.0, G + 1.3)).lerp(Vector((12.0, 60.85, G + 1.25)), ramp(tl, 3.0, 4.0))
    cam(p, tgt, 20 + 6 * u, t)
    pr = ramp(tl, 3.8, 4.5) - ramp(tl, 5.0, 5.6)
    S['hand'].location = Vector((0.08, -0.2, -0.22)).lerp(Vector((0.02, -0.03, -0.33)), pr)

def woman_face(tl, say=None):
    for s in (-1, 1):
        bpy.data.objects[f'w_pupil{s}'].location.z = 0.018 - 0.006
    S['w_head'].rotation_euler = (0.18, 0, 0.0)  # dívá se dolů na Eliho
    m = max([talk(tl, a, b) for a, b in say] or [0.0]) if say else 0.0
    S['w_mouth'].scale = (1.3, 0.3, 0.12 + 0.2 * m)

def s_door(t, tl):
    vis(interior=False, hood=True); scenery(0)
    S['hinge'].rotation_euler = (0, 0, math.radians(95) * ramp(tl, 0.0, 1.6))
    woman_face(tl)
    cam(Vector((10.7, 59.9, G + 1.54)), Vector((12.7, 60.0, G + 1.5)), 24, t, k=0.4)

def s_eli(t, tl):
    vis(interior=False, hood=True, phone=tl > 3.0); scenery(0)
    S['hinge'].rotation_euler = (0, 0, math.radians(95))
    woman_face(tl, [(0.8, 1.6)])
    if tl < 3.0:
        cam(Vector((11.35, 59.95, G + 1.54)), Vector((12.7, 60.0, G + 1.58)), 40, t, k=0.3)
    else:
        phone()
        cam(Vector((10.7, 59.9, G + 1.54)), Vector((11.6, 59.9, G + 0.6)), 18, t)

def s_rule6(t, tl):
    vis(interior=False, hood=True); scenery(0)
    S['hinge'].rotation_euler = (0, 0, math.radians(95))
    woman_face(tl, [(3.0, 5.8), (6.0, 7.5)])  # „Come in, sweetheart…“ / „We've been waiting…“
    cam(Vector((10.7, 59.9, G + 1.54)), Vector((12.7, 60.0, G + 1.45)), 26 + 4 * tl / 8, t, k=0.3)

def s_choice(t, tl):
    vis(interior=False, hood=True, phone=True); scenery(0); phone(-0.06)
    S['hinge'].rotation_euler = (0, 0, math.radians(95))
    woman_face(0)
    cam(Vector((10.7, 59.9, G + 1.54)), Vector((12.2, 60.0, G + 1.0)), 18, 0)

SHOTS = [  # (začátek, délka, funkce, statický)
    (0, 4, None, False),          # 1 hook = náhled 4 s (klíčované snímky z build_scene)
    (4, 4, s_rehook, False),      # 2 „Nobody else looked up.“
    (8, 6, s_bag, False),         # 3 mobil z batohu
    (14, 6, s_rule1, False),      # 4 ① 07:12, kapuce nahoru
    (20, 10, s_nina, False),      # 5 Nina má sluchátka
    (30, 10, s_rule2, False),     # 6 ② 07:15 → záda PRICE
    (40, 6, s_mirror, False),     # 7 „Sit down, Marcus.“
    (46, 4, s_sitdown, False),    # 8 kluk si sedne, Eli se stáhne
    (50, 10, s_window, False),    # 9 nezahnul – cedule SCHOOL
    (60, 4, s_rule3, False),      # 10 ③ 07:19, autobus brzdí
    (64, 4, s_count, False),      # 11 řidič vstane a počítá
    (68, 8, s_girl, False),       # 12 holka chce ven, dveře se zavřou
    (76, 4, s_rule4, False),      # 13 ④ 07:21
    (80, 6, s_backdoor, False),   # 14 zadní dveře, ven
    (86, 4, s_busaway, False),    # 15 autobus odjíždí
    (90, 4, s_alone, False),      # 16 sám u silnice
    (94, 4, s_rule5, False),      # 17 ⑤ 07:24
    (98, 7, s_walk, False),       # 18 po trávě kolem tmavého domu
    (105, 10, s_who, True),       # 19 „who is this?“ (chat v compose)
    (115, 6, s_tohouse, False),   # 20 k domu se světlem
    (121, 9, s_busback, False),   # 21 autobus stojí, dveře otevřené
    (130, 10, s_porch, False),    # 22 veranda, zvonek, ticho
    (140, 10, s_door, False),     # 23 dveře se otevřou, žena v bundě depa
    (150, 10, s_eli, False),      # 24 „Eli?“
    (160, 8, s_rule6, False),     # 25 ⑥ 07:31
    (168, 12, s_choice, True),    # 26 volba (karta v compose)
]

def render(path):
    sc = bpy.context.scene
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)

def main():
    sc = build()
    os.makedirs(OUT, exist_ok=True)
    sel = B.arg('--shots', '1-%d' % len(SHOTS))
    a, b = (sel.split('-') + [sel])[:2]
    sel = range(int(a), int(b) + 1)
    test = '--test' in B.argv
    S['standing'] = extra_near(4, 1)
    S['girl'] = extra_near(7, 1)
    stripped = False
    for i, (t0, dur, fn, still) in enumerate(SHOTS, 1):
        if i not in sel:
            continue
        n = int(dur * FPS)
        f0 = int(t0 * FPS)
        if fn is None:   # hook: snímky náhledu (30 fps) po dvou
            frames = [n // 2] if test else range(n)
            for k in frames:
                sc.frame_set(1 + 2 * k)
                render(os.path.join(OUT, f'f{f0 + k:04d}.png'))
            continue
        if not stripped:
            sc.frame_set(60)
            for coll_ in (bpy.data.objects, bpy.data.cameras, bpy.data.materials, bpy.data.lights):
                for o in coll_:
                    o.animation_data_clear()
            stripped = True
        frames = [n // 2] if test else ([0] if still else range(n))
        for k in frames:
            tl = k / FPS
            fn(t0 + tl, tl)
            p = os.path.join(OUT, f'f{f0 + k:04d}.png')
            render(p)
            print('shot', i, 'frame', f0 + k, flush=True)
        if still and not test:
            for k in range(1, n):
                shutil.copyfile(os.path.join(OUT, f'f{f0:04d}.png'), os.path.join(OUT, f'f{f0 + k:04d}.png'))

def corners():
    """Bez renderu: rohy displeje telefonu v obraze pro každý snímek → phone_corners.json (compose na ně kreslí zprávy)."""
    import json
    from bpy_extras.object_utils import world_to_camera_view
    sc = build()
    S['standing'] = extra_near(4, 1)
    S['girl'] = extra_near(7, 1)
    sc.frame_set(60)
    for coll_ in (bpy.data.objects, bpy.data.cameras, bpy.data.materials, bpy.data.lights):
        for o in coll_:
            o.animation_data_clear()
    scr, out = bpy.data.objects['ph_screen'], {}
    top = sorted((Vector(v) for v in scr.bound_box), key=lambda v: -v.z)[:4]
    for i, (t0, dur, fn, still) in enumerate(SHOTS, 1):
        if fn is None:
            continue
        for k in range(int(dur * FPS)):
            tl = k / FPS
            fn(t0 + tl, tl)
            if B.COLL['phone'].hide_render:
                continue
            bpy.context.view_layer.update()
            pts = [world_to_camera_view(sc, sc.camera, scr.matrix_world @ v) for v in top]
            c = sum((p.xy for p in pts), Vector((0, 0))) / 4
            pts.sort(key=lambda p: math.atan2(p.y - c.y, p.x - c.x))  # proti směru hodin
            out[int(t0 * FPS) + k] = [(round(p.x, 4), round(1 - p.y, 4)) for p in pts]
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'phone_corners.json'), 'w'))
    print('corners', len(out))

if __name__ == '__main__':
    if '--corners' in B.argv:
        corners()
    elif '--debug' in B.argv:
        build(); s_rule1(18, 4.5); bpy.context.view_layer.update(); cd = bpy.context.scene.camera.data; print('CAM', cd.lens, cd.sensor_fit, cd.sensor_height, cd.angle, bpy.context.scene.camera.scale[:], bpy.context.scene.camera.parent)
        c = bpy.context.scene.camera
        for n in ('phone_rig', 'ph_body', 'hood_rim'):
            o = bpy.data.objects[n]
            print(n, tuple(round(v, 3) for v in (c.matrix_world.inverted() @ o.matrix_world.translation)), o.hide_render, [x.name for x in o.users_collection], [x.hide_render for x in o.users_collection])
    else:
        main()
