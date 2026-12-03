"""Set A — interiér školního autobusu.

Souřadnice:
  x  doprava (ulička je x = 0, stěny na x = +-1.25)
  y  nahoru  (podlaha y = 0, strop y = 2.05)
  z  dopředu k řidiči (čelní sklo z = 0, zadní dveře z = 12.4)

Kamera ze zadních řad se dívá směrem k malým z.
Celá série používá tenhle jeden set — proto na sebe záběry navazují.
"""

import math
import random
from .core import Face, quad, box, cyl

# -------------------------------------------------------------- paleta
P = {
    'seat':        '#31543c',
    'seat_lo':     '#243a2c',
    'seat_hi':     '#436349',
    'wall':        '#c7c3b6',
    'wall_lo':     '#aba79c',
    'ceil':        '#d8d5cb',
    'floor':       '#4a4842',
    'floor_strip': '#5c5a52',
    'trim':        '#2b2b29',
    'yellow':      '#e0a81f',
    'glass':       '#b9c4c6',
    'sky':         '#b4bcbe',
    'fog':         '#aab3b6',
    'field':       '#6d7d5c',
    'road':        '#56564f',
    'tree':        '#3f4a3c',
    'tree_bare':   '#5a5146',
    'rail':        '#8e9396',
    'rubber':      '#38382f',
    'fleece':      '#2e3f3a',
    'thread':      '#e9e2d2',
    'red':         '#a33528',
}

ROWS = [1.95 + i * 0.84 for i in range(12)]     # z pozice řad sedaček
SEAT_X = 0.70                                   # střed sedačky od uličky
WALL = 1.25
CEIL = 2.05


# -------------------------------------------------------------- krajina za okny

def _landscape(t, side):
    """Ubíhající krajina. t v sekundách. Vrací plochy daleko za oknem."""
    f = []
    sx = -1 if side == 'L' else 1
    xw = sx * 5.0
    # obloha + pole jako daleké pásy
    f.append(quad((xw, -2, -4), (xw, -2, 26), (xw, 7.5, 26), (xw, 7.5, -4),
                  P['sky'], shade=False, fog=False))
    f.append(quad((xw * 0.98, -2, -4), (xw * 0.98, -2, 26), (xw * 0.98, 1.05, 26),
                  (xw * 0.98, 1.05, -4), P['field'], shade=False, fog=False))
    # sloupky plotu u krajnice — drží oko v oknech i mezi stromy
    for i in range(22):
        zz = (i * 1.6 - (7.4 * t) % 1.6) - 4.0
        f += box(sx * 3.4, 1.35, zz, 0.10, 1.10, 0.10, '#6b6052',
                 shade=False, fog=False)
    f.append(quad((sx * 3.38, 1.58, -4), (sx * 3.38, 1.58, 26),
                  (sx * 3.38, 1.66, 26), (sx * 3.38, 1.66, -4),
                  '#6b6052', shade=False, fog=False))
    # stromy a sloupy, které ubíhají
    speed = 7.4
    span = 30.0
    rnd = random.Random(11 if side == 'L' else 23)
    items = [(rnd.uniform(0, span), rnd.uniform(2.4, 4.6), rnd.uniform(1.95, 3.30),
              rnd.random() < 0.45) for _ in range(26)]
    for base, hgt, dist, bare in items:
        z = (base - speed * t) % span - 5.0
        x = sx * dist
        col = P['tree_bare'] if bare else P['tree']
        f += box(x, 0.9 + hgt / 2, z, 0.20, hgt, 0.20, col, shade=False, fog=False)
        if not bare:
            f += box(x, 0.9 + hgt, z, 1.15, 1.40, 1.15, col, shade=False, fog=False)
    return f


def windshield_view(t):
    """Výhled čelním sklem — silnice ubíhá k horizontu."""
    f = []
    f.append(quad((-9, -2, -16), (9, -2, -16), (9, 9, -16), (-9, 9, -16),
                  P['sky'], shade=False, fog=False))
    f.append(quad((-9, -2, -15.6), (9, -2, -15.6), (9, 1.15, -15.6), (-9, 1.15, -15.6),
                  P['field'], shade=False, fog=False))
    f.append(quad((-2.6, 0.0, -15.4), (2.6, 0.0, -15.4), (1.0, 1.1, -15.4), (-1.0, 1.1, -15.4),
                  P['road'], shade=False, fog=False))
    speed = 7.4
    for i in range(8):
        z = -2.0 - ((i * 2.1 + speed * t) % 14.0)
        if z > -2.5:
            continue
        s = max(0.04, 0.26 + z * 0.015)
        f.append(quad((-s, 0.02, z), (s, 0.02, z), (s * 0.8, 0.02, z - 1.0),
                      (-s * 0.8, 0.02, z - 1.0), '#cfc8b4', shade=False, fog=False))
    return f


# -------------------------------------------------------------- sedačka

def seat(zc, side, color=None, tint=1.0):
    """Jedna lavice. side -1 vlevo, +1 vpravo."""
    col = color or P['seat']
    x = side * SEAT_X
    f = []
    # opěradlo — mírně skloněné dozadu
    back_lo, back_hi = 0.46, 1.12
    x0, x1 = x - 0.44, x + 0.44
    zb, zt = zc + 0.10, zc + 0.19
    f.append(quad((x0, back_lo, zb), (x1, back_lo, zb), (x1, back_hi, zt), (x0, back_hi, zt),
                  col, normal=(0, 0.25, -1)))                               # čelo opěradla
    f.append(quad((x1, back_lo, zb + 0.12), (x0, back_lo, zb + 0.12),
                  (x0, back_hi, zt + 0.12), (x1, back_hi, zt + 0.12),
                  P['seat_lo'], normal=(0, 0, 1)))                           # záda opěradla
    f.append(quad((x0, back_hi, zt), (x1, back_hi, zt),
                  (x1, back_hi, zt + 0.12), (x0, back_hi, zt + 0.12),
                  P['seat_hi'], normal=(0, 1, 0)))                           # horní hrana
    # sedák
    f.append(quad((x0, back_lo, zc - 0.30), (x1, back_lo, zc - 0.30),
                  (x1, back_lo, zb + 0.12), (x0, back_lo, zb + 0.12),
                  P['seat_hi'], normal=(0, 1, 0)))
    f.append(quad((x0, 0.34, zc - 0.30), (x1, 0.34, zc - 0.30),
                  (x1, back_lo, zc - 0.30), (x0, back_lo, zc - 0.30),
                  P['seat_lo'], normal=(0, 0, -1)))
    # boky
    f.append(quad((x0, 0.34, zc - 0.30), (x0, back_hi, zt), (x0, back_hi, zt + 0.12),
                  (x0, 0.34, zb + 0.12), P['seat_lo'], normal=(-1, 0, 0)))
    f.append(quad((x1, 0.34, zc - 0.30), (x1, 0.34, zb + 0.12), (x1, back_hi, zt + 0.12),
                  (x1, back_hi, zt), P['seat_lo'], normal=(1, 0, 0)))
    # nohy
    f += cyl(x - 0.30, 0.17, zc + 0.05, 0.035, 0.34, P['trim'], seg=6)
    f += cyl(x + 0.30, 0.17, zc + 0.05, 0.035, 0.34, P['trim'], seg=6)
    for g in f:
        g.tint = tint
    return f


# -------------------------------------------------------------- celý set

_STATIC_CACHE = {}


def build(t=0.0, with_landscape=True, rows=None):
    """Statický set (cachovaný) + ubíhající okolí v čase t."""
    key = (with_landscape, tuple(rows) if rows else None)
    if key not in _STATIC_CACHE:
        _STATIC_CACHE[key] = _build_static(rows)
    f = []
    if with_landscape:
        f += windshield_view(t)
        f += _landscape(t, 'L')
        f += _landscape(t, 'R')
    f += _STATIC_CACHE[key]
    f += _dynamic(t, rows if rows is not None else ROWS)
    return f


def _build_static(rows=None):
    f = []
    zf, zb = -0.6, 12.6

    # ---- podlaha
    f.append(quad((-WALL, 0, zf), (WALL, 0, zf), (WALL, 0, zb), (-WALL, 0, zb),
                  P['floor'], normal=(0, 1, 0)))
    f.append(quad((-0.30, 0.005, zf), (0.30, 0.005, zf), (0.30, 0.005, zb), (-0.30, 0.005, zb),
                  P['floor_strip'], normal=(0, 1, 0)))
    for i in range(26):
        z = zf + 0.5 * i
        f.append(quad((-0.30, 0.008, z), (0.30, 0.008, z), (0.30, 0.008, z + 0.06),
                      (-0.30, 0.008, z + 0.06), P['rubber'], normal=(0, 1, 0)))

    # ---- strop
    f.append(quad((-WALL, CEIL, zb), (WALL, CEIL, zb), (WALL, CEIL, zf), (-WALL, CEIL, zf),
                  P['ceil'], normal=(0, -1, 0)))
    for i in range(7):
        z = 0.9 + i * 1.75
        f.append(quad((-0.34, CEIL - 0.012, z), (0.34, CEIL - 0.012, z),
                      (0.34, CEIL - 0.012, z + 0.42), (-0.34, CEIL - 0.012, z + 0.42),
                      '#f2efe4', shade=False, normal=(0, -1, 0)))

    # ---- stěny, okna, žlutý rám
    for sx in (-1, 1):
        x = sx * WALL
        n = (-sx, 0, 0)
        f.append(quad((x, 0, zf), (x, 0.92, zf), (x, 0.92, zb), (x, 0, zb),
                      P['wall_lo'], normal=n))                      # pod okny
        f.append(quad((x, 1.70, zf), (x, CEIL, zf), (x, CEIL, zb), (x, 1.70, zb),
                      P['wall'], normal=n))                         # nad okny
        f.append(quad((x, 0.92, zf), (x, 1.00, zf), (x, 1.00, zb), (x, 0.92, zb),
                      P['yellow'], normal=n))                       # žlutý pás dole
        f.append(quad((x, 1.62, zf), (x, 1.70, zf), (x, 1.70, zb), (x, 1.62, zb),
                      P['yellow'], normal=n))                       # žlutý pás nahoře
        # sloupky mezi okny
        for i in range(13):
            z = zf + 0.2 + i * 1.02
            f.append(quad((x, 1.00, z), (x, 1.62, z), (x, 1.62, z + 0.055), (x, 1.00, z + 0.055),
                          P['wall'], normal=n))
        # tabulka skla (jemný lesk)
        f.append(quad((x * 0.995, 1.00, zf), (x * 0.995, 1.62, zf),
                      (x * 0.995, 1.62, zb), (x * 0.995, 1.00, zb),
                      P['glass'], shade=False, opacity=0.18))

    # ---- madla u stropu
    for sx in (-1, 1):
        f += cyl(sx * 0.46, 1.84, 6.2, 0.028, 13.0, P['rail'], seg=6, axis='z')

    # ---- sedačky
    use = rows if rows is not None else ROWS
    for z in use:
        f += seat(z, -1)
        f += seat(z, +1)

    # ---- přední část: palubka, čelní sklo
    f += _front(0.0)
    # ---- zadní dveře
    f += _rear_door()
    # ---- statické rekvizity
    f += details_static(use)
    return f


def _dynamic(t, rows_used):
    """Jen to, co se v čase hýbe."""
    f = []
    for i, z in enumerate((3.2, 5.1, 7.0, 8.9)):
        for sx in (-1, 1):
            sw = math.sin(t * 1.7 + i * 1.1 + (0 if sx < 0 else 0.6)) * 0.035
            x = sx * 0.46 + sw
            f += box(x, 1.74, z, 0.016, 0.18, 0.012, '#4e5256')
            f += box(x, 1.63, z, 0.075, 0.035, 0.016, '#5d6165')
    return f


def details_static(rows_used):
    """Detaily, bez kterých to vypadá jako prázdná krabice."""
    f = []
    # stropní poklop
    f += box(0.0, CEIL - 0.02, 4.6, 0.52, 0.04, 0.52, '#c3c0b6', top='#b4b1a7')
    # reproduktor
    f += cyl(0.0, CEIL - 0.03, 2.3, 0.09, 0.03, '#6f6d66', seg=10)
    # cedule nad čelem — číslo linky
    f.append(quad((-0.46, 1.86, 0.62), (0.46, 1.86, 0.62), (0.46, 1.99, 0.62),
                  (-0.46, 1.99, 0.62), '#2b2b29', normal=(0, 0, 1)))
    f.append(quad((-0.40, 1.89, 0.615), (0.40, 1.89, 0.615), (0.40, 1.96, 0.615),
                  (-0.40, 1.96, 0.615), P['yellow'], normal=(0, 0, 1), shade=False))
    # cedule EMERGENCY EXIT nad zadními dveřmi
    f.append(quad((-0.40, 1.78, 12.5), (0.40, 1.78, 12.5), (0.40, 1.90, 12.5),
                  (-0.40, 1.90, 12.5), P['red'], normal=(0, 0, -1), shade=False))
    # topení / kryty podél stěn
    for sx in (-1, 1):
        x = sx * (WALL - 0.02)
        for i in range(6):
            z = 1.6 + i * 1.9
            f.append(quad((x, 0.22, z), (x, 0.60, z), (x, 0.60, z + 1.3), (x, 0.22, z + 1.3),
                          '#b9b5a9', normal=(-sx, 0, 0)))
            for j in range(5):
                yy = 0.28 + j * 0.07
                f.append(quad((x * 0.998, yy, z + 0.08), (x * 0.998, yy + 0.02, z + 0.08),
                              (x * 0.998, yy + 0.02, z + 1.22), (x * 0.998, yy, z + 1.22),
                              '#8f8b80', normal=(-sx, 0, 0), outline=False))
    # batohy na sedácích
    packs = [(-1, rows_used[2], '#7b3f35'), (1, rows_used[4], '#2f4a63'),
             (-1, rows_used[6], '#5c5230'), (1, rows_used[8], '#44364f')]
    for sx, z, col in packs:
        f += box(sx * SEAT_X, 0.60, z - 0.06, 0.34, 0.26, 0.24, col)
        f += box(sx * SEAT_X, 0.68, z - 0.19, 0.22, 0.10, 0.02, cmix_hex(col, 0.75))
    # pruh v uličce u zadních dveří
    f.append(quad((-0.32, 0.012, 11.7), (0.32, 0.012, 11.7), (0.32, 0.012, 12.1),
                  (-0.32, 0.012, 12.1), P['yellow'], normal=(0, 1, 0)))
    return f


def cmix_hex(h, k):
    h = h.lstrip('#')
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return '#%02x%02x%02x' % (int(r * k), int(g * k), int(b * k))


def _front(t):
    f = []
    # přepážka za řidičem / stěna u dveří
    f.append(quad((-WALL, 0, 0.6), (WALL, 0, 0.6), (WALL, CEIL, 0.6), (-WALL, CEIL, 0.6),
                  P['wall'], normal=(0, 0, 1)))
    # otvor čelního skla
    f.append(quad((-1.02, 1.02, 0.58), (1.02, 1.02, 0.58), (1.02, 1.80, 0.58), (-1.02, 1.80, 0.58),
                  P['sky'], shade=False, fog=False, opacity=0.0))
    # palubka
    f += box(-0.62, 0.95, 0.30, 1.10, 0.22, 0.60, P['trim'])
    # volant
    f += cyl(-0.62, 1.22, 0.05, 0.22, 0.05, '#1f1f1e', seg=12, axis='z')
    # řidičovo sedadlo
    f += box(-0.60, 0.70, 1.00, 0.70, 0.64, 0.24, P['seat_lo'])
    return f


def _rear_door():
    f = []
    z = 12.55
    f.append(quad((-WALL, 0, z), (WALL, 0, z), (WALL, CEIL, z), (-WALL, CEIL, z),
                  P['wall_lo'], normal=(0, 0, -1)))
    f.append(quad((-0.62, 0.30, z - 0.02), (0.62, 0.30, z - 0.02),
                  (0.62, 1.70, z - 0.02), (-0.62, 1.70, z - 0.02),
                  P['wall'], normal=(0, 0, -1)))
    f.append(quad((-0.50, 1.02, z - 0.03), (0.50, 1.02, z - 0.03),
                  (0.50, 1.56, z - 0.03), (-0.50, 1.56, z - 0.03),
                  P['glass'], shade=False, normal=(0, 0, -1)))
    # červená páka
    f += box(0.40, 0.86, z - 0.06, 0.26, 0.07, 0.07, P['red'], shade=True)
    return f


def driver(t, lean=0.0):
    """Řidič zezadu — záda, ramena, hlava, fleece s vyšívkou PRICE."""
    f = []
    x = -0.60 + lean * 0.05
    sway = math.sin(t * 1.3) * 0.012
    # trup
    f += box(x + sway, 1.08, 0.95, 0.60, 0.62, 0.34, P['fleece'],
             side='#283733', top='#35463f')
    # ramena
    f += box(x + sway, 1.36, 0.95, 0.66, 0.16, 0.32, '#35463f')
    # krk + hlava
    f += box(x + sway, 1.52, 0.95, 0.16, 0.14, 0.16, '#9a7a62')
    f += box(x + sway, 1.72, 0.96, 0.30, 0.30, 0.28, '#2a2520',
             top='#332d26', side='#241f1b')
    return f


def patch_price(t, lean=0.0):
    """Vyšívka PRICE na zádech bundy — samostatně, ať jde doostřit v detailu."""
    x = -0.60 + lean * 0.05 + math.sin(t * 1.3) * 0.012
    z = 0.95 - 0.175
    f = [quad((x - 0.17, 1.02, z), (x + 0.17, 1.02, z), (x + 0.17, 1.20, z), (x - 0.17, 1.20, z),
              '#24332f', normal=(0, 0, -1), shade=False)]
    return f
