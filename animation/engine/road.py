"""Set B — štěrková cesta u lomu (III. dějství).

x doprava, y nahoru (zem y = 0), z dopředu po cestě.
Autobus odjíždí směrem k velkým z.
"""

import math
import random
from .core import Face, quad, box, cyl

P = {
    'sky':     '#b7bec0',
    'fog':     '#aeb6b8',
    'gravel':  '#8a8275',
    'gravel2': '#7b7366',
    'grass':   '#6a7458',
    'asphalt': '#5a5a54',
    'fence':   '#6b6052',
    'wire':    '#7d7668',
    'tree':    '#48523f',
    'bare':    '#5e5547',
    'bus':     '#e0a81f',
    'bus_lo':  '#b8871a',
    'glass':   '#9fb0b3',
    'tyre':    '#242423',
    'red':     '#a33528',
    'rock':    '#767065',
}


def build(t=0.0, bus_z=None, door_open=0.0):
    f = []
    # obloha a mlha
    f.append(quad((-60, -2, 62), (60, -2, 62), (60, 40, 62), (-60, 40, 62),
                  P['sky'], shade=False, fog=False, outline=False))
    # zem
    f.append(quad((-40, 0, -30), (40, 0, -30), (40, 0, 62), (-40, 0, 62),
                  P['grass'], normal=(0, 1, 0), outline=False))
    # cesta
    f.append(quad((-2.9, 0.012, -30), (2.9, 0.012, -30), (2.9, 0.012, 62),
                  (-2.9, 0.012, 62), P['gravel'], normal=(0, 1, 0), outline=False))
    f.append(quad((-2.1, 0.016, -30), (2.1, 0.016, -30), (2.1, 0.016, 62),
                  (-2.1, 0.016, 62), P['gravel2'], normal=(0, 1, 0), outline=False))
    # kameny ve štěrku
    rnd = random.Random(7)
    for _ in range(90):
        x = rnd.uniform(-2.8, 2.8)
        z = rnd.uniform(-6, 34)
        s = rnd.uniform(0.05, 0.14)
        f += box(x, s * 0.4, z, s, s * 0.6, s, P['rock'], outline=False)
    # plot lomu vlevo
    for i in range(34):
        z = -6 + i * 1.5
        f += box(-3.6, 0.85, z, 0.11, 1.70, 0.11, P['fence'])
    for yy in (0.55, 1.05, 1.52):
        f.append(quad((-3.62, yy, -6), (-3.62, yy + 0.045, -6),
                      (-3.62, yy + 0.045, 44), (-3.62, yy, 44),
                      P['wire'], normal=(1, 0, 0), outline=False))
    # cedule na plotě
    f.append(quad((-3.55, 1.00, 7.0), (-3.55, 1.50, 7.0), (-3.55, 1.50, 7.9),
                  (-3.55, 1.00, 7.9), '#c9c2b2', normal=(1, 0, 0)))
    # stromořadí vpravo a v dálce
    rnd2 = random.Random(19)
    for _ in range(26):
        x = rnd2.uniform(4.2, 12.0) * rnd2.choice([1, 1, -1])
        z = rnd2.uniform(-4, 48)
        h = rnd2.uniform(3.0, 5.6)
        bare = rnd2.random() < 0.5
        col = P['bare'] if bare else P['tree']
        f += box(x, h / 2, z, 0.22, h, 0.22, col, outline=False)
        if not bare:
            f += box(x, h * 0.92, z, 1.5, 1.9, 1.5, col, outline=False)
    # mlha v dálce
    f.append(quad((-40, -1, 46), (40, -1, 46), (40, 24, 46), (-40, 24, 46),
                  P['fog'], shade=False, fog=False, opacity=0.86, outline=False))

    if bus_z is not None:
        f += school_bus(bus_z, door_open=door_open, t=t)
    return f


def school_bus(z0, door_open=0.0, t=0.0, x0=0.0):
    """Školní autobus zezadu — karoserie, okna, zadní dveře, kola."""
    f = []
    L, Wd, Hg = 9.4, 2.45, 2.75
    cy = 0.62 + Hg / 2
    # karoserie
    f += box(x0, cy, z0 + L / 2, Wd, Hg, L, P['bus'],
             top=P['bus'], side=P['bus_lo'], front=P['bus'])
    # černý pás
    f.append(quad((x0 - Wd / 2 - 0.01, 0.70, z0), (x0 - Wd / 2 - 0.01, 0.92, z0),
                  (x0 - Wd / 2 - 0.01, 0.92, z0 + L), (x0 - Wd / 2 - 0.01, 0.70, z0 + L),
                  '#2b2b29', normal=(-1, 0, 0)))
    f.append(quad((x0 + Wd / 2 + 0.01, 0.70, z0 + L), (x0 + Wd / 2 + 0.01, 0.92, z0 + L),
                  (x0 + Wd / 2 + 0.01, 0.92, z0), (x0 + Wd / 2 + 0.01, 0.70, z0),
                  '#2b2b29', normal=(1, 0, 0)))
    # boční okna
    for i in range(7):
        zz = z0 + 0.8 + i * 1.18
        for sx in (-1, 1):
            f.append(quad((x0 + sx * (Wd / 2 + 0.012), 1.55, zz),
                          (x0 + sx * (Wd / 2 + 0.012), 2.35, zz),
                          (x0 + sx * (Wd / 2 + 0.012), 2.35, zz + 0.95),
                          (x0 + sx * (Wd / 2 + 0.012), 1.55, zz + 0.95),
                          P['glass'], normal=(sx, 0, 0)))
    # zadní stěna s dveřmi
    zb = z0
    f.append(quad((x0 - 0.62, 0.95, zb - 0.02), (x0 + 0.62, 0.95, zb - 0.02),
                  (x0 + 0.62, 2.55, zb - 0.02), (x0 - 0.62, 2.55, zb - 0.02),
                  P['bus_lo'], normal=(0, 0, -1)))
    ang = door_open * 1.25
    dw = 0.62
    hx = x0 - 0.62
    f.append(quad((hx, 0.95, zb - 0.03),
                  (hx - dw * math.sin(ang), 0.95, zb - 0.03 - dw * math.cos(ang)),
                  (hx - dw * math.sin(ang), 2.55, zb - 0.03 - dw * math.cos(ang)),
                  (hx, 2.55, zb - 0.03), P['bus'], normal=(0, 0, -1)))
    hx2 = x0 + 0.62
    f.append(quad((hx2, 0.95, zb - 0.03), (hx2, 2.55, zb - 0.03),
                  (hx2 + dw * math.sin(ang), 2.55, zb - 0.03 - dw * math.cos(ang)),
                  (hx2 + dw * math.sin(ang), 0.95, zb - 0.03 - dw * math.cos(ang)),
                  P['bus'], normal=(0, 0, -1)))
    # brzdová světla
    for sx in (-1, 1):
        f += box(x0 + sx * 0.95, 1.15, zb - 0.06, 0.22, 0.22, 0.06, P['red'])
    # kola
    for sx in (-1, 1):
        for zz in (z0 + 1.5, z0 + 7.2):
            f += cyl(x0 + sx * (Wd / 2 - 0.08), 0.52, zz, 0.52, 0.26,
                     P['tyre'], seg=12, axis='x')
    return f


def dust(t, z0, amount=1.0):
    """Prach za koly, když autobus odjíždí."""
    f = []
    rnd = random.Random(int(t * 6) % 97)
    for i in range(int(16 * amount)):
        x = rnd.uniform(-1.6, 1.6)
        z = z0 - rnd.uniform(0.2, 4.5)
        s = rnd.uniform(0.3, 1.1)
        f.append(quad((x - s, 0.05, z), (x + s, 0.05, z), (x + s, 0.05 + s * 1.4, z),
                      (x - s, 0.05 + s * 1.4, z), '#9a9286', shade=False,
                      opacity=0.16 * amount, outline=False))
    return f
