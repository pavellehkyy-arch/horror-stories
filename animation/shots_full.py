"""SEAT 14 — díl 1 (v4) THE QUARRY BEND — celý díl, 145 s, bez zvuku.

Pohled je POV hlavní postavy: kamera sedí v jejích očích na čtrnáctce,
dole v obraze má vlastní klín a ruce s telefonem. Obličeje patří ostatním.

    python3 shots_full.py            # SVG snímky do out/full/
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from engine.core import Camera, Renderer, lerp, ease_io
from engine import bus, chars, overlay, road

FPS = 30
W, H = 1080, 1920
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'full')

ROWS = bus.ROWS
SX = bus.SEAT_X
NORA_ROW = 11
EYE = (-0.70, 1.52, ROWS[NORA_ROW] - 0.25)

SKIN = '#c98f63'
JACKET = '#33506b'
PANTS = '#262a33'

JENNA = dict(skin='#f0c9a4', hair='#d9a441', hair_style='bun', shirt='#c7563f',
             pants='#3b4455', height=1.18)
MARCUS = dict(skin='#6f452c', hair='#171210', hair_style='short', shirt='#4a6b4e',
              pants='#2b3340', height=1.42)
THEO = dict(skin='#e0b089', hair='#6b4a2a', hair_style='beanie', shirt='#5d6a86',
            pants='#2a2d34', height=1.30)
AVA = dict(skin='#8d6a4a', hair='#2a1d16', hair_style='long', shirt='#8a7b4a',
           pants='#343a44', height=1.24)
DRIVER = dict(skin='#9a7a62', hair='#2a2520', hair_style='short', shirt='#2e3f3a',
              pants='#23231f', height=1.80)
MAN = dict(skin='#b08c6a', hair='#1e1a17', hair_style='short', shirt='#2f3338',
           jacket='#333a40', pants='#23242a', height=1.84)

CAST = [(JENNA, -1, 1), (MARCUS, 1, 1), (THEO, -1, 2), (AVA, 1, 3),
        (dict(JENNA, shirt='#4d7a7f'), 1, 4), (dict(MARCUS, shirt='#8a5b3a'), -1, 5),
        (dict(THEO, shirt='#6e5880'), 1, 6), (dict(AVA, shirt='#9a5f4a'), -1, 7),
        (dict(MARCUS, shirt='#3f5d7a'), 1, 8), (dict(THEO, shirt='#7a6a4a'), -1, 9)]

MSG = [(1, 'Hood up. Stay in 14.', '07:12'),
       (2, "Don't say his name. He answers to it.", '07:16'),
       (3, 'Phone on silent. He counts at the stop.', '07:21'),
       (4, "Seat 14. Stay in it. Don't turn around.", '07:25'),
       (5, 'He slows at the quarry bend. Red handle. Go.', '07:30')]


def msgs_until(n):
    return MSG[:n]


def shake(t, amp=1.0):
    sx = math.sin(t * 2.3) * 0.004 + math.sin(t * 5.9) * 0.0016
    sy = math.sin(t * 3.1 + 1.0) * 0.0032
    for b in (8.4, 27.6, 58.0, 91.0):
        d = t - b
        if 0 <= d < 0.45:
            sy += math.sin(d / 0.45 * math.pi) * 0.02 * math.sin(d * 46)
    return (sx * amp, sy * amp)


def pov(t, target, fov=60, d=(0, 0, 0), roll=0.0, amp=1.0):
    sx, sy = shake(t, amp)
    return Camera((EYE[0] + d[0] + sx, EYE[1] + d[1] + sy, EYE[2] + d[2]),
                  target, fov=fov, roll=roll)


def cast_sprites(r, cam, t, skip=(), extra=()):
    sp = []
    for i, (spec, side, row) in enumerate(CAST):
        if i in skip:
            continue
        p = (side * SX, 0.47, ROWS[row])
        sp.append((chars.depth_of(cam, p),
                   chars.person(r, cam, p, pose='sit', t=t, face=chars.Face.CALM,
                                mouth='line', back=(row > 4), **spec)))
    sp.extend(extra)
    return [s for s in sp if s[1]]


def lap(t, hold=None, lift=0.0):
    return overlay.pov_lap(W, H, pants=PANTS, jacket=JACKET, skin=SKIN,
                           hold=hold, hand_lift=lift, t=t)


def phone_ui(n=0, clock='07:12', typing=False, sent=None, scale=1.0, y=0.595,
             rot=-3.0, x=0.5):
    return overlay.phone(W * x, H * y, scale=scale, clock=clock,
                         msgs=msgs_until(n), typing=typing, sent=sent, rot=rot)


def sub(txt, y=1430, size=54, emph=False):
    return overlay.subtitle(txt, W, H, y=y, size=size, emph=emph)


# ---------------------------------------------------------------- I. dějství

def s_jacket(r, t, u, d):
    z = lerp(0.52, 0.98, ease_io(u / d))
    sx, sy = shake(t)
    cam = Camera((-0.58 + sx, 1.12 + sy, 0.95 + z), (-0.60, 1.10, 0.70), fov=52)
    f = bus.build(t) + bus.driver(t) + bus.patch_price(t)
    x = -0.60 + math.sin(t * 1.3) * 0.012
    p = (x, 1.11, 0.77)
    pc = cam.to_cam(p)
    ov = []
    if pc[2] > r.near:
        s = (H * 0.5) / math.tan(math.radians(cam.fov) * 0.5) / pc[2]
        px, py = r.project(cam, pc)
        ov.append('<text x="%.1f" y="%.1f" font-family="Georgia, serif" '
                  'font-size="%.1f" font-weight="700" letter-spacing="%.1f" '
                  'fill="#e9e2d2" text-anchor="middle" stroke="#1d2b27" '
                  'stroke-width="%.1f" paint-order="stroke">PRICE</text>'
                  % (px, py, 0.052 * s, 0.052 * s * 0.18, 0.052 * s * 0.07))
    ov.append(sub("Mr. Price's jacket.", y=1500))
    return cam, [], ov, f


def s_mirror(r, t, u, d):
    sx, sy = shake(t)
    z = lerp(1.95, 1.74, ease_io(u / d))
    cam = Camera((0.0 + sx, 1.70 + sy, z), (0.0, 1.80, 0.78), fov=38)
    f = bus.build(t) + bus.driver(t)
    op = 0.22 if u < 1.0 else 1.0
    p = (0.0, 1.80, 0.78)
    pc = cam.to_cam(p)
    ov = []
    if pc[2] > r.near:
        s = (H * 0.5) / math.tan(math.radians(cam.fov) * 0.5) / pc[2]
        px, py = r.project(cam, pc)
        mw, mh = 0.46 * s, 0.17 * s
        g = ['<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" '
             'fill="#1c1a18" stroke="#241d19" stroke-width="%.1f"/>'
             % (px - mw / 2, py - mh / 2, mw, mh, mh * 0.18, mh * 0.10),
             '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" '
             'fill="#4a4036"/>' % (px - mw / 2 + mh * 0.1, py - mh / 2 + mh * 0.1,
                                   mw - mh * 0.2, mh - mh * 0.2, mh * 0.12)]
        ew, eh = mh * 0.26, max(1.0, mh * 0.21 * op)
        for sg in (-1, 1):
            cx = px + sg * mw * 0.13
            g.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" '
                     'fill="#f3eee6" stroke="#241d19" stroke-width="%.1f"/>'
                     % (cx, py, ew, eh, mh * 0.055))
            g.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#15110f"/>'
                     % (cx, py + eh * 0.1, min(ew, eh) * 0.62))
            g.append('<path d="M%.1f,%.1f Q%.1f,%.1f %.1f,%.1f" fill="none" '
                     'stroke="#241d19" stroke-width="%.1f" stroke-linecap="round"/>'
                     % (cx - ew * 1.1, py - eh * 2.2, cx, py - eh * 3.2,
                        cx + ew * 1.1, py - eh * 2.2, mh * 0.07))
        ov.append(''.join(g))
    if u > 1.3:
        ov.append(sub('Not Mr. Price.', y=1500, emph=True))
    return cam, [], ov, f


def s_aisle(r, t, u, d, text=None, yaw=0.0, fov=62, tgt=None):
    cam = pov(t, tgt or (-0.10 + yaw, 1.02, 1.0), fov=fov)
    f = bus.build(t) + bus.driver(t)
    sp = cast_sprites(r, cam, t)
    ov = [sub(text, y=1420, size=50)] if text else []
    return cam, sp, ov, f


def s_across(r, t, u, d, text=None):
    cam = pov(t, (0.74, 1.16, ROWS[NORA_ROW] - 1.2), fov=58)
    f = bus.build(t)
    p = (SX, 0.47, ROWS[NORA_ROW - 1])
    sp = [(chars.depth_of(cam, p),
           chars.person(r, cam, p, pose='sit', t=t, face=chars.Face.CALM,
                        mouth='line', look=(-0.3, 0), **JENNA))]
    ov = [sub(text, y=1430)] if text else []
    return cam, sp, ov, f


def s_lap(r, t, u, d, n=0, clock='07:12', text=None, buzz=False, typing=False,
          sent=None, card=None, cardtime=None, cardnum=None):
    cam = pov(t, (EYE[0] + 0.06, 0.52, EYE[2] - 1.15), fov=54)
    f = bus.build(t)
    b = math.sin(u * 46) * max(0.0, 1.0 - u / 1.1) * 7 if buzz else 0.0
    ph = phone_ui(n, clock=clock, typing=typing, sent=sent, rot=-3 + b * 0.4)
    ov = [lap(t, hold=ph)]
    if card is not None:
        ov.append(overlay.rule_card(cardnum, card, cardtime, y=190,
                                    appear=min(1.0, u / 0.45)))
    if text:
        ov.append(sub(text, y=1330, size=48))
    return cam, [], ov, f


def s_window(r, t, u, d, text=None, sign=False):
    cam = pov(t, (-3.2, 1.02, ROWS[NORA_ROW] - 7.0), fov=58,
              d=(-0.34, -0.20, -0.95))
    f = bus.build(t)
    ov = []
    if sign:
        p = (-2.5, 1.45, ROWS[NORA_ROW] - 7.5 - u * 3.0)
        pc = cam.to_cam(p)
        if pc[2] > r.near:
            s = (H * 0.5) / math.tan(math.radians(cam.fov) * 0.5) / pc[2]
            px, py = r.project(cam, pc)
            if 0.6 * s > 8:
                ov.append('<g><rect x="%.0f" y="%.0f" width="%.0f" height="%.0f" '
                          'rx="6" fill="#e3e0d4" stroke="#241d19" stroke-width="4"/>'
                          '<text x="%.0f" y="%.0f" font-family="Arial Black, Arial" '
                          'font-size="%.0f" fill="#1d3a22" text-anchor="middle">'
                          'SCHOOL</text></g>'
                          % (px - 0.55 * s, py - 0.22 * s, 1.1 * s, 0.44 * s,
                             px, py + 0.1 * s, 0.26 * s))
    if text:
        ov.append(sub(text, y=1430))
    return cam, [], ov, f


# ---------------------------------------------------------------- II. dějství

def s_count(r, t, u, d, text=None, point=False, drv_line=None):
    sx, sy = shake(t)
    cam = Camera((0.02 + sx, 1.46 + sy, 4.5), (-0.28, 1.20, 1.35), fov=52)
    f = bus.build(t)
    p = (-0.30, 0.0, 1.35)
    sp = cast_sprites(r, cam, t, extra=[
        (chars.depth_of(cam, p),
         chars.person(r, cam, p, pose='stand', t=t, back=True,
                      arm_r='raised' if point else None, **DRIVER))])
    ov = []
    if drv_line:
        ov.append(sub(drv_line, y=1420, size=56, emph=point))
    elif text:
        ov.append(sub(text, y=1420, size=50))
    return cam, sp, ov, f


def s_clip(r, t, u, d):
    sx, sy = shake(t)
    cam = Camera((-0.30 + sx, 1.30 + sy, 1.95), (-0.62, 1.05, 0.45), fov=42)
    f = bus.build(t)
    f += [__import__('engine.core', fromlist=['quad']).quad(
        (-0.86, 1.02, 0.44), (-0.38, 1.02, 0.44), (-0.38, 1.30, 0.40),
        (-0.86, 1.30, 0.40), '#d9d2bf', normal=(0, 0.4, -1))]
    p = (-0.62, 1.17, 0.42)
    pc = cam.to_cam(p)
    ov = []
    if pc[2] > r.near:
        s = (H * 0.5) / math.tan(math.radians(cam.fov) * 0.5) / pc[2]
        px, py = r.project(cam, pc)
        ov.append(overlay.clipboard_text(px, py - 0.04 * s, scale=s * 0.0016,
                                         rot=-5))
    return cam, [], ov, f


def s_jenna_stands(r, t, u, d, line=None):
    sx, sy = shake(t)
    cam = Camera((0.10 + sx, 1.50 + sy, 5.4), (-0.22, 1.18, 2.6), fov=54)
    f = bus.build(t)
    p = (-0.26, 0.0, ROWS[1])
    sp = cast_sprites(r, cam, t, skip=(0,), extra=[
        (chars.depth_of(cam, p),
         chars.person(r, cam, p, pose='stand', t=t, back=True, **JENNA))])
    ov = [sub(line, y=1420, size=52)] if line else []
    return cam, sp, ov, f


def s_turn(r, t, u, d):
    """Rameno se začne otáčet a zastaví — silueta v odrazu okna."""
    k = ease_io(min(1.0, u / 1.4)) * (1.0 if u < 2.0 else max(0.0, 1 - (u - 2.0) / 0.8))
    cam = pov(t, (lerp(-0.20, 0.62, k), lerp(1.16, 1.34, k),
                  lerp(EYE[2] - 3.0, EYE[2] + 1.0, k)), fov=58, roll=-4 * k)
    f = bus.build(t)
    ov = []
    p = (-1.12, 1.28, ROWS[NORA_ROW] - 2.0)
    pc = cam.to_cam(p)
    if pc[2] > r.near and k > 0.45:
        s = (H * 0.5) / math.tan(math.radians(cam.fov) * 0.5) / pc[2]
        px, py = r.project(cam, pc)
        a = min(0.55, (k - 0.45) * 1.6)
        ov.append('<g opacity="%.2f"><ellipse cx="%.0f" cy="%.0f" rx="%.0f" '
                  'ry="%.0f" fill="#1b1f24"/><rect x="%.0f" y="%.0f" width="%.0f" '
                  'height="%.0f" rx="%.0f" fill="#1b1f24"/></g>'
                  % (a, px, py - 0.22 * s, 0.17 * s, 0.21 * s,
                     px - 0.26 * s, py, 0.52 * s, 0.5 * s, 0.1 * s))
    if u > 2.2:
        ov.append(sub("Don't turn around.", y=1430, emph=True))
    return cam, [], ov, f


# ---------------------------------------------------------------- III. dějství

def s_to_door(r, t, u, d):
    k = ease_io(min(1.0, u / d))
    z = lerp(EYE[2] - 1.4, 10.9, k)
    sx, sy = shake(t, 1.6)
    cam = Camera((lerp(EYE[0], 0.02, k) + sx, 1.34 + sy + math.sin(u * 9) * 0.035, z),
                 (0.06, 1.08, 12.55), fov=72)
    f = bus.build(t)
    ov = [sub('Now.', y=1430, emph=True)] if u > d - 0.9 else []
    return cam, [], ov, f


def s_handle(r, t, u, d, pulled=False):
    sx, sy = shake(t, 1.4)
    cam = Camera((0.06 + sx, 1.18 + sy, 11.72), (0.40, 0.88, 12.5), fov=44)
    f = bus.build(t)
    ov = []
    if pulled:
        ov.append(overlay.fade(max(0.0, 0.5 - u) * 0.6, color='#fff'))
    return cam, [], ov, f


def s_jump(r, t, u, d):
    """POV dopadu: kamera spadne k zemi, autobus odjíždí s otevřenými dveřmi."""
    k = min(1.0, u / 1.1)
    bz = 2.5 + u * 7.5
    eyh = lerp(1.45, 0.42, ease_io(k))
    roll = math.sin(k * math.pi) * 16.0 + (1 - k) * 4
    jitter = (1 - k) * 0.10
    cam = Camera((0.9 + math.sin(u * 23) * jitter, eyh,
                  1.2 + math.sin(u * 17) * jitter),
                 (0.35, lerp(1.6, 1.15, k), bz + 1.0), fov=70, roll=roll)
    f = road.build(t, bus_z=bz, door_open=1.0)
    f += road.dust(t, bz, amount=1.0)
    ov = [overlay.fade(max(0.0, 0.45 - u) * 1.3, color='#fff')]
    return cam, [], ov, f


def s_ext(r, t, u, d, bz=None, text=None, door=1.0, man=None, dust=0.0,
          look=(0.0, 1.45, 30.0), fov=62, pos=(0.9, 1.52, 4.0), lapon=False,
          phone_n=0, extra_sub=None, brake=False):
    cam = Camera((pos[0] + math.sin(t * 1.6) * 0.012, pos[1], pos[2]), look, fov=fov)
    f = road.build(t, bus_z=bz, door_open=door) if bz is not None else road.build(t)
    if dust > 0 and bz is not None:
        f += road.dust(t, bz, amount=dust)
    if brake and bz is not None:
        pass
    sp = []
    if man is not None:
        p = (man[0], 0.0, man[1])
        sp.append((chars.depth_of(cam, p),
                   chars.person(r, cam, p, pose='stand', t=t, back=True, **MAN)))
    ov = []
    if lapon:
        ov.append(lap(t, hold=phone_ui(phone_n, clock='07:31', scale=0.95)))
    if text:
        ov.append(sub(text, y=1430, size=52))
    if extra_sub:
        ov.append(sub(extra_sub, y=1530, size=46, emph=True))
    return cam, sp, ov, f


def s_phone_gravel(r, t, u, d, thanks=False, text=None):
    cam = Camera((0.6, 1.25, 3.0), (0.35, 0.05, 4.4), fov=52)
    f = road.build(t, bus_z=34.0, door_open=1.0)
    msgs = msgs_until(5)
    if thanks:
        msgs = msgs + [(None, 'Thank you, Nora.', '07:33')]
    ph = overlay.phone(W * 0.5, H * 0.52, scale=1.02, clock='07:33',
                       msgs=msgs, rot=-7)
    ov = [ph]
    if text:
        ov.append(sub(text, y=1560, size=50, emph=thanks))
    return cam, [], ov, f


def s_paper(r, t, u, d, card=False):
    cam = Camera((0.3, lerp(1.6, 0.95, ease_io(min(1.0, u / 2.0))), 3.2),
                 (0.25, 0.03, 4.3), fov=50)
    f = road.build(t, bus_z=34.0, door_open=1.0)
    ov = []
    if card:
        ov.append(overlay.manifest(W, H, choice=True,
                                   appear=min(1.0, u / 0.6), t=t))
    return cam, [], ov, f


# ---------------------------------------------------------------- scénosled

def SH(start, dur, fn, **kw):
    return (start, dur, fn, kw)


SHOTS = [
    # I. dějství
    SH(0.0, 3.0, s_jacket),
    SH(3.0, 3.0, s_mirror),
    SH(6.0, 3.5, s_aisle, text='Mr. Price has driven Route 9 for nine years.'),
    SH(9.5, 3.0, s_across, text='He never misses.'),
    SH(12.5, 2.5, s_lap, n=0, buzz=True),
    SH(15.0, 4.0, s_lap, n=1, card='Hood up. Stay in 14.', cardtime='07:12',
       cardnum=1),
    SH(19.0, 3.5, s_aisle, text='Who knows where I sit?'),
    SH(22.5, 3.5, s_aisle, yaw=-0.5, text='I almost said his name.'),
    SH(26.0, 4.0, s_lap, n=2, clock='07:16',
       card="Don't say his name. He answers to it.", cardtime='07:16', cardnum=2),
    SH(30.0, 3.0, s_lap, n=2, clock='07:16',
       text='Whoever it was could see me.'),
    SH(33.0, 4.0, s_aisle, yaw=0.9, fov=64),
    SH(37.0, 4.0, s_window, text='Every morning we turn here.', sign=True),
    SH(41.0, 4.0, s_window, text="Today we didn't."),
    # II. dějství
    SH(45.0, 3.5, s_lap, n=3, clock='07:21',
       card='Phone on silent. He counts at the stop.', cardtime='07:21', cardnum=3),
    SH(48.5, 2.5, s_lap, n=3, clock='07:21'),
    SH(51.0, 3.0, s_aisle, text='The bus stopped where there was no stop.'),
    SH(54.0, 4.0, s_count, drv_line='Nineteen... twenty... twenty-one...'),
    SH(58.0, 3.0, s_clip),
    SH(61.0, 3.0, s_count, point=True, drv_line='...twenty-four.'),
    SH(64.0, 3.0, s_count, text='He looked at the clipboard. He kept the door shut.'),
    SH(67.0, 3.0, s_aisle, text='There were twenty-three of us. Every day.'),
    SH(70.0, 3.5, s_jenna_stands, line='Mister? This is my stop.'),
    SH(73.5, 3.0, s_count, drv_line='Not today.'),
    SH(76.5, 3.5, s_lap, n=4, clock='07:25',
       card="Seat 14. Stay in it. Don't turn around.", cardtime='07:25', cardnum=4),
    # III. dějství — autobus
    SH(80.0, 3.5, s_turn),
    SH(83.5, 3.5, s_lap, n=4, clock='07:26', sent='who is this', typing=True),
    SH(87.0, 3.0, s_lap, n=4, clock='07:26', sent='who is this',
       text='Three dots. Then nothing.'),
    SH(90.0, 3.0, s_window, text='The road ran out of asphalt.'),
    SH(93.0, 3.5, s_lap, n=5, clock='07:30',
       card='He slows at the quarry bend. Red handle. Go.', cardtime='07:30',
       cardnum=5),
    # III. dějství — útěk
    SH(96.5, 3.0, s_to_door),
    SH(99.5, 2.5, s_handle),
    SH(102.0, 2.0, s_handle, pulled=True),
    SH(104.0, 3.0, s_jump),
    SH(107.0, 4.0, s_ext, bz=12.0, dust=1.0, pos=(1.2, 1.05, 2.0),
       look=(0.4, 1.4, 20.0), text="He didn't stop."),
    SH(111.0, 3.0, s_ext, bz=20.0, dust=0.6, pos=(1.2, 1.3, 2.4),
       look=(0.3, 1.5, 24.0), text="He didn't even look."),
    SH(114.0, 3.0, s_ext, bz=25.0, dust=0.3, pos=(1.0, 1.5, 3.0),
       look=(0.2, 1.6, 28.0)),
    SH(117.0, 3.0, s_ext, bz=28.0, pos=(1.4, 1.45, 3.2), look=(0.1, 1.2, 9.0),
       man=(0.2, 7.6), text='Someone else got off.'),
    SH(120.0, 3.0, s_ext, bz=31.0, pos=(1.5, 1.20, 3.6), look=(0.0, 1.3, 14.0),
       man=(0.1, 12.5), text='He never looked at me.'),
    SH(123.0, 3.0, s_phone_gravel),
    SH(126.0, 4.0, s_phone_gravel, thanks=True, text='Thank you, Nora.'),
    SH(130.0, 4.0, s_ext, bz=34.0, pos=(1.2, 1.45, 3.4), look=(0.0, 1.4, 20.0),
       man=(0.05, 17.0), text='I never told it my name.'),
    SH(134.0, 3.5, s_ext, bz=34.0, pos=(0.9, 1.5, 3.2), look=(0.0, 1.5, 30.0),
       man=(0.05, 24.0), text='The bus was waiting. Not for me.'),
    SH(137.5, 3.0, s_paper),
    SH(140.5, 4.5, s_paper, card=True),
]
TOTAL = 145.0


def frame_svg(r, t):
    for start, dur, fn, kw in SHOTS:
        if start <= t < start + dur:
            u = t - start
            cam, sp, ov, f = fn(r, t, u, dur, **kw)
            ov = [o for o in ov if o]
            if u < 0.09:
                ov.append(overlay.fade((0.09 - u) / 0.09 * 0.6))
            if t > TOTAL - 0.8:
                ov.append(overlay.fade((t - (TOTAL - 0.8)) / 0.8))
            return r.render(cam, f, overlays=ov, sprites=sp)
    return None


def main(i0=None, i1=None):
    os.makedirs(OUT, exist_ok=True)
    r = Renderer(w=W, h=H, ink_w=5.0, barrel=0.18, vignette=0.30,
                 ambient=0.85, fog_max=0.32)
    n = int(TOTAL * FPS)
    a = 0 if i0 is None else int(i0)
    b = n if i1 is None else min(n, int(i1))
    for i in range(a, b):
        svg = frame_svg(r, i / FPS)
        if svg is None:
            continue
        with open(os.path.join(OUT, 'f%05d.svg' % i), 'w') as fh:
            fh.write(svg)
        if i % 300 == 0:
            print('%d/%d' % (i, n), flush=True)
    print('svg hotovo', flush=True)


if __name__ == '__main__':
    main(*(sys.argv[1:3] or (None, None)))
