#!/usr/bin/env python3
"""SEAT 14 - dil 1, hook (0:00-0:04).
Vektorovy nastrel zaberu: detail vysivky PRICE na fleecu -> kamera couva ->
zpetne zrcatko s cizim oblicejem -> ocni kontakt. Titulek od 1.5 s.

SVG na snimek -> rsvg-convert -> ffmpeg. Zadny Blender.
"""
import os, math

W, H, FPS, DUR = 1080, 1920, 30, 4.0
N = int(FPS * DUR)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frames")

C = dict(
    ceil="#c9c6bd", sky="#aab3b6", dash="#2b2b30", glass="#8e989c",
    seat="#2f4f3a", seat_hi="#3a5e46", fleece="#2e3f3a", fleece_hi="#3a4e47",
    thread="#e9e2d2", mirror="#17171b", mirror_in="#23242a",
    skin="#9d7f68", ink="#0e0e12", sig="#f26b2a", white="#ffffff",
)

def ease_out(t): return 1 - pow(1 - t, 3)
def lerp(a, b, t): return a + (b - a) * t

def world():
    """Scena v klidovych souradnicich. Kamera ji pak transformuje."""
    s = []
    s.append(f'<rect x="-900" y="-900" width="2880" height="3720" fill="{C["ceil"]}"/>')
    # strop a bocni sloupky (ramec autobusu)
    s.append(f'<rect x="-900" y="-900" width="2880" height="1020" fill="#b9b6ac"/>')
    s.append(f'<rect x="-900" y="120" width="960" height="520" fill="#9d9a90"/>')
    s.append(f'<rect x="1020" y="120" width="960" height="520" fill="#9d9a90"/>')
    # celni sklo
    s.append(f'<rect x="60" y="120" width="960" height="500" rx="16" fill="{C["sky"]}"/>')
    s.append(f'<rect x="60" y="470" width="960" height="150" fill="#8d9a8f"/>')
    s.append(f'<rect x="60" y="120" width="960" height="500" rx="16" fill="none" stroke="{C["dash"]}" stroke-width="16"/>')
    s.append(f'<rect x="536" y="120" width="12" height="500" fill="{C["dash"]}" opacity="0.5"/>')
    # zpetne zrcatko
    mx, my, mw, mh = 330, 355, 420, 150
    s.append(f'<rect x="{mx+196}" y="{my-60}" width="26" height="64" fill="#121216"/>')
    s.append(f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh}" rx="26" fill="{C["mirror"]}"/>')
    s.append(f'<rect x="{mx+14}" y="{my+14}" width="{mw-28}" height="{mh-28}" rx="18" fill="{C["mirror_in"]}"/>')
    s.append(f'<clipPath id="mc"><rect x="{mx+14}" y="{my+14}" width="{mw-28}" height="{mh-28}" rx="18"/></clipPath>')
    s.append(f'<g clip-path="url(#mc)">')
    s.append(f'<rect x="{mx+72}" y="{my+22}" width="{mw-144}" height="{mh}" rx="56" fill="{C["skin"]}"/>')
    s.append(f'<rect x="{mx+58}" y="{my+14}" width="{mw-116}" height="40" rx="18" fill="#2a2420"/>')
    s.append('__EYES__')
    s.append('</g>')
    # palubka
    s.append(f'<rect x="-900" y="620" width="2880" height="150" fill="{C["dash"]}"/>')
    s.append(f'<rect x="-900" y="752" width="2880" height="18" fill="#1b1b1f"/>')
    # sedacka ridice
    s.append(f'<rect x="286" y="880" width="508" height="1300" rx="54" fill="{C["seat"]}"/>')
    s.append(f'<rect x="330" y="800" width="420" height="140" rx="48" fill="{C["seat_hi"]}"/>')
    # ridic: hlava + krk pred opierkou
    s.append(f'<rect x="488" y="830" width="104" height="120" rx="30" fill="#8d725e"/>')
    s.append(f'<circle cx="540" cy="790" r="104" fill="{C["skin"]}"/>')
    s.append(f'<path d="M436,772 a104,104 0 0 1 208,0 q-104,-44 -208,0 Z" fill="#241f1c"/>')
    s.append(f'<circle cx="540" cy="790" r="104" fill="none" stroke="#00000022" stroke-width="6"/>')
    # fleecova bunda - ramena a zada
    s.append(f'<path d="M296,2180 L296,1080 Q296,960 420,934 L660,934 Q784,960 784,1080 L784,2180 Z" fill="{C["fleece"]}"/>')
    s.append(f'<path d="M296,1130 Q540,1168 784,1130" fill="none" stroke="{C["fleece_hi"]}" stroke-width="12" opacity="0.55"/>')
    s.append(f'<path d="M296,1700 Q540,1736 784,1700" fill="none" stroke="{C["fleece_hi"]}" stroke-width="10" opacity="0.35"/>')
    s.append(f'<rect x="530" y="960" width="20" height="640" fill="#00000018"/>')
    # vysivka PRICE
    ex, ey = 540, 1370
    s.append(f'<rect x="{ex-168}" y="{ey-66}" width="336" height="112" rx="16" fill="#26332d"/>')
    s.append(f'<rect x="{ex-168}" y="{ey-66}" width="336" height="112" rx="16" fill="none" stroke="{C["thread"]}" '
             f'stroke-width="4" stroke-dasharray="11 10" opacity="0.8"/>')
    s.append(f'<text x="{ex}" y="{ey+10}" font-family="Helvetica,Arial" font-size="72" font-weight="bold" '
             f'letter-spacing="12" fill="{C["thread"]}" text-anchor="middle">PRICE</text>')
    return "".join(s)

WORLD = world()

def eyes(t):
    """Pohled dopredu, pak uhne do zrcatka smerem k divakovi."""
    mx, my, mw, mh = 330, 355, 420, 150
    shift = 0.0
    if t > 2.75:
        shift = ease_out(min((t - 2.75) / 0.45, 1.0)) * 22
    lx, rx = mx + 142 + shift, mx + 278 + shift
    ey = my + 84
    blink = 1.0
    if 1.95 < t < 2.08:
        blink = 0.12
    out = []
    for cx in (lx, rx):
        out.append(f'<ellipse cx="{cx:.1f}" cy="{ey}" rx="27" ry="{17*blink:.1f}" fill="#f0ece4"/>')
        out.append(f'<circle cx="{cx:.1f}" cy="{ey}" r="{12*blink:.1f}" fill="{C["ink"]}"/>')
    return "".join(out)

def frame(i):
    t = i / FPS
    k = ease_out(min(t / 2.6, 1.0))
    # kamera: z detailu vysivky na celek se zrcatkem
    scale = lerp(4.6, 1.06, k)
    fx, fy = lerp(540, 540, k), lerp(1370, 900, k)
    ax, ay = lerp(540, 540, k), lerp(1240, 1010, k)
    # jemny rucni tres
    ax += math.sin(t * 2.3) * 3.5 * (1 - k * 0.6)
    ay += math.cos(t * 1.7) * 2.5 * (1 - k * 0.6)

    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
    s.append(f'<defs><radialGradient id="vig" cx="50%" cy="46%" r="74%">'
             f'<stop offset="60%" stop-color="#000" stop-opacity="0"/>'
             f'<stop offset="100%" stop-color="#000" stop-opacity="0.40"/></radialGradient></defs>')
    s.append(f'<rect width="{W}" height="{H}" fill="{C["dash"]}"/>')
    s.append(f'<g transform="translate({ax:.2f},{ay:.2f}) scale({scale:.4f}) translate({-fx:.2f},{-fy:.2f})">')
    s.append(WORLD.replace('__EYES__', eyes(t)))
    s.append('</g>')
    s.append(f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')

    # titulek, horni tretina, dve radky
    if t > 1.5:
        a = min((t - 1.5) / 0.35, 1.0)
        y = 196 - (1 - ease_out(a)) * 18
        s.append(f'<g opacity="{a:.2f}" font-family="Helvetica,Arial" text-anchor="middle">')
        for dx, dy in ((0, 5),):
            s.append(f'<text x="{540+dx}" y="{y+dy}" font-size="68" font-weight="bold" fill="#000" opacity="0.5">Mr. Price&#39;s jacket.</text>')
            s.append(f'<text x="{540+dx}" y="{y+86+dy}" font-size="68" font-weight="bold" fill="#000" opacity="0.5">Not Mr. Price.</text>')
        s.append(f'<text x="540" y="{y}" font-size="68" font-weight="bold" fill="{C["white"]}">Mr. Price&#39;s jacket.</text>')
        s.append(f'<text x="540" y="{y+86}" font-size="68" font-weight="bold" fill="{C["sig"]}">Not Mr. Price.</text>')
        s.append('</g>')
    s.append('</svg>')
    return "".join(s)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for i in range(N):
        open(f"{OUT}/f{i:04d}.svg", "w").write(frame(i))
    print(f"{N} SVG -> {OUT}")
