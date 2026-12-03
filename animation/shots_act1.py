"""SEAT 14 — díl 1 (v4), první akt v pohybu.

Spuštění:
    python3 shots_act1.py            # vyrobí SVG snímky + PNG + mp4
"""

import math
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from engine.core import Camera, Renderer, lerp, ease_io
from engine import bus, chars, overlay

FPS = 30
W, H = 1080, 1920
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'act1')

# ---------------------------------------------------------------- obsazení
# Různorodé, ne všichni stejní.
NORA = dict(skin='#c98f63', hair='#3b2318', hair_style='long',
            shirt='#7d4a52', jacket='#33506b', pants='#262a33', height=1.66)
JENNA = dict(skin='#f0c9a4', hair='#d9a441', hair_style='bun',
             shirt='#c7563f', pants='#3b4455', height=1.18)
MARCUS = dict(skin='#6f452c', hair='#171210', hair_style='short',
              shirt='#4a6b4e', pants='#2b3340', height=1.38)
THEO = dict(skin='#e0b089', hair='#6b4a2a', hair_style='beanie',
            shirt='#5d6a86', pants='#2a2d34', height=1.30)
AVA = dict(skin='#8d6a4a', hair='#2a1d16', hair_style='long',
           shirt='#8a7b4a', pants='#343a44', height=1.22)

ROWS = bus.ROWS
SEAT_X = bus.SEAT_X

# kdo kde sedí (řada podle indexu v bus.ROWS, strana -1/+1)
CAST = [
    (JENNA, -1, 1), (MARCUS, 1, 1), (THEO, -1, 2), (AVA, 1, 3),
    (dict(JENNA, shirt='#4d7a7f'), 1, 4), (dict(MARCUS, shirt='#8a5b3a'), -1, 5),
    (dict(THEO, shirt='#6e5880'), 1, 6), (dict(AVA, shirt='#9a5f4a'), -1, 7),
]
NORA_ROW = 11          # čtrnáctka — poslední řada vlevo


def seat_pos(row, side):
    return (side * SEAT_X, 0.47, ROWS[row])


def cast_sprites(r, cam, t, extra=()):
    sp = []
    for spec, side, row in CAST:
        p = seat_pos(row, side)
        sp.append((chars.depth_of(cam, p),
                   chars.person(r, cam, p, pose='sit', t=t,
                                face=chars.Face.CALM, mouth='line', **spec)))
    for item in extra:
        sp.append(item)
    return [s for s in sp if s[1]]


def nora_sprite(r, cam, t, face=chars.Face.WIDE, mouth='small', look=(0, 0),
                hood=False, arm_l=None, arm_r=None):
    p = seat_pos(NORA_ROW, -1)
    return (chars.depth_of(cam, p),
            chars.person(r, cam, p, pose='sit', t=t, face=face, mouth=mouth,
                         look=look, hood=hood, arm_l=arm_l, arm_r=arm_r, **NORA))


# ---------------------------------------------------------------- pomůcky

def embroidery(r, cam, t, lean=0.0):
    """Vyšívka PRICE na zádech bundy — text přilepený na 3D bod."""
    x = -0.60 + lean * 0.05 + math.sin(t * 1.3) * 0.012
    p = (x, 1.11, 0.95 - 0.18)
    pc = cam.to_cam(p)
    if pc[2] <= r.near:
        return ''
    s = (r.h * 0.5) / math.tan(math.radians(cam.fov) * 0.5) / pc[2]
    px, py = r.project(cam, pc)
    size = 0.055 * s
    if size < 6:
        return ''
    return ('<text x="%.1f" y="%.1f" font-family="Georgia, serif" font-size="%.1f" '
            'font-weight="700" letter-spacing="%.1f" fill="#e9e2d2" '
            'text-anchor="middle" stroke="#1d2b27" stroke-width="%.1f" '
            'paint-order="stroke">PRICE</text>'
            % (px, py, size, size * 0.18, size * 0.07))


def mirror_eyes(r, cam, t, open_amt=1.0):
    """Zpětné zrcátko s cizíma očima."""
    p = (0.0, 1.80, 0.78)
    pc = cam.to_cam(p)
    if pc[2] <= r.near:
        return ''
    s = (r.h * 0.5) / math.tan(math.radians(cam.fov) * 0.5) / pc[2]
    px, py = r.project(cam, pc)
    mw, mh = 0.46 * s, 0.17 * s
    g = ['<g>']
    g.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" '
             'fill="#1c1a18" stroke="#241d19" stroke-width="%.1f"/>'
             % (px - mw / 2, py - mh / 2, mw, mh, mh * 0.18, mh * 0.10))
    g.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" '
             'fill="#4a4036"/>'
             % (px - mw / 2 + mh * 0.10, py - mh / 2 + mh * 0.10,
                mw - mh * 0.20, mh - mh * 0.20, mh * 0.12))
    # oči
    ew, eh = mh * 0.26, mh * 0.21 * open_amt
    for sgn in (-1, 1):
        cx = px + sgn * mw * 0.13
        g.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#f3eee6" '
                 'stroke="#241d19" stroke-width="%.1f"/>'
                 % (cx, py, ew, max(1.0, eh), mh * 0.055))
        g.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#15110f"/>'
                 % (cx, py + eh * 0.10, min(ew, max(1.0, eh)) * 0.62))
        g.append('<path d="M%.1f,%.1f Q%.1f,%.1f %.1f,%.1f" fill="none" '
                 'stroke="#241d19" stroke-width="%.1f" stroke-linecap="round"/>'
                 % (cx - ew * 1.1, py - eh * 2.0, cx, py - eh * 2.9,
                    cx + ew * 1.1, py - eh * 2.0, mh * 0.07))
    g.append('</g>')
    return ''.join(g)


def shake(t, amp=1.0):
    """Jemné houpání autobusu + občasný otřes."""
    sx = math.sin(t * 2.3) * 0.004 + math.sin(t * 5.7) * 0.0015
    sy = math.sin(t * 3.1 + 1.0) * 0.003
    bump = 0.0
    for b in (4.6, 13.2):
        d = t - b
        if 0 <= d < 0.45:
            bump += math.sin(d / 0.45 * math.pi) * 0.022 * math.sin(d * 46)
    return (sx * amp, (sy + bump) * amp)


# ---------------------------------------------------------------- záběry
# (start, délka, funkce(r, t_global, t_local) -> (cam, sprites, overlays))

def S1(r, t, u):
    """0:00 detail vyšívky PRICE, kamera pomalu couvá."""
    z = lerp(0.52, 0.95, ease_io(u / 3.0))
    dx, dy = shake(t)
    cam = Camera((-0.58 + dx, 1.12 + dy, 0.95 + z), (-0.60, 1.10, 0.70), fov=52)
    faces = bus.build(t) + bus.driver(t) + bus.patch_price(t)
    ov = [embroidery(r, cam, t)]
    ov.append(overlay.subtitle("Mr. Price's jacket.", y=1480))
    return cam, [], ov, faces


def S2(r, t, u):
    """0:03 zrcátko — cizí oči se zvednou."""
    dx, dy = shake(t)
    z = lerp(1.95, 1.72, ease_io(u / 3.0))
    cam = Camera((0.0 + dx, 1.70 + dy, z), (0.0, 1.80, 0.78), fov=38)
    faces = bus.build(t) + bus.driver(t)
    op = 1.0 if u > 0.9 else 0.25
    ov = [mirror_eyes(r, cam, t, open_amt=op)]
    if u > 1.4:
        ov.append(overlay.subtitle("Not Mr. Price.", y=1480, emph=True))
    return cam, [], ov, faces


def S3(r, t, u):
    """0:06 POV ze čtrnáctky do uličky — nikdo nevzhlédl."""
    dx, dy = shake(t)
    cam = Camera((-0.30 + dx, 1.34 + dy, 9.9), (-0.10, 1.05, 1.0), fov=62)
    faces = bus.build(t) + bus.driver(t)
    sp = cast_sprites(r, cam, t)
    ov = [overlay.subtitle("Mr. Price has driven Route 9 for nine years.", y=1420,
                           size=52)]
    return cam, sp, ov, faces


def S4(r, t, u):
    """0:09 Nora přes uličku zapne Jenně bundu."""
    dx, dy = shake(t)
    cam = Camera((0.16 + dx, 1.62 + dy, 9.75), (-0.58, 1.30, 11.2), fov=56)
    faces = bus.build(t) + bus.driver(t)
    sp = cast_sprites(r, cam, t, extra=[
        nora_sprite(r, cam, t, face=chars.Face.CALM, mouth='line',
                    look=(0.4, 0.1), arm_r='across')])
    ov = [overlay.subtitle("He never misses.", y=1440)]
    return cam, sp, ov, faces


def S5(r, t, u):
    """0:12 mobil zabzučí v kapse, Nora ho vytáhne."""
    dx, dy = shake(t)
    cam = Camera((-0.62 + dx, 1.34 + dy, 12.25), (-0.70, 0.78, 11.3), fov=52)
    faces = bus.build(t)
    buzz = math.sin(u * 46) * max(0.0, 1.0 - u / 1.2) * 6
    ph = overlay.phone(W * 0.5 + buzz, H * 0.56, scale=0.92, clock='07:12',
                       msgs=[], rot=-4 + buzz * 0.3, glow=min(1.0, u / 0.6))
    ov = [ph]
    if u > 1.6:
        ov.append(overlay.subtitle("I'm not allowed to have this.", y=1500, size=50))
    return cam, [], ov, faces


def S6(r, t, u):
    """0:15 RULE 1 — displej a pak karta přes scénu."""
    dx, dy = shake(t)
    cam = Camera((-0.62 + dx, 1.34 + dy, 12.25), (-0.70, 0.78, 11.3), fov=52)
    faces = bus.build(t)
    msgs = [(1, 'Hood up. Stay in 14.', '07:12')]
    ov = [overlay.phone(W * 0.5, H * 0.60, scale=0.86, clock='07:12', msgs=msgs,
                        rot=-4)]
    if u > 1.1:
        ov.append(overlay.rule_card(1, 'Hood up. Stay in 14.', '07:12',
                                    y=210, appear=(u - 1.1) / 0.45))
    return cam, [], ov, faces


def S7(r, t, u):
    """0:19 Nora si dá kapuci nahoru — pravidlo viditelně splněno."""
    dx, dy = shake(t)
    cam = Camera((0.10 + dx, 1.60 + dy, 9.95), (-0.62, 1.30, 11.2), fov=54)
    faces = bus.build(t) + bus.driver(t)
    hood = u > 1.2
    sp = cast_sprites(r, cam, t, extra=[
        nora_sprite(r, cam, t, face=chars.Face.WIDE, mouth='small',
                    look=(0.0, -0.1), hood=hood,
                    arm_l='raised' if 0.6 < u < 1.5 else None,
                    arm_r='raised' if 0.6 < u < 1.5 else None)])
    ov = []
    if u > 1.7:
        ov.append(overlay.subtitle("Who knows where I sit?", y=1440, size=54))
    return cam, sp, ov, faces


SHOTS = [(0.0, 3.0, S1), (3.0, 3.0, S2), (6.0, 3.5, S3), (9.5, 3.0, S4),
         (12.5, 3.0, S5), (15.5, 3.5, S6), (19.0, 3.0, S7)]
TOTAL = 22.0


def frame_svg(r, t):
    for start, dur, fn in SHOTS:
        if start <= t < start + dur:
            cam, sp, ov, faces = fn(r, t, t - start)
            # krátké ztmavení na střihu drží oko na místě
            u = t - start
            f = 0.0
            if u < 0.08:
                f = (0.08 - u) / 0.08 * 0.55
            ov = [o for o in ov if o]
            if f > 0:
                ov.append(overlay.fade(f))
            if t > TOTAL - 0.6:
                ov.append(overlay.fade((t - (TOTAL - 0.6)) / 0.6))
            return r.render(cam, faces, overlays=ov, sprites=sp)
    return None


def main():
    os.makedirs(OUT, exist_ok=True)
    r = Renderer(w=W, h=H, ink_w=5.0, barrel=0.18, vignette=0.30,
                 ambient=0.85, fog_max=0.32)
    n = int(TOTAL * FPS)
    for i in range(n):
        t = i / FPS
        svg = frame_svg(r, t)
        p = os.path.join(OUT, 'f%05d.svg' % i)
        with open(p, 'w') as fh:
            fh.write(svg)
        if i % 60 == 0:
            print('svg %d/%d' % (i, n), flush=True)
    print('svg hotovo', flush=True)


if __name__ == '__main__':
    main()
