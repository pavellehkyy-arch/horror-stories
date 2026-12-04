import math, subprocess, os
OUT='anim'; os.makedirs(OUT, exist_ok=True)

def face_svg(grin=1.0, bg=True, scale=1.0, dy=0.0):
    cx, cy = 155.0, 248.0 + dy
    rx, ry = 66*scale, 75*scale
    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 310 551"><defs>',
         '<linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f2efe7"/><stop offset="0.6" stop-color="#ddd8cd"/><stop offset="1" stop-color="#a8a79d"/></linearGradient>',
         '<linearGradient id="bgg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1a1f"/><stop offset="1" stop-color="#04080a"/></linearGradient>',
         '<linearGradient id="rim" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#e8ab4e" stop-opacity="0.85"/><stop offset="1" stop-color="#e8ab4e" stop-opacity="0"/></linearGradient>',
         '<radialGradient id="vg" cx="0.5" cy="0.46" r="0.66"><stop offset="0.32" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.94"/></radialGradient>',
         '</defs>']
    if bg:
        s.append('<rect width="310" height="551" fill="url(#bgg)"/>')
        s.append('<rect x="18" y="0" width="12" height="551" fill="#15262c"/><rect x="280" y="0" width="12" height="551" fill="#15262c"/>')
        s.append('<rect x="30" y="0" width="5" height="551" fill="#d8b43a" opacity="0.55"/><rect x="275" y="0" width="5" height="551" fill="#b89429" opacity="0.5"/>')
        s.append('<rect x="35" y="430" width="240" height="121" fill="#0a1316"/>')
        s.append('<ellipse cx="155" cy="300" rx="150" ry="190" fill="#e8ab4e" opacity="0.07"/>')
    else:
        s.append('<rect width="310" height="551" fill="#05080a"/>')
    # shoulders / coat
    s.append(f'<path d="M{cx-118:.0f} 551 L{cx-96:.0f} {cy+ry*1.45:.0f} Q{cx:.0f} {cy+ry*0.95:.0f} {cx+96:.0f} {cy+ry*1.45:.0f} L{cx+118:.0f} 551 Z" fill="#121a1d"/>')
    s.append(f'<path d="M{cx-26:.0f} {cy+ry*1.5:.0f} q26 -18 52 0 l0 40 l-52 0 z" fill="#0d1416"/>')
    # neck
    s.append(f'<rect x="{cx-17:.0f}" y="{cy+ry*0.72:.0f}" width="34" height="{ry*0.6:.0f}" fill="#b9b4a9"/>')
    # head
    s.append(f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="url(#sk)"/>')
    s.append(f'<ellipse cx="{cx+rx*0.52:.0f}" cy="{cy:.0f}" rx="{rx*0.5:.0f}" ry="{ry*0.92:.0f}" fill="url(#rim)" opacity="0.30"/>')
    # cap
    s.append(f'<path d="M{cx-rx*0.99:.0f} {cy-ry*0.30:.0f} q0 -{ry*0.92:.0f} {rx*0.99:.0f} -{ry*0.92:.0f} q{rx*0.99:.0f} 0 {rx*0.99:.0f} {ry*0.92:.0f} z" fill="#141b1f"/>')
    s.append(f'<ellipse cx="{cx:.0f}" cy="{cy-ry*0.30:.0f}" rx="{rx*1.30:.0f}" ry="{ry*0.14:.0f}" fill="#0c1115"/>')
    s.append(f'<rect x="{cx-16:.0f}" y="{cy-ry*0.86:.0f}" width="32" height="9" rx="3" fill="#2a3338"/>')
    # eyes: thin dark downward crescents
    for sgn in (-1, 1):
        ex = cx + 27*sgn*scale; ey = cy - 6*scale; w = 26*scale
        s.append(f'<path d="M{ex-w/2:.1f} {ey-5*scale:.1f} q{w/2:.1f} {13*scale:.1f} {w:.1f} {-5*scale:.1f} q{-w/2:.1f} {7*scale:.1f} {-w:.1f} {5*scale:.1f} z" fill="#141010"/>')
        s.append(f'<path d="M{ex-w/2:.1f} {ey-11*scale:.1f} q{w/2:.1f} {-6*scale:.1f} {w:.1f} 0" fill="none" stroke="#141010" stroke-width="{2.0*scale:.1f}" stroke-linecap="round"/>')
    # grin
    gw = 50*scale*(0.55+0.45*grin); gy = cy + 33*scale; gh = 15*scale*(0.4+0.6*grin)
    s.append(f'<path d="M{cx-gw:.1f} {gy:.1f} Q{cx:.1f} {gy+gh*2.3:.1f} {cx+gw:.1f} {gy:.1f} Q{cx:.1f} {gy+gh*0.5:.1f} {cx-gw:.1f} {gy:.1f} Z" fill="#120d0c"/>')
    n = 9
    for i in range(1, n):
        fx = cx - gw + 2*gw*i/n
        u = (i/n - 0.5)*2
        depth = gh*2.1*(1-u*u)
        s.append(f'<line x1="{fx:.1f}" y1="{gy+gh*0.18*(1-u*u):.1f}" x2="{fx:.1f}" y2="{gy+depth:.1f}" stroke="#d8d2c6" stroke-width="{1.5*scale:.1f}" opacity="0.85"/>')
    s.append(f'<path d="M{cx-gw:.1f} {gy:.1f} Q{cx:.1f} {gy+gh*0.5:.1f} {cx+gw:.1f} {gy:.1f}" fill="none" stroke="#2a211d" stroke-width="{1.4*scale:.1f}"/>')
    pass
    s.append('<rect width="310" height="551" fill="url(#vg)"/></svg>')
    return ''.join(s)

def render_seq(name, n, fn, fps=30):
    d=f'{OUT}/{name}'; os.makedirs(d, exist_ok=True)
    for i in range(n):
        open(f'{d}/f.svg','w').write(fn(i/(n-1), i))
        subprocess.run(['rsvg-convert','-w','1080','-h','1920',f'{d}/f.svg','-o',f'{d}/{i:04d}.png'],check=True)
    os.remove(f'{d}/f.svg')
    subprocess.run(f'ffmpeg -v error -y -framerate {fps} -i {d}/%04d.png -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p {OUT}/{name}_raw.mp4', shell=True, check=True)
    print(name,'ok')

# the reveal shot: slow push in, grin widens, light flicker
render_seq('faceshot', 102, lambda p,i: face_svg(grin=0.30+0.70*min(1,p*1.45), scale=0.90+0.26*(p**0.7), dy=12-22*(p**0.7)))
# clean plate for the glitch stabs
open(f'{OUT}/face_g.svg','w').write(face_svg(grin=1.0, bg=False, scale=1.12, dy=-6))
subprocess.run(['rsvg-convert','-w','1080','-h','1920',f'{OUT}/face_g.svg','-o',f'{OUT}/face_g.png'],check=True)
print('plate ok')
