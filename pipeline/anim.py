import os, math, subprocess, sys
FPS=30; VB='0 0 310 551'
OUT='anim'; os.makedirs(OUT, exist_ok=True)
FAM='Fira Sans ExtraBold'

def hdr(extra=''):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="{VB}">'
            f'<defs>{extra}</defs><rect width="310" height="551" fill="#05080a"/>')
def smooth(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)

def render(name, nframes, fn):
    d=f'{OUT}/{name}'; os.makedirs(d, exist_ok=True)
    for i in range(nframes):
        open(f'{d}/f.svg','w').write(fn(i/(nframes-1), i))
        subprocess.run(['rsvg-convert','-w','1080','-h','1920',f'{d}/f.svg','-o',f'{d}/{i:04d}.png'],check=True)
    os.remove(f'{d}/f.svg')
    subprocess.run(f'ffmpeg -v error -y -framerate {FPS} -i {d}/%04d.png -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p {OUT}/{name}.mp4',
                   shell=True, check=True)
    print(name, nframes, 'ok'); sys.stdout.flush()

TUNNEL_DEFS = ('<linearGradient id="tw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#17262b"/><stop offset="1" stop-color="#080f12"/></linearGradient>'
 '<linearGradient id="win" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#bfece0"/><stop offset="0.5" stop-color="#4e9c8d"/><stop offset="1" stop-color="#1d4e48"/></linearGradient>'
 '<radialGradient id="vg" cx="0.5" cy="0.48" r="0.72"><stop offset="0.4" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.9"/></radialGradient>')

def ext_pass(p, i, speed=1.0, blur=1.0):
    tx = 330 - (330+980)*smooth(p)*speed
    s = hdr(TUNNEL_DEFS)
    s += '<rect width="310" height="300" fill="url(#tw)"/>'
    for k in range(7):
        s += f'<rect x="{k*46-10}" y="0" width="7" height="300" fill="#24383e" opacity="0.7"/>'
        s += f'<rect x="{k*46+8}" y="34" width="26" height="6" rx="3" fill="#e2b464" opacity="0.5"/>'
    s += '<rect y="430" width="310" height="121" fill="#0e171a"/><rect y="430" width="310" height="9" fill="#9b7430" opacity="0.6"/>'
    for k in range(16):
        s += f'<circle cx="{k*20+8}" cy="443" r="2.4" fill="#6b5420" opacity="0.7"/>'
    s += f'<g transform="translate({tx:.1f},0)">'
    s += '<rect x="0" y="118" width="980" height="300" rx="14" fill="#18272d"/>'
    s += '<rect x="0" y="118" width="980" height="26" rx="10" fill="#2b3e46"/>'
    s += '<rect x="0" y="124" width="980" height="5" fill="#6f8a92" opacity="0.5"/>'
    s += '<rect x="0" y="396" width="980" height="22" fill="#0b1114"/>'
    for k in range(13):
        x = 26 + k*72
        s += f'<rect x="{x}" y="168" width="54" height="96" rx="5" fill="url(#win)" opacity="0.95"/>'
        s += f'<rect x="{x-18*blur}" y="168" width="54" height="96" rx="5" fill="#8fd6c6" opacity="{0.16*blur:.2f}"/>'
        s += f'<rect x="{x-40*blur}" y="168" width="54" height="96" rx="5" fill="#8fd6c6" opacity="{0.07*blur:.2f}"/>'
    for k in range(4):
        x = 150 + k*240
        s += f'<rect x="{x}" y="150" width="62" height="250" rx="4" fill="#101b20"/>'
        s += f'<rect x="{x+28}" y="150" width="5" height="250" fill="#c9a23a" opacity="0.8"/>'
        s += f'<rect x="{x+8}" y="176" width="46" height="74" rx="4" fill="#2b5f59" opacity="0.8"/>'
    s += '</g>'
    for k in range(5):
        y = 150 + k*62
        s += f'<rect x="0" y="{y}" width="310" height="{2+k%3}" fill="#cdeee4" opacity="{0.05+0.03*(k%2):.2f}"/>'
    s += '<rect width="310" height="551" fill="url(#vg)"/></svg>'
    return s

def window_streak(p, i):
    off = (p*310*2.2) % 62
    s = hdr('<linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a2b31"/><stop offset="1" stop-color="#070d10"/></linearGradient>'
            '<radialGradient id="vg" cx="0.5" cy="0.46" r="0.7"><stop offset="0.4" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.9"/></radialGradient>'
            '<clipPath id="w"><rect x="32" y="130" width="246" height="268" rx="10"/></clipPath>')
    s += '<rect width="310" height="551" fill="url(#a)"/><rect width="310" height="26" fill="#cfeee6" opacity="0.5"/>'
    s += '<rect x="20" y="118" width="270" height="292" rx="14" fill="#16262c"/><rect x="26" y="124" width="258" height="280" rx="12" fill="#0c171b"/>'
    s += '<rect x="32" y="130" width="246" height="268" rx="10" fill="#03070a"/>'
    s += '<g clip-path="url(#w)">'
    for k in range(-2, 7):
        x = 32 + k*62 - off
        s += f'<rect x="{x:.1f}" y="130" width="10" height="268" fill="#ffd79a" opacity="0.13"/>'
        s += f'<rect x="{x+26:.1f}" y="130" width="4" height="268" fill="#cfeee6" opacity="0.08"/>'
    for k in range(9):
        y = 146 + k*30
        w = 240; o = 0.22 + 0.16*((k+i) % 3)
        s += f'<rect x="{30 - (p*40+k*7)%40:.1f}" y="{y}" width="{w}" height="{3+k%4}" fill="#ffcf83" opacity="{o:.2f}"/>'
    s += f'<ellipse cx="{150+30*math.sin(p*6):.0f}" cy="250" rx="90" ry="46" fill="#ffd79a" opacity="0.06"/>'
    s += '</g><rect x="32" y="130" width="246" height="268" rx="10" fill="none" stroke="#2c474f" stroke-width="2"/>'
    s += '<rect y="410" width="310" height="141" fill="#0a1418"/><rect x="8" y="420" width="294" height="52" rx="6" fill="#163934"/><rect x="8" y="420" width="294" height="12" rx="6" fill="#3a7d70"/>'
    s += '<rect y="40" width="310" height="70" fill="#101d21"/><rect x="46" y="58" width="218" height="10" rx="3" fill="#cfeee6" opacity="0.55"/>'
    s += '<rect width="310" height="551" fill="url(#vg)"/></svg>'
    return s

def doors(p, i):
    o = smooth(max(0.0, (p-0.18)/0.62)) * 86
    glow = smooth(max(0.0, (p-0.22)/0.6))
    s = hdr('<linearGradient id="sk" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#2a3d45"/><stop offset="0.45" stop-color="#16252b"/><stop offset="1" stop-color="#0d171b"/></linearGradient>'
            '<linearGradient id="amb" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#e0a94e" stop-opacity="0.30"/><stop offset="1" stop-color="#e0a94e" stop-opacity="0"/></linearGradient>'
            '<linearGradient id="inn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#16303a"/><stop offset="1" stop-color="#050b0e"/></linearGradient>'
            '<radialGradient id="vg" cx="0.5" cy="0.46" r="0.72"><stop offset="0.4" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.92"/></radialGradient>')
    s += '<rect width="310" height="551" fill="url(#sk)"/>'
    for y in (54, 96, 470, 506):
        s += f'<rect y="{y}" width="310" height="3" fill="#43606a" opacity="0.45"/>'
    s += '<rect y="0" width="310" height="54" fill="#0f1a1f"/><rect x="60" y="18" width="190" height="12" rx="4" fill="#cfeee6" opacity="0.5"/>'
    s += '<rect x="44" y="104" width="222" height="356" rx="4" fill="#060c0f"/>'
    s += '<rect x="44" y="104" width="222" height="356" rx="4" fill="url(#inn)"/>'
    s += f'<g opacity="{glow:.2f}">'
    s += '<rect x="56" y="128" width="198" height="60" fill="#0a1a1f"/>'
    s += '<rect x="60" y="136" width="190" height="7" rx="3" fill="#cfeee6" opacity="0.75"/>'
    s += '<rect x="56" y="330" width="90" height="46" rx="4" fill="#1b4c45"/><rect x="164" y="330" width="90" height="46" rx="4" fill="#1b4c45"/>'
    s += '<rect x="56" y="376" width="198" height="84" fill="#091316"/>'
    s += '<path d="M132 330 l0 -52 q0 -24 23 -24 q23 0 23 24 l0 52 z" fill="#0c1417"/>'
    s += '<circle cx="155" cy="240" r="17" fill="#18252a"/>'
    s += '</g>'
    s += f'<rect x="44" y="104" width="{111-o:.1f}" height="356" fill="#1a2a31"/>'
    s += f'<rect x="{155+o:.1f}" y="104" width="{111-o:.1f}" height="356" fill="#1a2a31"/>'
    s += f'<rect x="56" y="128" width="{max(0,87-o):.1f}" height="200" rx="4" fill="#07141a" opacity="0.95"/>'
    s += f'<rect x="{155+o+12:.1f}" y="128" width="{max(0,87-o):.1f}" height="200" rx="4" fill="#07141a" opacity="0.95"/>'
    s += f'<rect x="{151-o:.1f}" y="104" width="4" height="356" fill="#d8b43a"/>'
    s += f'<rect x="{155+o:.1f}" y="104" width="4" height="356" fill="#d8b43a"/>'
    s += f'<rect x="{147-o:.1f}" y="104" width="4" height="356" fill="#0a0f12"/>'
    s += f'<rect x="{159+o:.1f}" y="104" width="4" height="356" fill="#0a0f12"/>'
    s += '<rect y="460" width="310" height="91" fill="#0a1114"/>'
    s += f'<rect y="460" width="310" height="91" fill="url(#amb)" opacity="{0.5+0.5*glow:.2f}"/>'
    s += f'<polygon points="{80-o*0.3:.0f},460 {230+o*0.3:.0f},460 {270+o*0.6:.0f},551 {40-o*0.6:.0f},551" fill="#8fd6c6" opacity="{0.10*glow:.2f}"/>'
    s += '<rect width="310" height="551" fill="url(#vg)"/></svg>'
    return s

def choice(p, i):
    def pop(t0, t1):
        if p < t0: return None
        k = smooth(min(1.0, (p-t0)/(t1-t0)))
        return 0.88 + 0.12*k + (0.03*math.sin((1-k)*math.pi*2) if k < 1 else 0), k
    s = hdr('<linearGradient id="L" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0d2b2c" stop-opacity="0.9"/><stop offset="1" stop-color="#05080a" stop-opacity="0"/></linearGradient>'
            '<linearGradient id="R" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#36230c" stop-opacity="0.95"/><stop offset="1" stop-color="#05080a" stop-opacity="0"/></linearGradient>'
            '<radialGradient id="vg" cx="0.5" cy="0.5" r="0.75"><stop offset="0.45" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.85"/></radialGradient>')
    s += '<rect width="310" height="551" fill="#05080a"/><rect width="200" height="551" fill="url(#L)"/><rect x="110" width="200" height="551" fill="url(#R)"/>'
    s += f'<text x="155" y="94" text-anchor="middle" font-family="{FAM}" font-size="15" fill="#8ea7a4" letter-spacing="2">ONE OF THEM IS LYING</text>'
    s += '<rect x="112" y="108" width="86" height="2" fill="#3c5a57"/>'
    r = pop(0.05, 0.28)
    if r:
        sc, k = r
        s += f'<g transform="translate(155,196) scale({sc:.3f}) translate(-155,-196)" opacity="{min(1,k*1.6):.2f}">'
        s += '<rect x="26" y="146" width="258" height="100" rx="14" fill="#0e3330" stroke="#2f7d72" stroke-width="2"/>'
        s += '<circle cx="62" cy="182" r="19" fill="#2f7d72"/>'
        s += f'<text x="62" y="190" text-anchor="middle" font-family="{FAM}" font-size="24" fill="#04100f">1</text>'
        s += f'<text x="90" y="192" font-family="{FAM}" font-size="31" fill="#eafaf6">STAY SEATED</text>'
        s += f'<text x="46" y="222" font-family="{FAM}" font-size="13" fill="#7fb3ab">trust the voice that knows your name</text>'
        s += '</g>'
    r = pop(0.26, 0.49)
    if r:
        sc, k = r
        s += f'<g transform="translate(155,330) scale({sc:.3f}) translate(-155,-330)" opacity="{min(1,k*1.6):.2f}">'
        s += '<rect x="26" y="280" width="258" height="100" rx="14" fill="#3a2609" stroke="#c08a2c" stroke-width="2"/>'
        s += '<circle cx="62" cy="316" r="19" fill="#c08a2c"/>'
        s += f'<text x="62" y="324" text-anchor="middle" font-family="{FAM}" font-size="24" fill="#1a1204">2</text>'
        s += f'<text x="90" y="326" font-family="{FAM}" font-size="31" fill="#fdf2dd">GET OFF</text>'
        s += f'<text x="46" y="356" font-family="{FAM}" font-size="13" fill="#d2a757">trust the man who sees you through</text>'
        s += f'<text x="46" y="372" font-family="{FAM}" font-size="13" fill="#d2a757">a blind camera</text>'
        s += '</g>'
    r = pop(0.50, 0.70)
    if r:
        sc, k = r
        s += f'<g transform="translate(155,452) scale({sc:.3f}) translate(-155,-452)" opacity="{min(1,k*1.8):.2f}">'
        s += f'<text x="155" y="446" text-anchor="middle" font-family="{FAM}" font-size="40" fill="#ffffff">WHO DO YOU</text>'
        s += f'<text x="155" y="492" text-anchor="middle" font-family="{FAM}" font-size="40" fill="#ffffff">TRUST?</text>'
        s += '</g>'
    if p > 0.72:
        a = 0.30 + 0.30*math.sin(p*26)
        s += f'<text x="155" y="524" text-anchor="middle" font-family="{FAM}" font-size="13" fill="#9fb6b3" opacity="{a:.2f}">COMMENT 1 OR 2</text>'
    s += '<rect width="310" height="551" fill="url(#vg)"/></svg>'
    return s

render('ext1', 60, lambda p,i: ext_pass(p,i,1.0,1.0))
render('ext2', 52, lambda p,i: ext_pass(1-p*0.55,i,1.0,0.6))
render('win', 84, window_streak)
render('doors', 120, doors)
render('choice', 126, choice)
