"""Postavy — kreslené 2D nad 3D scénou.

Styl podle referencí: tlustá tmavá linka, ploché barvy s jedním stupněm
stínování, realističtější proporce (hlava ~1/7 výšky), oddělené rukávy,
ruce s palcem, nohy a boty. Postava se kreslí v obrazových souřadnicích,
ale umísťuje se 3D kotvou, takže drží perspektivu i hloubku scény.
"""

import math
from .core import vsub, vdot, hex2rgb, rgb2hex, cmix

INK = '#211a16'


def _dark(c, k=0.78):
    r, g, b = hex2rgb(c)
    return rgb2hex((r * k, g * k, b * k))


def _light(c, k=0.14):
    return rgb2hex(cmix(hex2rgb(c), (255, 255, 255), k))


def _anchor(r, cam, p3):
    pc = cam.to_cam(p3)
    if pc[2] <= r.near:
        return None
    s = (r.h * 0.5) / math.tan(math.radians(cam.fov) * 0.5)
    x, y = r.project(cam, pc)
    return (x, y, s / pc[2])


def _f(v):
    return '%.1f' % v


class Face:
    CALM, WIDE, SQUINT = 'calm', 'wide', 'squint'


def person(r, cam, pos, *, skin='#8a5a3b', hair='#1d1512', hair_style='short',
           shirt='#b5352f', pants='#23242a', shoes='#efe9df', number=None,
           height=1.70, look=(0.0, 0.0), face=Face.CALM, mouth='small',
           pose='stand', hood=False, jacket=None, t=0.0, breathe=True, back=False,
           arm_l=None, arm_r=None, flip=False):
    """Jedna postava.

    pos    – 3D bod u nohou (u stand) nebo u sedáku (u sit)
    pose   – 'stand' | 'sit' | 'bust'  (bust = jen od hrudi nahoru)
    arm_*  – None | 'down' | 'raised' | 'across' | 'pocket'
    """
    a = _anchor(r, cam, pos)
    if a is None:
        return ''
    x, y, k = a
    H = height * k
    if H < 26:
        return ''

    ink_w = max(1.5, H * 0.0135)
    bob = (math.sin(t * 2.0 + x * 0.013) * H * 0.0035) if breathe else 0.0

    # --- proporce (hlava ~ 1/7 výšky, jako v referenci)
    head_h = H * 0.145
    head_r = head_h * 0.46
    if pose == 'sit':
        H_vis = H * 0.62
        foot_y = y
        hip_y = y - H * 0.02
        top_y = y - H_vis + bob
    else:
        foot_y = y
        hip_y = y - H * 0.47
        top_y = y - H + bob

    head_cy = top_y + head_h * 0.52
    chin_y = top_y + head_h
    sh_y = chin_y + H * 0.045
    sh_w = H * 0.105
    waist_y = hip_y
    body = jacket or shirt

    g = ['<g stroke="%s" stroke-width="%s" stroke-linejoin="round" '
         'stroke-linecap="round">' % (INK, _f(ink_w))]

    def P(d, fill, sw=None, op=None):
        e = '' if sw is None else ' stroke-width="%s"' % _f(sw)
        if op is not None:
            e += ' opacity="%.2f"' % op
        g.append('<path d="%s" fill="%s"%s/>' % (d, fill, e))

    def E(cx, cy, rx, ry, fill, sw=None):
        e = '' if sw is None else ' stroke-width="%s"' % _f(sw)
        g.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s"%s/>'
                 % (_f(cx), _f(cy), _f(rx), _f(ry), fill, e))

    def noink(tag):
        g.append(tag)

    # ---------------------------------------------------------- nohy
    if pose == 'stand':
        leg_w = H * 0.062
        for sgn in (-1, 1):
            lx = x + sgn * H * 0.042
            P('M%s,%s L%s,%s L%s,%s L%s,%s Z'
              % (_f(lx - leg_w * 0.5), _f(waist_y),
                 _f(lx + leg_w * 0.5), _f(waist_y),
                 _f(lx + leg_w * 0.44), _f(foot_y - H * 0.025),
                 _f(lx - leg_w * 0.44), _f(foot_y - H * 0.025)), pants)
            # bota
            P('M%s,%s L%s,%s Q%s,%s %s,%s L%s,%s Z'
              % (_f(lx - leg_w * 0.46), _f(foot_y - H * 0.028),
                 _f(lx + leg_w * 0.46), _f(foot_y - H * 0.028),
                 _f(lx + leg_w * 0.95), _f(foot_y), _f(lx + leg_w * 0.80), _f(foot_y),
                 _f(lx - leg_w * 0.55), _f(foot_y)), shoes)
    elif pose == 'sit':
        leg_w = H * 0.062
        for sgn in (-1, 1):
            lx = x + sgn * H * 0.040
            P('M%s,%s L%s,%s L%s,%s L%s,%s Z'
              % (_f(lx - leg_w * 0.5), _f(waist_y - H * 0.02),
                 _f(lx + leg_w * 0.5), _f(waist_y - H * 0.02),
                 _f(lx + leg_w * 0.46), _f(foot_y + H * 0.04),
                 _f(lx - leg_w * 0.46), _f(foot_y + H * 0.04)), pants)

    # ---------------------------------------------------------- trup
    body_bot = waist_y + (0 if pose != 'sit' else H * 0.01)
    P('M%s,%s Q%s,%s %s,%s L%s,%s Q%s,%s %s,%s Z'
      % (_f(x - sh_w * 1.04), _f(body_bot),
         _f(x - sh_w * 1.14), _f(sh_y + H * 0.03), _f(x - sh_w * 0.98), _f(sh_y),
         _f(x + sh_w * 0.98), _f(sh_y),
         _f(x + sh_w * 1.14), _f(sh_y + H * 0.03), _f(x + sh_w * 1.04), _f(body_bot)),
      body)
    # stín na jedné straně trupu
    P('M%s,%s Q%s,%s %s,%s L%s,%s L%s,%s Z'
      % (_f(x + sh_w * 0.40), _f(sh_y + H * 0.004),
         _f(x + sh_w * 1.14), _f(sh_y + H * 0.03), _f(x + sh_w * 1.04), _f(body_bot),
         _f(x + sh_w * 0.46), _f(body_bot),
         _f(x + sh_w * 0.40), _f(sh_y + H * 0.004)),
      _dark(body, 0.88), sw=0.01)
    # límec
    noink('<path d="M%s,%s Q%s,%s %s,%s" fill="none" stroke="%s" stroke-width="%s" '
          'opacity="0.6"/>'
          % (_f(x - sh_w * 0.46), _f(sh_y + H * 0.012),
             _f(x), _f(sh_y + H * 0.042),
             _f(x + sh_w * 0.46), _f(sh_y + H * 0.012), INK, _f(ink_w * 0.85)))
    # náprsní linka (jako na referenčním dresu)
    noink('<path d="M%s,%s L%s,%s" fill="none" stroke="%s" stroke-width="%s" '
          'opacity="0.45"/>'
          % (_f(x - sh_w * 0.66), _f(sh_y + H * 0.085),
             _f(x + sh_w * 0.66), _f(sh_y + H * 0.085), INK, _f(ink_w * 0.7)))
    if number:
        noink('<text x="%s" y="%s" font-family="Arial Black, Arial, sans-serif" '
              'font-size="%s" font-weight="900" fill="%s" stroke="%s" '
              'stroke-width="%s" text-anchor="middle">%s</text>'
              % (_f(x), _f(sh_y + H * 0.195), _f(H * 0.105),
                 _light(body, 0.55), _dark(body, 0.6), _f(ink_w * 0.5), number))

    # ---------------------------------------------------------- paže
    arm_w = H * 0.050
    sleeve = H * 0.085
    for sgn, mode in ((-1, arm_l or 'down'), (1, arm_r or 'down')):
        ax = x + sgn * sh_w * 1.00
        ay = sh_y + H * 0.018
        if mode == 'raised':
            ex, ey = ax + sgn * H * 0.060, ay + H * 0.105
            wx, wy = ax + sgn * H * 0.020, ay + H * 0.040
        elif mode == 'across':
            ex, ey = ax + sgn * H * 0.045, ay + H * 0.130
            wx, wy = x + sgn * H * 0.030, ay + H * 0.175
        elif mode == 'pocket':
            ex, ey = ax + sgn * H * 0.050, ay + H * 0.140
            wx, wy = x + sgn * sh_w * 0.90, ay + H * 0.215
        else:
            ex, ey = ax + sgn * H * 0.030, ay + H * 0.135
            wx, wy = ax + sgn * H * 0.045, ay + H * 0.255
        # paže jako obtažená dráha
        noink('<path d="M%s,%s Q%s,%s %s,%s" fill="none" stroke="%s" '
              'stroke-width="%s" stroke-linecap="round"/>'
              % (_f(ax), _f(ay), _f(ex), _f(ey), _f(wx), _f(wy),
                 INK, _f(arm_w + ink_w * 1.6)))
        noink('<path d="M%s,%s Q%s,%s %s,%s" fill="none" stroke="%s" '
              'stroke-width="%s" stroke-linecap="round"/>'
              % (_f(ax), _f(ay), _f(ex), _f(ey), _f(wx), _f(wy),
                 skin, _f(arm_w)))
        # rukáv
        noink('<path d="M%s,%s Q%s,%s %s,%s" fill="none" stroke="%s" '
              'stroke-width="%s" stroke-linecap="butt"/>'
              % (_f(ax), _f(ay), _f(ax + (ex - ax) * 0.5), _f(ay + (ey - ay) * 0.5),
                 _f(ax + (ex - ax) * 0.62), _f(ay + (ey - ay) * 0.62),
                 body, _f(arm_w + ink_w * 0.6)))
        noink('<path d="M%s,%s L%s,%s" fill="none" stroke="%s" stroke-width="%s"/>'
              % (_f(ax + (ex - ax) * 0.62 - sgn * arm_w * 0.5),
                 _f(ay + (ey - ay) * 0.62 + arm_w * 0.25),
                 _f(ax + (ex - ax) * 0.62 + sgn * arm_w * 0.5),
                 _f(ay + (ey - ay) * 0.62 - arm_w * 0.25),
                 INK, _f(ink_w * 0.9)))
        # ruka s palcem
        E(wx, wy + arm_w * 0.30, arm_w * 0.52, arm_w * 0.62, skin, sw=ink_w * 0.85)
        noink('<path d="M%s,%s q%s,%s %s,%s" fill="none" stroke="%s" '
              'stroke-width="%s"/>'
              % (_f(wx - sgn * arm_w * 0.42), _f(wy + arm_w * 0.16),
                 _f(-sgn * arm_w * 0.18), _f(arm_w * 0.22),
                 _f(-sgn * arm_w * 0.04), _f(arm_w * 0.42),
                 INK, _f(ink_w * 0.8)))

    # ---- vlasy za hlavou (jinak přetečou přes obličej)
    if hair_style == 'long' and not hood:
        P('M%s,%s Q%s,%s %s,%s Q%s,%s %s,%s Z'
          % (_f(x - head_r * 1.02), _f(chin_y + head_h * 0.46),
             _f(x - head_r * 1.26), _f(top_y - head_h * 0.12),
             _f(x), _f(top_y - head_h * 0.20),
             _f(x + head_r * 1.26), _f(top_y - head_h * 0.12),
             _f(x + head_r * 1.02), _f(chin_y + head_h * 0.46)), _dark(hair, 0.88))
    elif hair_style == 'bun' and not hood:
        E(x, top_y - head_h * 0.14, head_r * 0.44, head_r * 0.40,
          _dark(hair, 0.88), sw=ink_w * 0.9)

    # ---------------------------------------------------------- krk a hlava
    noink('<path d="M%s,%s L%s,%s L%s,%s L%s,%s Z" fill="%s" stroke="%s" '
          'stroke-width="%s"/>'
          % (_f(x - head_r * 0.34), _f(chin_y - head_r * 0.30),
             _f(x + head_r * 0.34), _f(chin_y - head_r * 0.30),
             _f(x + head_r * 0.30), _f(sh_y + H * 0.004),
             _f(x - head_r * 0.30), _f(sh_y + H * 0.004),
             _dark(skin, 0.86), INK, _f(ink_w)))

    # hlava — mírně vejčitá, ne kulatá
    P('M%s,%s Q%s,%s %s,%s Q%s,%s %s,%s Q%s,%s %s,%s Q%s,%s %s,%s Z'
      % (_f(x), _f(top_y),
         _f(x + head_r * 1.00), _f(top_y + head_h * 0.08),
         _f(x + head_r * 1.00), _f(head_cy + head_h * 0.10),
         _f(x + head_r * 0.96), _f(chin_y - head_h * 0.02),
         _f(x), _f(chin_y),
         _f(x - head_r * 0.96), _f(chin_y - head_h * 0.02),
         _f(x - head_r * 1.00), _f(head_cy + head_h * 0.10),
         _f(x - head_r * 1.00), _f(top_y + head_h * 0.08),
         _f(x), _f(top_y)), skin)
    # stín na pravé polovině obličeje
    P('M%s,%s Q%s,%s %s,%s Q%s,%s %s,%s L%s,%s Z'
      % (_f(x + head_r * 0.34), _f(top_y + head_h * 0.06),
         _f(x + head_r * 1.00), _f(top_y + head_h * 0.10),
         _f(x + head_r * 1.00), _f(head_cy + head_h * 0.10),
         _f(x + head_r * 0.96), _f(chin_y - head_h * 0.02),
         _f(x + head_r * 0.10), _f(chin_y - head_h * 0.01),
         _f(x + head_r * 0.34), _f(top_y + head_h * 0.06)),
      _dark(skin, 0.945), sw=0.01)

    # uši
    for sgn in (-1, 1):
        E(x + sgn * head_r * 1.00, head_cy + head_h * 0.08,
          head_r * 0.15, head_r * 0.24, skin, sw=max(1.0, head_r * 0.12))

    # ---------------------------------------------------------- vlasy
    if back and not hood:
        E(x, head_cy - head_h * 0.02, head_r * 1.04, head_h * 0.50, hair,
          sw=max(1.0, head_r * 0.12))
    if hood:
        P('M%s,%s Q%s,%s %s,%s Q%s,%s %s,%s Q%s,%s %s,%s Z'
          % (_f(x - head_r * 1.22), _f(chin_y - head_h * 0.02),
             _f(x - head_r * 1.42), _f(top_y - head_h * 0.30),
             _f(x), _f(top_y - head_h * 0.26),
             _f(x + head_r * 1.42), _f(top_y - head_h * 0.30),
             _f(x + head_r * 1.22), _f(chin_y - head_h * 0.02),
             _f(x + head_r * 0.80), _f(head_cy - head_h * 0.26),
             _f(x - head_r * 0.80), _f(head_cy - head_h * 0.26)), body)
    elif hair_style == 'short':
        P('M%s,%s Q%s,%s %s,%s Q%s,%s %s,%s Q%s,%s %s,%s Z'
          % (_f(x - head_r * 1.02), _f(head_cy - head_h * 0.06),
             _f(x - head_r * 1.14), _f(top_y - head_h * 0.16),
             _f(x), _f(top_y - head_h * 0.17),
             _f(x + head_r * 1.14), _f(top_y - head_h * 0.16),
             _f(x + head_r * 1.02), _f(head_cy - head_h * 0.06),
             _f(x + head_r * 0.58), _f(head_cy - head_h * 0.30),
             _f(x - head_r * 0.62), _f(head_cy - head_h * 0.27)), hair)
    elif hair_style in ('long', 'bun'):
        # ofina a temeno — obličej zůstává volný
        P('M%s,%s Q%s,%s %s,%s Q%s,%s %s,%s Q%s,%s %s,%s Z'
          % (_f(x - head_r * 1.04), _f(head_cy - head_h * 0.16),
             _f(x - head_r * 1.12), _f(top_y - head_h * 0.14),
             _f(x), _f(top_y - head_h * 0.16),
             _f(x + head_r * 1.12), _f(top_y - head_h * 0.14),
             _f(x + head_r * 1.04), _f(head_cy - head_h * 0.16),
             _f(x + head_r * 0.52), _f(head_cy - head_h * 0.40),
             _f(x - head_r * 0.66), _f(head_cy - head_h * 0.36)), hair)
    elif hair_style == 'beanie':
        P('M%s,%s Q%s,%s %s,%s Z'
          % (_f(x - head_r * 1.06), _f(head_cy - head_h * 0.10),
             _f(x), _f(top_y - head_h * 0.42),
             _f(x + head_r * 1.06), _f(head_cy - head_h * 0.10)), hair)
        noink('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s" '
              'stroke="%s" stroke-width="%s"/>'
              % (_f(x - head_r * 1.10), _f(head_cy - head_h * 0.22),
                 _f(head_r * 2.20), _f(head_h * 0.24), _f(head_h * 0.08),
                 _light(hair, 0.10), INK, _f(ink_w)))

    if back:
        g.append('</g>')
        return ''.join(g)

    # ---------------------------------------------------------- obličej
    fw = max(0.9, head_r * 0.105)          # tloušťka linky v obličeji
    ey = head_cy + head_h * 0.10
    ex = head_r * 0.40
    if face == Face.WIDE:
        ew, eh = head_r * 0.27, head_r * 0.30
    elif face == Face.SQUINT:
        ew, eh = head_r * 0.26, head_r * 0.11
    else:
        ew, eh = head_r * 0.25, head_r * 0.24
    lx, ly = look
    for sgn in (-1, 1):
        cx = x + sgn * ex
        E(cx, ey, ew, eh, '#f7f3ec', sw=fw)
        pr = min(ew, eh) * 0.56
        noink('<circle cx="%s" cy="%s" r="%s" fill="#15110f" stroke="none"/>'
              % (_f(cx + lx * ew * 0.42), _f(ey + ly * eh * 0.42), _f(pr)))
        noink('<circle cx="%s" cy="%s" r="%s" fill="#ffffff" stroke="none" opacity="0.92"/>'
              % (_f(cx + lx * ew * 0.42 - pr * 0.34),
                 _f(ey + ly * eh * 0.42 - pr * 0.38), _f(pr * 0.30)))
        # horní víčko — dodá realističnost
        noink('<path d="M%s,%s Q%s,%s %s,%s" fill="none" stroke="%s" '
              'stroke-width="%s"/>'
              % (_f(cx - ew), _f(ey - eh * 0.55),
                 _f(cx), _f(ey - eh * 1.15),
                 _f(cx + ew), _f(ey - eh * 0.55), INK, _f(fw * 0.9)))
        # obočí
        bb = ey - eh * (2.3 if face == Face.WIDE else 2.0)
        noink('<path d="M%s,%s Q%s,%s %s,%s" fill="none" stroke="%s" '
              'stroke-width="%s" stroke-linecap="round"/>'
              % (_f(cx - ew * 1.0), _f(bb + eh * 0.26),
                 _f(cx), _f(bb - eh * 0.20),
                 _f(cx + ew * 1.0), _f(bb + eh * 0.20), INK, _f(fw * 1.25)))

    # nos
    noink('<path d="M%s,%s q%s,%s %s,%s" fill="none" stroke="%s" '
          'stroke-width="%s" opacity="0.55"/>'
          % (_f(x + head_r * 0.04), _f(ey + head_h * 0.10),
             _f(head_r * 0.10), _f(head_h * 0.09),
             _f(-head_r * 0.08), _f(head_h * 0.10), INK, _f(fw * 0.85)))

    # ústa
    my = chin_y - head_h * 0.17
    if mouth == 'open':
        E(x, my, head_r * 0.15, head_r * 0.20, '#53251f', sw=fw)
        noink('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="#f7f3ec" stroke="none" opacity="0.9"/>'
              % (_f(x), _f(my - head_r * 0.09), _f(head_r * 0.11), _f(head_r * 0.05)))
    elif mouth == 'line':
        noink('<path d="M%s,%s Q%s,%s %s,%s" fill="none" stroke="%s" '
              'stroke-width="%s"/>'
              % (_f(x - head_r * 0.20), _f(my), _f(x), _f(my + head_r * 0.05),
                 _f(x + head_r * 0.20), _f(my), INK, _f(fw * 1.1)))
    else:
        E(x, my, head_r * 0.12, head_r * 0.09, '#53251f', sw=fw)

    g.append('</g>')
    return ''.join(g)


def depth_of(cam, p3):
    return vdot(vsub(p3, cam.pos), cam.f)
