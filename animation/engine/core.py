"""Mini perspektivní renderer -> SVG.

Scéna je jeden 3D svět. Každý záběr je jen jiná kamera.
Díky tomu na sebe scény geometricky navazují a nejde je "naházet náhodně".

Výstup je SVG s plochými polygony (styl referenčního videa):
ploché barvy + jemné lambertovské stínování + vzdálenostní opar.
"""

import math

# ---------------------------------------------------------------- vektory

def vadd(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def vsub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def vmul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def vdot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def vcross(a, b):
    return (a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


def vlen(a): return math.sqrt(vdot(a, a))


def vnorm(a):
    l = vlen(a)
    return (0.0, 0.0, 0.0) if l < 1e-9 else (a[0] / l, a[1] / l, a[2] / l)


def lerp(a, b, t): return a + (b - a) * t


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ease_io(t):
    """Měkký náběh i dojezd — kamera se nikdy nerozjede ani nezastaví tvrdě."""
    return smoothstep(t)


# ---------------------------------------------------------------- barvy

def hex2rgb(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def rgb2hex(c):
    return '#%02x%02x%02x' % (
        max(0, min(255, int(round(c[0])))),
        max(0, min(255, int(round(c[1])))),
        max(0, min(255, int(round(c[2])))))


def cmix(a, b, t):
    return (lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t))


def cscale(c, s):
    return (c[0] * s, c[1] * s, c[2] * s)


# ---------------------------------------------------------------- kamera

class Camera:
    def __init__(self, pos, target, fov=42.0, roll=0.0, up=(0, 1, 0)):
        self.pos = pos
        self.target = target
        self.fov = fov
        self.roll = roll
        self.up = up
        self._build()

    def _build(self):
        f = vnorm(vsub(self.target, self.pos))          # dopředu
        r = vnorm(vcross(f, self.up))                   # doprava
        u = vcross(r, f)                                # nahoru
        if abs(self.roll) > 1e-6:
            a = math.radians(self.roll)
            ca, sa = math.cos(a), math.sin(a)
            r2 = vadd(vmul(r, ca), vmul(u, sa))
            u2 = vadd(vmul(u, ca), vmul(r, -sa))
            r, u = r2, u2
        self.f, self.r, self.u = f, r, u

    def to_cam(self, p):
        d = vsub(p, self.pos)
        return (vdot(d, self.r), vdot(d, self.u), vdot(d, self.f))


class Renderer:
    def __init__(self, w=1080, h=1920, near=0.06,
                 fog_color='#aab3b6', fog_start=5.0, fog_end=26.0, fog_max=0.55,
                 light=(-0.35, 0.78, 0.52), ambient=0.74, vignette=0.42,
                 ink='#241d19', ink_w=5.0, barrel=0.16):
        self.w, self.h, self.near = w, h, near
        self.ink = ink            # barva linky (ručně kreslený styl)
        self.ink_w = ink_w        # tloušťka linky
        self.barrel = barrel      # zkreslení širokoúhlého objektivu
        self.fog_color = hex2rgb(fog_color)
        self.fog_start, self.fog_end, self.fog_max = fog_start, fog_end, fog_max
        self.light = vnorm(light)
        self.ambient = ambient
        self.vignette = vignette

    # -------- projekce
    def project(self, cam, pcam, distort=True):
        x, y, z = pcam
        s = (self.h * 0.5) / math.tan(math.radians(cam.fov) * 0.5)
        px = self.w * 0.5 + x * s / z
        py = self.h * 0.5 - y * s / z
        return self.distort(px, py) if distort else (px, py)

    def distort(self, px, py):
        """Barrel distortion - široký objektiv jako v referenci: rovné hrany se vyklenou."""
        k = self.barrel
        if k == 0:
            return (px, py)
        half = self.h * 0.5
        dx = (px - self.w * 0.5) / half
        dy = (py - self.h * 0.5) / half
        r2 = dx * dx + dy * dy
        f = 1.0 + k * r2
        return (self.w * 0.5 + dx * f * half, self.h * 0.5 + dy * f * half)

    def _poly(self, cam, pts_cam):
        """Hrany dělí na kousky, aby se při zkreslení objektivu opravdu prohnuly."""
        out = []
        n = len(pts_cam)
        for i in range(n):
            a, b = pts_cam[i], pts_cam[(i + 1) % n]
            pa = self.project(cam, a, distort=False)
            pb = self.project(cam, b, distort=False)
            ln = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
            seg = 1 if self.barrel == 0 else max(1, min(12, int(ln / 70)))
            for j in range(seg):
                t = j / seg
                c = (lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t))
                out.append(self.project(cam, c))
        return out

    def _clip_near(self, pts):
        """Sutherland–Hodgman proti near rovině, aby nic neprolétlo za kameru."""
        out = []
        n = len(pts)
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            ain, bin_ = a[2] > self.near, b[2] > self.near
            if ain:
                out.append(a)
            if ain != bin_:
                t = (self.near - a[2]) / (b[2] - a[2])
                out.append((lerp(a[0], b[0], t), lerp(a[1], b[1], t), self.near))
        return out

    # -------- render
    def render(self, cam, faces, overlays=(), bg='#9fa8ab', sprites=()):
        cam._build()
        drawable = []
        for fc in faces:
            pc = [cam.to_cam(p) for p in fc.pts]
            if max(p[2] for p in pc) <= self.near:
                continue
            pc = self._clip_near(pc)
            if len(pc) < 3:
                continue
            depth = sum(p[2] for p in pc) / len(pc)
            scr = self._poly(cam, pc)
            if fc.cull and _signed_area(scr) is not None:
                pass
            drawable.append((depth, fc, scr))

        for sd, ssvg in sprites:
            drawable.append((sd, None, ssvg))
        drawable.sort(key=lambda t: -t[0])

        parts = ['<?xml version="1.0" encoding="UTF-8"?>',
                 '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
                 'viewBox="0 0 %d %d">' % (self.w, self.h, self.w, self.h),
                 '<rect width="%d" height="%d" fill="%s"/>' % (self.w, self.h, bg)]

        for depth, fc, scr in drawable:
            if fc is None:          # kreslená postava vložená podle hloubky
                parts.append(scr)
                continue
            col = self.shade(fc, depth)
            d = 'M' + ' L'.join('%.1f,%.1f' % p for p in scr) + ' Z'
            extra = ''
            if fc.opacity < 0.999:
                extra += ' opacity="%.3f"' % fc.opacity
            ink = fc.stroke if fc.stroke else (self.ink if fc.outline else None)
            if ink:
                iw = fc.stroke_w if fc.stroke else self.ink_w * fc.ink_scale
                extra += (' stroke="%s" stroke-width="%.1f" stroke-linejoin="round"'
                          ' stroke-linecap="round"' % (ink, iw))
            parts.append('<path d="%s" fill="%s"%s/>' % (d, col, extra))

        for o in overlays:
            parts.append(o)

        if self.vignette > 0:
            parts.append(
                '<radialGradient id="vg" cx="50%%" cy="46%%" r="78%%">'
                '<stop offset="55%%" stop-color="#000" stop-opacity="0"/>'
                '<stop offset="100%%" stop-color="#000" stop-opacity="%.2f"/>'
                '</radialGradient>'
                '<rect width="%d" height="%d" fill="url(#vg)"/>'
                % (self.vignette, self.w, self.h))

        parts.append('</svg>')
        return '\n'.join(parts)

    def shade(self, fc, depth):
        base = hex2rgb(fc.color) if isinstance(fc.color, str) else fc.color
        if fc.shade and fc.normal is not None:
            lam = max(0.0, vdot(fc.normal, self.light))
            k = self.ambient + (1.0 - self.ambient) * lam
            base = cscale(base, k * fc.tint)
        else:
            base = cscale(base, fc.tint)
        if fc.fog:
            t = (depth - self.fog_start) / max(0.001, self.fog_end - self.fog_start)
            t = max(0.0, min(1.0, t)) * self.fog_max
            base = cmix(base, self.fog_color, t)
        return rgb2hex(base)


def _signed_area(scr):
    a = 0.0
    n = len(scr)
    for i in range(n):
        x1, y1 = scr[i]
        x2, y2 = scr[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return a * 0.5


class Face:
    __slots__ = ('pts', 'color', 'normal', 'shade', 'fog', 'tint',
                 'opacity', 'stroke', 'stroke_w', 'cull', 'outline', 'ink_scale')

    def __init__(self, pts, color, normal=None, shade=True, fog=True,
                 tint=1.0, opacity=1.0, stroke=None, stroke_w=2.0, cull=False,
                 outline=True, ink_scale=1.0):
        self.pts = pts
        self.color = color
        self.normal = vnorm(normal) if normal else _auto_normal(pts)
        self.shade = shade
        self.fog = fog
        self.tint = tint
        self.opacity = opacity
        self.stroke = stroke
        self.stroke_w = stroke_w
        self.cull = cull
        self.outline = outline
        self.ink_scale = ink_scale


def _auto_normal(pts):
    if len(pts) < 3:
        return (0.0, 1.0, 0.0)
    n = vcross(vsub(pts[1], pts[0]), vsub(pts[2], pts[0]))
    if vlen(n) < 1e-9:
        return (0.0, 1.0, 0.0)
    return vnorm(n)


# ---------------------------------------------------------------- stavební prvky

def quad(p0, p1, p2, p3, color, **kw):
    return Face([p0, p1, p2, p3], color, **kw)


def box(cx, cy, cz, sx, sy, sz, color, top=None, side=None, front=None, **kw):
    """Kvádr. Jednotlivé stěny jdou obarvit zvlášť (plochý styl = ruční shading)."""
    x0, x1 = cx - sx / 2, cx + sx / 2
    y0, y1 = cy - sy / 2, cy + sy / 2
    z0, z1 = cz - sz / 2, cz + sz / 2
    top = top or color
    side = side or color
    front = front or color
    f = []
    f.append(quad((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1), top, normal=(0, 1, 0), **kw))
    f.append(quad((x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0), color, normal=(0, -1, 0), **kw))
    f.append(quad((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), front, normal=(0, 0, -1), **kw))
    f.append(quad((x1, y0, z1), (x0, y0, z1), (x0, y1, z1), (x1, y1, z1), front, normal=(0, 0, 1), **kw))
    f.append(quad((x0, y0, z1), (x0, y0, z0), (x0, y1, z0), (x0, y1, z1), side, normal=(-1, 0, 0), **kw))
    f.append(quad((x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0), side, normal=(1, 0, 0), **kw))
    return f


def cyl(cx, cy, cz, r, h, color, seg=10, axis='y', **kw):
    """Hrubý válec — madla, tyče, nohy sedaček."""
    f = []
    for i in range(seg):
        a0 = 2 * math.pi * i / seg
        a1 = 2 * math.pi * (i + 1) / seg
        if axis == 'y':
            p0 = (cx + r * math.cos(a0), cy - h / 2, cz + r * math.sin(a0))
            p1 = (cx + r * math.cos(a1), cy - h / 2, cz + r * math.sin(a1))
            p2 = (cx + r * math.cos(a1), cy + h / 2, cz + r * math.sin(a1))
            p3 = (cx + r * math.cos(a0), cy + h / 2, cz + r * math.sin(a0))
            nrm = (math.cos((a0 + a1) / 2), 0, math.sin((a0 + a1) / 2))
        elif axis == 'x':
            p0 = (cx - h / 2, cy + r * math.cos(a0), cz + r * math.sin(a0))
            p1 = (cx - h / 2, cy + r * math.cos(a1), cz + r * math.sin(a1))
            p2 = (cx + h / 2, cy + r * math.cos(a1), cz + r * math.sin(a1))
            p3 = (cx + h / 2, cy + r * math.cos(a0), cz + r * math.sin(a0))
            nrm = (0, math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2))
        else:
            p0 = (cx + r * math.cos(a0), cy + r * math.sin(a0), cz - h / 2)
            p1 = (cx + r * math.cos(a1), cy + r * math.sin(a1), cz - h / 2)
            p2 = (cx + r * math.cos(a1), cy + r * math.sin(a1), cz + h / 2)
            p3 = (cx + r * math.cos(a0), cy + r * math.sin(a0), cz + h / 2)
            nrm = (math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0)
        f.append(quad(p0, p1, p2, p3, color, normal=nrm, **kw))
    return f
