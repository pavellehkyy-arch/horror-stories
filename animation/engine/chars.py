"""Postavy — kreslené 2D nad 3D scénou.

Referenční styl: tlustá tmavá linka, ploché barvy, velká kulatá oční bělma,
malá ústa, jednoduché končetiny. Postava se kreslí v obrazových souřadnicích,
ale **umísťuje se 3D kotvou**, takže drží perspektivu a hloubku scény.
"""

import math
from .core import vsub, vdot

INK = '#241d19'


def _anchor(r, cam, p3):
    """Vrátí (x, y, px_na_metr) pro 3D bod. None, když je za kamerou."""
    pc = cam.to_cam(p3)
    if pc[2] <= r.near:
        return None
    s = (r.h * 0.5) / math.tan(math.radians(cam.fov) * 0.5)
    x, y = r.project(cam, pc)
    return (x, y, s / pc[2])


def _e(v):
    return ('%.1f' % v)


class Face:
    """Výraz. Tři polohy stačí, víc referenční styl nemá."""
    CALM, WIDE, SQUINT = 'calm', 'wide', 'squint'


def person(r, cam, pos, *, skin='#8a5a3b', hair='#1d1512', hair_style='short',
           shirt='#b5352f', shirt2=None, number=None, height=1.62,
           look=(0.0, 0.0), face=Face.CALM, mouth='small', seated=False,
           hood=False, t=0.0, breathe=True):
    """Jedna postava. pos = 3D bod u nohou (nebo u sedáku, když seated)."""
    a = _anchor(r, cam, pos)
    if a is None:
        return ''
    x, y, k = a
    if k * height < 24:                      # moc daleko, nemá smysl kreslit
        return ''

    H = height * k                            # výška postavy v pixelech
    head_r = H * 0.155
    bob = (math.sin(t * 2.1 + x * 0.01) * H * 0.004) if breathe else 0.0
    ink_w = max(1.6, H * 0.016)

    # klíčové body
    head_cy = y - H * 0.845 + bob
    neck_y = head_cy + head_r * 0.92
    hip_y = y - H * (0.30 if not seated else 0.0)
    sh_y = neck_y + H * 0.055
    sh_w = H * 0.175

    g = ['<g stroke="%s" stroke-width="%s" stroke-linejoin="round" '
         'stroke-linecap="round">' % (INK, _e(ink_w))]

    def path(d, fill):
        g.append('<path d="%s" fill="%s"/>' % (d, fill))

    def ell(cx, cy, rx, ry, fill, sw=None):
        extra = '' if sw is None else ' stroke-width="%s"' % _e(sw)
        g.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s"%s/>'
                 % (_e(cx), _e(cy), _e(rx), _e(ry), fill, extra))

    # ---- paže (za trupem)
    arm_w = H * 0.052
    for sgn in (-1, 1):
        ax = x + sgn * (sh_w * 0.92)
        ay = sh_y + H * 0.02
        by = hip_y + H * 0.10
        path('M%s,%s L%s,%s' % (_e(ax), _e(ay), _e(ax + sgn * H * 0.012), _e(by)),
             'none')
        g[-1] = ('<path d="M%s,%s L%s,%s" fill="none" stroke="%s" stroke-width="%s" '
                 'stroke-linecap="round"/>'
                 % (_e(ax), _e(ay), _e(ax + sgn * H * 0.012), _e(by), skin,
                    _e(arm_w)))
        g.append('<path d="M%s,%s L%s,%s" fill="none" stroke="%s" stroke-width="%s" '
                 'stroke-linecap="round" opacity="0.0"/>'
                 % (_e(ax), _e(ay), _e(ax + sgn * H * 0.012), _e(by), INK, _e(ink_w)))
        # ruka
        ell(ax + sgn * H * 0.012, by + arm_w * 0.35, arm_w * 0.52, arm_w * 0.6, skin,
            sw=ink_w * 0.8)

    # ---- trup
    body_top = sh_y - H * 0.012
    body_bot = hip_y + H * 0.02
    bw = sh_w * 1.06
    d = ('M%s,%s Q%s,%s %s,%s L%s,%s Q%s,%s %s,%s Z'
         % (_e(x - bw), _e(body_bot),
            _e(x - bw * 1.02), _e(body_top + H * 0.02), _e(x - bw * 0.88), _e(body_top),
            _e(x + bw * 0.88), _e(body_top),
            _e(x + bw * 1.02), _e(body_top + H * 0.02), _e(x + bw), _e(body_bot)))
    path(d, shirt)
    # límec / linka ramen
    g.append('<path d="M%s,%s Q%s,%s %s,%s" fill="none" stroke="%s" '
             'stroke-width="%s" opacity="0.55"/>'
             % (_e(x - bw * 0.72), _e(body_top + H * 0.035),
                _e(x), _e(body_top + H * 0.075),
                _e(x + bw * 0.72), _e(body_top + H * 0.035), INK, _e(ink_w * 0.8)))
    if number:
        g.append('<text x="%s" y="%s" font-family="Arial Black, Arial, sans-serif" '
                 'font-size="%s" font-weight="900" fill="%s" stroke="%s" '
                 'stroke-width="%s" text-anchor="middle" opacity="0.92">%s</text>'
                 % (_e(x), _e(body_top + H * 0.235), _e(H * 0.14),
                    shirt2 or '#f0e6dc', INK, _e(ink_w * 0.5), number))

    # ---- krk
    g.append('<rect x="%s" y="%s" width="%s" height="%s" fill="%s"/>'
             % (_e(x - head_r * 0.30), _e(neck_y - head_r * 0.28),
                _e(head_r * 0.60), _e(head_r * 0.75), skin))

    # ---- hlava
    ell(x, head_cy, head_r * 0.90, head_r, skin)

    # ---- uši
    ell(x - head_r * 0.90, head_cy + head_r * 0.08, head_r * 0.15, head_r * 0.22, skin,
        sw=ink_w * 0.8)
    ell(x + head_r * 0.90, head_cy + head_r * 0.08, head_r * 0.15, head_r * 0.22, skin,
        sw=ink_w * 0.8)

    # ---- vlasy
    if hood:
        g.append('<path d="M%s,%s Q%s,%s %s,%s Q%s,%s %s,%s Z" fill="%s"/>'
                 % (_e(x - head_r * 1.15), _e(head_cy + head_r * 0.55),
                    _e(x - head_r * 1.25), _e(head_cy - head_r * 1.35),
                    _e(x), _e(head_cy - head_r * 1.30),
                    _e(x + head_r * 1.25), _e(head_cy - head_r * 1.35),
                    _e(x + head_r * 1.15), _e(head_cy + head_r * 0.55), shirt))
    elif hair_style == 'short':
        g.append('<path d="M%s,%s Q%s,%s %s,%s Q%s,%s %s,%s Q%s,%s %s,%s Z" fill="%s"/>'
                 % (_e(x - head_r * 0.95), _e(head_cy - head_r * 0.10),
                    _e(x - head_r * 1.05), _e(head_cy - head_r * 1.15),
                    _e(x), _e(head_cy - head_r * 1.18),
                    _e(x + head_r * 1.05), _e(head_cy - head_r * 1.15),
                    _e(x + head_r * 0.95), _e(head_cy - head_r * 0.10),
                    _e(x + head_r * 0.55), _e(head_cy - head_r * 0.62),
                    _e(x - head_r * 0.55), _e(head_cy - head_r * 0.58), hair))
    elif hair_style == 'long':
        g.append('<path d="M%s,%s Q%s,%s %s,%s Q%s,%s %s,%s L%s,%s '
                 'Q%s,%s %s,%s L%s,%s Z" fill="%s"/>'
                 % (_e(x - head_r * 1.05), _e(head_cy + head_r * 1.35),
                    _e(x - head_r * 1.30), _e(head_cy - head_r * 1.10),
                    _e(x), _e(head_cy - head_r * 1.22),
                    _e(x + head_r * 1.30), _e(head_cy - head_r * 1.10),
                    _e(x + head_r * 1.05), _e(head_cy + head_r * 1.35),
                    _e(x + head_r * 0.72), _e(head_cy + head_r * 1.30),
                    _e(x + head_r * 0.70), _e(head_cy - head_r * 0.35),
                    _e(x - head_r * 0.70), _e(head_cy - head_r * 0.35),
                    _e(x - head_r * 0.72), _e(head_cy + head_r * 1.30), hair))
    elif hair_style == 'beanie':
        g.append('<path d="M%s,%s Q%s,%s %s,%s L%s,%s Z" fill="%s"/>'
                 % (_e(x - head_r * 1.0), _e(head_cy - head_r * 0.15),
                    _e(x), _e(head_cy - head_r * 1.55),
                    _e(x + head_r * 1.0), _e(head_cy - head_r * 0.15),
                    _e(x + head_r * 1.0), _e(head_cy - head_r * 0.15), hair))
        g.append('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s"/>'
                 % (_e(x - head_r * 1.02), _e(head_cy - head_r * 0.34),
                    _e(head_r * 2.04), _e(head_r * 0.34), _e(head_r * 0.12), hair))

    # ---- oči (velká bělma, výrazná zornice — podpis stylu)
    ey = head_cy + head_r * 0.06
    ex = head_r * 0.37
    if face == Face.WIDE:
        ew, eh = head_r * 0.30, head_r * 0.34
    elif face == Face.SQUINT:
        ew, eh = head_r * 0.28, head_r * 0.13
    else:
        ew, eh = head_r * 0.27, head_r * 0.27
    lx, ly = look
    for sgn in (-1, 1):
        cx = x + sgn * ex
        ell(cx, ey, ew, eh, '#f6f1ea', sw=ink_w * 0.85)
        pr = min(ew, eh) * 0.58
        g.append('<circle cx="%s" cy="%s" r="%s" fill="#1a1512" stroke="none"/>'
                 % (_e(cx + lx * ew * 0.45), _e(ey + ly * eh * 0.45), _e(pr)))
        g.append('<circle cx="%s" cy="%s" r="%s" fill="#ffffff" stroke="none" '
                 'opacity="0.9"/>'
                 % (_e(cx + lx * ew * 0.45 - pr * 0.35),
                    _e(ey + ly * eh * 0.45 - pr * 0.4), _e(pr * 0.3)))

    # obočí
    for sgn in (-1, 1):
        by0 = ey - eh * (2.0 if face == Face.WIDE else 1.7)
        g.append('<path d="M%s,%s Q%s,%s %s,%s" fill="none" stroke="%s" '
                 'stroke-width="%s"/>'
                 % (_e(x + sgn * ex - ew * 0.9), _e(by0 + eh * 0.2),
                    _e(x + sgn * ex), _e(by0 - eh * 0.25),
                    _e(x + sgn * ex + ew * 0.9), _e(by0 + eh * 0.2),
                    INK, _e(ink_w * 0.9)))

    # ---- ústa
    my = head_cy + head_r * 0.58
    if mouth == 'open':
        ell(x, my, head_r * 0.14, head_r * 0.19, '#5c2b28', sw=ink_w * 0.8)
    elif mouth == 'line':
        g.append('<path d="M%s,%s L%s,%s" fill="none" stroke="%s" stroke-width="%s"/>'
                 % (_e(x - head_r * 0.16), _e(my), _e(x + head_r * 0.16), _e(my),
                    INK, _e(ink_w * 0.9)))
    else:
        ell(x, my, head_r * 0.11, head_r * 0.085, '#5c2b28', sw=ink_w * 0.8)

    g.append('</g>')
    return ''.join(g)


def depth_of(cam, p3):
    """Hloubka kotvy — pro řazení postav mezi 3D plochy."""
    return vdot(vsub(p3, cam.pos), cam.f)
