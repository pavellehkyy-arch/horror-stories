import math, os, subprocess, sys
OUT='anim'; os.makedirs(OUT, exist_ok=True)

DEFS = ('<linearGradient id="skin" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f0e6da"/>'
 '<stop offset="0.6" stop-color="#ddcfc0"/><stop offset="1" stop-color="#a8998c"/></linearGradient>'
 '<linearGradient id="jkt" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2f6b4a"/>'
 '<stop offset="0.55" stop-color="#1e4a34"/><stop offset="1" stop-color="#12301f"/></linearGradient>'
 '<linearGradient id="beanie" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#36565e"/>'
 '<stop offset="1" stop-color="#1b3138"/></linearGradient>'
 '<linearGradient id="carbg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#14262c"/>'
 '<stop offset="1" stop-color="#050a0d"/></linearGradient>'
 '<radialGradient id="pglow" cx="0.5" cy="1" r="0.8"><stop offset="0" stop-color="#9fd9ea" stop-opacity="0.55"/>'
 '<stop offset="1" stop-color="#9fd9ea" stop-opacity="0"/></radialGradient>'
 '<radialGradient id="vg" cx="0.5" cy="0.46" r="0.68"><stop offset="0.34" stop-color="#000" stop-opacity="0"/>'
 '<stop offset="1" stop-color="#000" stop-opacity="0.92"/></radialGradient>'
 '<linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#cfeee6" stop-opacity="0"/>'
 '<stop offset="0.5" stop-color="#cfeee6" stop-opacity="0.55"/><stop offset="1" stop-color="#cfeee6" stop-opacity="0"/></linearGradient>'
 '<radialGradient id="brg" cx="0.4" cy="0.5" r="0.5"><stop offset="0" stop-color="#eaf7f3" stop-opacity="0.5"/><stop offset="1" stop-color="#eaf7f3" stop-opacity="0"/></radialGradient>'
 '<clipPath id="hc"><ellipse cx="155" cy="236" rx="54" ry="58"/></clipPath>')

def hero(turn=0.0, down=0.0, glow=0.0, cx=155.0, cy=236.0, sc=1.0, breath=None, alpha=1.0):
    """turn -1..1 (left..right), down 0..1 looking down at phone"""
    tx = turn*9*sc; cy = cy + down*7*sc
    rx, ry = 54*sc, 58*sc
    s=[f'<g opacity="{alpha:.2f}">']
    # shoulders + jacket
    sy = cy + ry*1.22
    s.append(f'<path d="M{cx-126*sc:.0f} 551 L{cx-104*sc:.0f} {sy+28*sc:.0f} Q{cx:.0f} {sy-16*sc:.0f} {cx+104*sc:.0f} {sy+28*sc:.0f} L{cx+126*sc:.0f} 551 Z" fill="url(#jkt)"/>')
    # collar
    s.append(f'<path d="M{cx-52*sc:.0f} {sy+10*sc:.0f} Q{cx:.0f} {sy+46*sc:.0f} {cx+52*sc:.0f} {sy+10*sc:.0f} L{cx+40*sc:.0f} {sy-4*sc:.0f} Q{cx:.0f} {sy+26*sc:.0f} {cx-40*sc:.0f} {sy-4*sc:.0f} Z" fill="#17402c"/>')
    # zipper
    s.append(f'<rect x="{cx-2.2*sc:.1f}" y="{sy+30*sc:.0f}" width="{4.4*sc:.1f}" height="{120*sc:.0f}" fill="#0d2a1c"/>')
    # backpack strap
    s.append(f'<path d="M{cx-66*sc:.0f} {sy+16*sc:.0f} L{cx-40*sc:.0f} 551 L{cx-14*sc:.0f} 551 L{cx-44*sc:.0f} {sy+10*sc:.0f} Z" fill="#20392c"/>')
    # neck
    s.append(f'<rect x="{cx+tx-15*sc:.1f}" y="{cy+ry*0.70:.0f}" width="{30*sc:.0f}" height="{30*sc:.0f}" fill="#c3b4a5"/>')
    s.append(f'<ellipse cx="{cx+tx:.0f}" cy="{cy+ry*0.96:.0f}" rx="{30*sc:.0f}" ry="{10*sc:.0f}" fill="#9e9183" opacity="0.6"/>')
    # headphones round neck
    s.append(f'<path d="M{cx-44*sc:.0f} {sy+16*sc:.0f} Q{cx:.0f} {sy+42*sc:.0f} {cx+44*sc:.0f} {sy+16*sc:.0f}" fill="none" stroke="#1a2b31" stroke-width="{6*sc:.1f}" stroke-linecap="round"/>')
    s.append(f'<ellipse cx="{cx-46*sc:.0f}" cy="{sy+14*sc:.0f}" rx="{11*sc:.0f}" ry="{13*sc:.0f}" fill="#223740"/>')
    s.append(f'<ellipse cx="{cx+46*sc:.0f}" cy="{sy+14*sc:.0f}" rx="{11*sc:.0f}" ry="{13*sc:.0f}" fill="#223740"/>')
    # head
    s.append(f'<ellipse cx="{cx+tx:.1f}" cy="{cy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="url(#skin)"/>')
    # hair fringe under beanie
    s.append(f'<path d="M{cx+tx-rx*0.95:.0f} {cy-ry*0.18:.0f} q{rx*0.4:.0f} {ry*0.22:.0f} {rx*0.72:.0f} {-ry*0.02:.0f} q{rx*0.5:.0f} {ry*0.2:.0f} {rx*1.18:.0f} {-ry*0.1:.0f} l0 {-ry*0.28:.0f} l{-rx*1.9:.0f} 0 z" fill="#2a2119"/>')
    # beanie
    s.append(f'<path d="M{cx+tx-rx*1.02:.0f} {cy-ry*0.34:.0f} q0 {-ry*0.96:.0f} {rx*1.02:.0f} {-ry*0.96:.0f} q{rx*1.02:.0f} 0 {rx*1.02:.0f} {ry*0.96:.0f} z" fill="url(#beanie)"/>')
    s.append(f'<rect x="{cx+tx-rx*1.06:.0f}" y="{cy-ry*0.44:.0f}" width="{rx*2.12:.0f}" height="{ry*0.22:.0f}" rx="{ry*0.08:.0f}" fill="#44666f"/>')
    s.append(f'<rect x="{cx+tx-rx*1.06:.0f}" y="{cy-ry*0.44:.0f}" width="{rx*2.12:.0f}" height="{ry*0.07:.0f}" fill="#5c838c" opacity="0.7"/>')
    # eyes
    ey = cy + (2+down*9)*sc
    for sgn in (-1,1):
        ex = cx + tx + (20*sgn + turn*5)*sc
        s.append(f'<ellipse cx="{ex:.1f}" cy="{ey:.1f}" rx="{5.4*sc:.1f}" ry="{(6.4-down*2.6)*sc:.1f}" fill="#241d17"/>')
        s.append(f'<circle cx="{ex-1.6*sc:.1f}" cy="{ey-2.0*sc:.1f}" r="{1.5*sc:.1f}" fill="#f4efe6" opacity="0.9"/>')
        s.append(f'<path d="M{ex-8*sc:.1f} {ey-13*sc:.1f} q{8*sc:.1f} {-4*sc:.1f} {16*sc:.1f} {(-1+down*2)*sc:.1f}" fill="none" stroke="#2c231b" stroke-width="{2.4*sc:.1f}" stroke-linecap="round"/>')
    # nose hint + cheek
    s.append(f'<path d="M{cx+tx+turn*7*sc-1:.1f} {ey+11*sc:.1f} q{3*sc:.1f} {5*sc:.1f} {5.5*sc:.1f} {1*sc:.1f}" fill="none" stroke="#bda896" stroke-width="{1.8*sc:.1f}" stroke-linecap="round" opacity="0.75"/>')
    s.append(f'<g clip-path="url(#hc)"><ellipse cx="{cx+tx-rx*0.72:.0f}" cy="{cy+ry*0.18:.0f}" rx="{rx*0.55:.0f}" ry="{ry*0.62:.0f}" fill="#7d7164" opacity="0.22"/></g>')
    if glow > 0:
        s.append(f'<ellipse cx="{cx+tx:.0f}" cy="{cy+ry*0.72:.0f}" rx="{rx*1.15:.0f}" ry="{ry*0.95:.0f}" fill="url(#pglow)" opacity="{glow:.2f}"/>')
    if breath is not None and breath < 0.5:
        k = breath/0.5
        s.append(f'<ellipse cx="{cx+tx+(16+k*34)*sc:.1f}" cy="{cy+ry*0.60+k*12*sc:.1f}" rx="{(12+k*34)*sc:.1f}" ry="{(9+k*22)*sc:.1f}" fill="url(#brg)" opacity="{0.55*(1-k)*(1-k):.2f}"/>')
    s.append('</g>')
    return ''.join(s)

def carbg(t, warm=0.0):
    s=[f'<rect width="310" height="551" fill="url(#carbg)"/>']
    s.append('<rect x="0" y="0" width="310" height="34" fill="#16262c"/>')
    s.append('<rect x="36" y="8" width="104" height="9" rx="4" fill="#e9fbf6" opacity="0.85"/>')
    s.append('<rect x="170" y="8" width="104" height="9" rx="4" fill="#e9fbf6" opacity="0.85"/>')
    s.append('<rect x="24" y="4" width="128" height="17" rx="7" fill="#bde9de" opacity="0.13"/>')
    s.append('<rect x="158" y="4" width="128" height="17" rx="7" fill="#bde9de" opacity="0.13"/>')
    s.append('<rect x="0" y="34" width="310" height="3" fill="#2b4149" opacity="0.8"/>')
    s.append('<rect x="0" y="92" width="310" height="34" fill="#12302f" opacity="0.8"/>')
    s.append('<rect x="8" y="98" width="130" height="22" rx="2" fill="#17403c" opacity="0.8"/>')
    s.append('<rect x="172" y="98" width="130" height="22" rx="2" fill="#13282e" opacity="0.8"/>')
    for wx in (6, 196):
        s.append(f'<rect x="{wx}" y="136" width="108" height="172" rx="8" fill="#050b0e"/>')
        s.append(f'<rect x="{wx}" y="136" width="108" height="172" rx="8" fill="none" stroke="#28434a" stroke-width="3"/>')
        s.append(f'<rect x="{wx+2}" y="138" width="104" height="54" rx="6" fill="#bfe4da" opacity="0.07"/>')
    for i in range(4):
        x = (t*78 + i*46) % 180 - 36
        for wx in (6, 196):
            if -10 < x < 108:
                s.append(f'<rect x="{wx+x:.0f}" y="140" width="11" height="164" fill="#f0c177" opacity="0.16"/>')
                s.append(f'<rect x="{wx+x-14:.0f}" y="140" width="11" height="164" fill="#f0c177" opacity="0.06"/>')
    s.append('<rect x="0" y="308" width="310" height="16" fill="#2a7a6c"/>')
    s.append('<rect x="0" y="324" width="310" height="54" fill="#143b35"/>')
    for i in range(7):
        s.append(f'<rect x="{i*46}" y="324" width="2" height="54" fill="#0a221f" opacity="0.6"/>')
    s.append('<rect x="0" y="378" width="310" height="12" fill="#0b211e"/>')
    s.append('<rect x="114" y="126" width="5" height="186" fill="#4c6b72" opacity="0.5"/>')
    s.append('<rect x="191" y="126" width="5" height="186" fill="#4c6b72" opacity="0.5"/>')
    return ''.join(s)

def svg(body, extra=''):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 310 551">'
            f'<defs>{DEFS}{extra}</defs>{body}<rect width="310" height="551" fill="url(#vg)"/></svg>')

def render(name, n, fn, fps=30):
    d=f'{OUT}/{name}'; os.makedirs(d, exist_ok=True)
    for i in range(n):
        open(f'{d}/f.svg','w').write(fn(i/(n-1), i))
        subprocess.run(['rsvg-convert','-w','1080','-h','1920',f'{d}/f.svg','-o',f'{d}/{i:04d}.png'],check=True)
    os.remove(f'{d}/f.svg')
    subprocess.run(f'ffmpeg -v error -y -framerate {fps} -i {d}/%04d.png -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p {OUT}/{name}.mp4',shell=True,check=True)
    print(name,'ok'); sys.stdout.flush()

def sweepbar(t, speed=1.0):
    x = ((t*speed) % 1.0)*520 - 120
    return f'<rect x="{x:.0f}" y="0" width="86" height="551" fill="url(#sweep)" opacity="0.5" transform="skewX(-14)"/>'

# A. idle close-up, breath, tunnel light sweeping
render('hero_idle', 78, lambda p,i: svg(
    carbg(p*2.6) + hero(turn=-0.12+0.06*math.sin(p*5), down=0.04, breath=(p*2.0)%1.0, sc=1.0, cy=236+2*math.sin(p*4))
    + sweepbar(p, 2.2)))
# B. looking down at phone, screen glow, buzz shake
def phoneframe(p,i):
    shake = 2.4*math.sin(p*120) if p < 0.22 else 0.0
    g = min(1.0, 0.25 + p*1.4)
    body = carbg(p*1.4) + hero(turn=0.05, down=0.85, glow=g, cx=155+shake, cy=228, sc=1.02, breath=(p*1.6)%1.0)
    body += (f'<g transform="translate({155+shake:.1f},0)"><rect x="-34" y="392" width="68" height="112" rx="10" fill="#0d1418"/>'
             f'<rect x="-29" y="398" width="58" height="100" rx="7" fill="#9fd9ea" opacity="{0.22+0.5*g:.2f}"/>'
             f'<rect x="-22" y="416" width="44" height="9" rx="4" fill="#0b1316" opacity="0.5"/>'
             f'<rect x="-22" y="432" width="38" height="9" rx="4" fill="#0b1316" opacity="0.5"/></g>')
    return svg(body)
render('hero_phone', 72, phoneframe)
# C. head turns up toward the speaker
render('hero_look', 60, lambda p,i: svg(
    carbg(p*1.1) + hero(turn=-0.9+1.5*min(1,max(0,(p-0.2)/0.5)), down=0.45-0.45*min(1,max(0,(p-0.2)/0.5)),
                        sc=1.06, cy=232, breath=(p*1.4)%1.0) + sweepbar(p, 1.1)))
# D. stands up: camera tilts, hero rises out of frame bottom
render('hero_stand', 54, lambda p,i: svg(
    carbg(p*1.0) + hero(turn=0.1, down=0.1, sc=1.0+0.38*p, cy=236+52*p-96*p*p, breath=(p*1.8)%1.0)))
# E. reflection in the window, the grin fades in behind it
def reflect(p,i):
    fade = max(0.0, min(1.0, (p-0.42)/0.34))
    body = ['<rect width="310" height="551" fill="#070e11"/>']
    body.append('<rect x="22" y="96" width="266" height="330" rx="10" fill="#03070a"/>')
    for k in range(4):
        x = (p*150 + k*70) % 300
        body.append(f'<rect x="{22+x:.0f}" y="98" width="6" height="326" fill="#ffd79a" opacity="0.07"/>')
    body.append('<g opacity="0.55">' + hero(turn=0.06, down=0.12, sc=0.92, cx=112, cy=226, breath=None) + '</g>')
    if fade > 0.01:
        body.append(f'<g opacity="{fade*0.92:.2f}">')
        body.append(f'<ellipse cx="226" cy="214" rx="40" ry="45" fill="#e4ded2"/>')
        body.append('<path d="M186 206 q0 -44 40 -44 q40 0 40 44 z" fill="#101619"/>')
        body.append('<ellipse cx="226" cy="206" rx="52" ry="7" fill="#0b0f12"/>')
        for sgn in (-1,1):
            ex = 226+16*sgn
            body.append(f'<path d="M{ex-8} 206 q8 8 16 -2 q-8 5 -16 2 z" fill="#141010"/>')
        body.append('<path d="M196 232 Q226 254 256 232 Q226 240 196 232 Z" fill="#120d0c"/>')
        for k in range(1,8):
            fx = 196+60*k/8; u=(k/8-0.5)*2
            body.append(f'<line x1="{fx:.1f}" y1="{233+2*(1-u*u):.1f}" x2="{fx:.1f}" y2="{233+17*(1-u*u):.1f}" stroke="#d8d2c6" stroke-width="1.2" opacity="0.85"/>')
        body.append('</g>')
    body.append('<rect x="22" y="96" width="266" height="330" rx="10" fill="none" stroke="#28434a" stroke-width="3"/>')
    body.append('<rect x="0" y="426" width="310" height="22" fill="#1d4a44"/><rect x="0" y="448" width="310" height="103" fill="#0b1f1c"/>')
    return svg(''.join(body))
render('hero_reflect', 90, reflect)
# F. profile with tunnel lights raking across
render('hero_rake', 60, lambda p,i: svg(
    carbg(p*3.4) + hero(turn=0.62, down=0.08, sc=1.12, cx=132, cy=240, breath=(p*2.2)%1.0)
    + sweepbar(p, 3.0) + sweepbar(p+0.45, 3.0)))
