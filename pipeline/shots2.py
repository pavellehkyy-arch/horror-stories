import math, os, subprocess, sys
OUT='anim'

def wrap_svg(defs, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 310 551">'
            f'<defs>{defs}</defs>{body}</svg>')

def render(name,n,fn,fps=30):
    d=f'{OUT}/{name}'; os.makedirs(d,exist_ok=True)
    for i in range(n):
        open(f'{d}/f.svg','w').write(fn(i/(n-1),i))
        subprocess.run(['rsvg-convert','-w','1080','-h','1920',f'{d}/f.svg','-o',f'{d}/{i:04d}.png'],check=True)
    os.remove(f'{d}/f.svg')
    subprocess.run(f'ffmpeg -v error -y -framerate {fps} -i {d}/%04d.png -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p {OUT}/{name}.mp4',shell=True,check=True)
    print(name,'ok'); sys.stdout.flush()

# ---------------- window view -------------------
WDEF=('<linearGradient id="far" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6a5636"/><stop offset="1" stop-color="#2e2516"/></linearGradient>'
 '<linearGradient id="refl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9fd2c6" stop-opacity="0.16"/><stop offset="1" stop-color="#9fd2c6" stop-opacity="0.02"/></linearGradient>'
 '<linearGradient id="car" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a2b31"/><stop offset="1" stop-color="#070d10"/></linearGradient>'
 '<radialGradient id="vg" cx="0.5" cy="0.46" r="0.70"><stop offset="0.38" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.72"/></radialGradient>'
 '<clipPath id="wc"><rect x="26" y="112" width="258" height="300" rx="12"/></clipPath>')

def win2(p,i):
    X0,X1 = 26, 284
    b=['<rect width="310" height="551" fill="url(#car)"/>']
    b.append('<rect width="310" height="24" fill="#cfeee6" opacity="0.42"/>')
    b.append('<rect x="10" y="92" width="290" height="340" rx="16" fill="#16262c"/>')
    b.append('<rect x="16" y="98" width="278" height="328" rx="14" fill="#0b1519"/>')
    b.append('<rect x="26" y="112" width="258" height="300" rx="12" fill="#05090b"/>')
    b.append('<g clip-path="url(#wc)">')
    # far wall (slowest)
    f0 = (p*300) % 90
    b.append('<rect x="26" y="112" width="258" height="300" fill="url(#far)"/>')
    for k in range(-1,5):
        x = X0 + k*90 - f0
        b.append(f'<rect x="{x:.0f}" y="112" width="44" height="300" fill="#8a6f3f" opacity="0.28"/>')
        b.append(f'<rect x="{x+54:.0f}" y="150" width="30" height="120" fill="#b08d4c" opacity="0.22"/>')
    for k in range(-1,9):
        y = 128 + k*26
        b.append(f'<rect x="26" y="{y}" width="258" height="1.6" fill="#2b2214" opacity="0.45"/>')
    # station name board
    nb = X0 + 120 - (p*420) % 620
    b.append(f'<rect x="{nb:.0f}" y="176" width="150" height="46" rx="3" fill="#120d07"/>')
    b.append(f'<rect x="{nb+5:.0f}" y="181" width="140" height="36" fill="#e8bd6b" opacity="0.9"/>')
    b.append(f'<rect x="{nb+16:.0f}" y="193" width="118" height="12" rx="2" fill="#6b4a14" opacity="0.65"/>')
    # mid layer: pillars, benches, bins
    m0 = (p*760) % 150
    for k in range(-1,5):
        x = X0 + k*150 - m0
        b.append(f'<rect x="{x:.0f}" y="112" width="26" height="300" fill="#6b5120"/>')
        b.append(f'<rect x="{x:.0f}" y="112" width="8" height="300" fill="#a67f32" opacity="0.6"/>')
        
        b.append(f'<rect x="{x+46:.0f}" y="286" width="62" height="12" rx="3" fill="#3b3016"/>')
        b.append(f'<rect x="{x+52:.0f}" y="298" width="8" height="24" fill="#2a2210"/>')
        b.append(f'<rect x="{x+98:.0f}" y="298" width="8" height="24" fill="#2a2210"/>')
        b.append(f'<rect x="{x+124:.0f}" y="262" width="22" height="60" rx="4" fill="#332a14"/>')
    # ceiling strip lights (fast)
    l0 = (p*1500) % 110
    for k in range(-1,6):
        x = X0 + k*110 - l0
        b.append(f'<rect x="{x:.0f}" y="124" width="56" height="9" rx="4" fill="#ffe6b4" opacity="0.85"/>')
        b.append(f'<rect x="{x-30:.0f}" y="124" width="56" height="9" rx="4" fill="#ffe6b4" opacity="0.25"/>')
        b.append(f'<rect x="{x-62:.0f}" y="124" width="56" height="9" rx="4" fill="#ffe6b4" opacity="0.10"/>')
        b.append(f'<ellipse cx="{x+28:.0f}" cy="150" rx="54" ry="30" fill="#ffd79a" opacity="0.10"/>')
    # near blurred edge (fastest)
    n0 = (p*2400) % 70
    for k in range(-1,7):
        x = X0 + k*70 - n0
        b.append(f'<rect x="{x:.0f}" y="374" width="34" height="38" fill="#1d1409" opacity="0.6"/>')
        b.append(f'<rect x="{x-24:.0f}" y="374" width="34" height="38" fill="#1d1409" opacity="0.25"/>')
    b.append('<rect x="26" y="396" width="258" height="16" fill="#0b0803" opacity="0.7"/>')
    # glass: interior reflection ghost + grime
    b.append('<rect x="26" y="112" width="258" height="300" fill="url(#refl)"/>')
    b.append('<rect x="54" y="126" width="9" height="276" fill="#cfeee6" opacity="0.10"/>')
    b.append('<rect x="248" y="126" width="9" height="276" fill="#cfeee6" opacity="0.08"/>')
    
    
    for gx,gy,gr in ((78,180,1.5),(140,330,1.1),(222,160,1.3),(96,352,0.9),(262,286,1.2),(174,210,0.8)):
        b.append(f'<circle cx="{gx}" cy="{gy}" r="{gr}" fill="#cfe9e4" opacity="0.16"/>')
    b.append('</g>')
    b.append('<rect x="26" y="112" width="258" height="300" rx="12" fill="none" stroke="#2c474f" stroke-width="3"/>')
    b.append('<rect x="152" y="112" width="6" height="300" fill="#1d3238"/>')
    b.append('<rect x="14" y="418" width="282" height="18" rx="6" fill="#1d4a44"/>')
    b.append('<rect x="0" y="436" width="310" height="115" fill="#0c2320"/>')
    b.append('<rect x="22" y="452" width="120" height="56" rx="6" fill="#163934"/>')
    b.append('<rect x="168" y="452" width="120" height="56" rx="6" fill="#143531"/>')
    b.append('<rect width="310" height="551" fill="url(#vg)"/>')
    return wrap_svg(WDEF, ''.join(b))

render('win2', 96, win2)

# ---------------- phone ----------------
PDEF=('<linearGradient id="body" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#36424a"/><stop offset="0.5" stop-color="#141e23"/><stop offset="1" stop-color="#2a353c"/></linearGradient>'
 '<linearGradient id="bg2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#102024"/><stop offset="1" stop-color="#05090b"/></linearGradient>'
 '<radialGradient id="scr" cx="0.5" cy="0.4" r="0.7"><stop offset="0" stop-color="#9fd9ea" stop-opacity="0.30"/><stop offset="1" stop-color="#9fd9ea" stop-opacity="0"/></radialGradient>'
 '<radialGradient id="vg" cx="0.5" cy="0.46" r="0.72"><stop offset="0.4" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.9"/></radialGradient>'
 '<clipPath id="sc"><rect x="40" y="96" width="230" height="392" rx="18"/></clipPath>')
FS='DejaVu Sans'

def bubble(x, y, lines, fs=13, bold=True, w=None, fill='#2b343b', col='#ffffff', op=1.0, sc=1.0, oy=0.0):
    lw = max(len(l) for l in lines)
    bw = w if w else min(186, lw*fs*0.60 + 22)
    bh = len(lines)*(fs+6) + 14
    g=[f'<g transform="translate({x:.1f},{y+oy:.1f}) scale({sc:.3f})" opacity="{op:.2f}">']
    g.append(f'<rect x="0" y="0" width="{bw:.0f}" height="{bh:.0f}" rx="{min(16,bh/2):.0f}" fill="{fill}"/>')
    for i,l in enumerate(lines):
        g.append(f'<text x="12" y="{18+i*(fs+6):.0f}" font-family="{FS}" font-size="{fs}" '
                 f'{"font-weight=\"bold\"" if bold else ""} fill="{col}">{l}</text>')
    g.append('</g>')
    return ''.join(g), bh

def phone_frame(p, msg_lines, prior, stamp, banner_lines, typing_until=0.34, land=0.42):
    shake = 0.0
    if land <= p < land+0.16: shake = 3.4*math.sin((p-land)*150)
    px = 155 + shake
    b=['<rect width="310" height="551" fill="url(#bg2)"/>']
    b.append('<rect x="0" y="330" width="310" height="22" fill="#1d4a44" opacity="0.7"/>')
    b.append('<rect x="0" y="352" width="310" height="199" fill="#102c28" opacity="0.65"/>')
    b.append(f'<ellipse cx="{px:.0f}" cy="290" rx="150" ry="190" fill="url(#scr)"/>')
    b.append(f'<g transform="translate({px-155:.1f},0)">')
    b.append('<rect x="30" y="86" width="250" height="412" rx="26" fill="url(#body)"/>')
    b.append('<rect x="36" y="92" width="238" height="400" rx="22" fill="#05090b"/>')
    b.append('<rect x="40" y="96" width="230" height="392" rx="18" fill="#0a0e11"/>')
    b.append('<g clip-path="url(#sc)">')
    b.append('<rect x="40" y="96" width="230" height="58" fill="#161c21"/>')
    b.append('<circle cx="155" cy="114" r="12" fill="#33484f"/>')
    b.append('<circle cx="155" cy="110" r="4.4" fill="#8fa5ab"/>')
    b.append('<path d="M148 118 q7 -9 14 0 q-7 -5 -14 0 z" fill="#8fa5ab"/>')
    b.append(f'<text x="155" y="142" text-anchor="middle" font-family="{FS}" font-size="13" font-weight="bold" fill="#e6edef">Dad</text>')
    b.append('<rect x="40" y="153" width="230" height="1" fill="#242d33"/>')
    b.append(f'<text x="155" y="174" text-anchor="middle" font-family="{FS}" font-size="9.5" fill="#6d7e84">{stamp}</text>')
    y = 186
    for ln, fsz, dim in prior:
        s2,bh = bubble(52, y, ln, fs=fsz, bold=False, fill='#232b31', col='#9fb0b6')
        b.append(s2); y += bh + 8
    if p < typing_until:
        b.append(f'<g transform="translate(52,{y})"><rect x="0" y="0" width="56" height="30" rx="15" fill="#232b31"/>')
        for k in range(3):
            a = 0.35 + 0.55*abs(math.sin(p*26 + k*1.1))
            b.append(f'<circle cx="{16+k*12}" cy="15" r="3.6" fill="#9fb0b6" opacity="{a:.2f}"/>')
        b.append('</g>')
    else:
        k = min(1.0, (p-typing_until)/max(0.001,(land-typing_until)))
        k = k*k*(3-2*k)
        s2,bh = bubble(52, y, msg_lines, fs=13, bold=True, fill='#2f7d72', col='#ffffff',
                       op=min(1,k*1.6), sc=0.86+0.14*k, oy=16*(1-k))
        b.append(s2)
        if p > land+0.08:
            b.append(f'<text x="250" y="{y+bh+28}" text-anchor="end" font-family="{FS}" font-size="8.5" fill="#5f7076">Delivered</text>')
    b.append('<rect x="40" y="440" width="230" height="48" fill="#0a0e11"/>')
    b.append('<rect x="54" y="452" width="170" height="26" rx="13" fill="none" stroke="#2b353a" stroke-width="1.2"/>')
    b.append(f'<text x="66" y="469" font-family="{FS}" font-size="10" fill="#4d5c62">iMessage</text>')
    b.append('<circle cx="246" cy="465" r="11" fill="#1d2b31"/>')
    b.append('<path d="M241 465 l9 0 m-3.5 -3.5 l3.5 3.5 l-3.5 3.5" fill="none" stroke="#7d9199" stroke-width="1.5" stroke-linecap="round"/>')
    b.append('</g>')
    b.append('<rect x="124" y="490" width="62" height="4" rx="2" fill="#2a353c"/>')
    b.append('</g>')
    # notification banner slides down after landing
    if p > land:
        k = min(1.0, (p-land)/0.18); k = k*k*(3-2*k)
        if p > land+0.46: k = max(0.0, 1 - (p-land-0.46)/0.14)
        bh2 = 26 + len(banner_lines)*16
        yb = -bh2 + (34+bh2)*k
        b.append(f'<g opacity="{min(1,k*1.4):.2f}"><rect x="18" y="{yb:.0f}" width="274" height="{bh2}" rx="16" fill="#262d32" opacity="0.97"/>')
        b.append(f'<rect x="18" y="{yb:.0f}" width="274" height="{bh2}" rx="16" fill="none" stroke="#3f4a50" stroke-width="1"/>')
        b.append(f'<rect x="32" y="{yb+12:.0f}" width="34" height="34" rx="9" fill="#2f8a6e"/>')
        b.append(f'<path d="M41 {yb+24:.0f} h17 a3 3 0 0 1 3 3 v8 a3 3 0 0 1 -3 3 h-9 l-5 4 v-4 h-3 a3 3 0 0 1 -3 -3 v-8 a3 3 0 0 1 3 -3 z" fill="#eaf5f1"/>')
        b.append(f'<text x="76" y="{yb+26:.0f}" font-family="{FS}" font-size="13" font-weight="bold" fill="#fff">Dad</text>')
        b.append(f'<text x="278" y="{yb+25:.0f}" text-anchor="end" font-family="{FS}" font-size="10" fill="#97a4a9">now</text>')
        for i,l in enumerate(banner_lines):
            b.append(f'<text x="76" y="{yb+43+i*15:.0f}" font-family="{FS}" font-size="11" fill="#d2dadd">{l}</text>')
        b.append('</g>')
    b.append('<rect width="310" height="551" fill="url(#vg)"/>')
    return wrap_svg(PDEF, ''.join(b))

