import os, math, subprocess, sys, random
FPS=30; OUT='anim'; os.makedirs(OUT, exist_ok=True)
VPX0, VPY0, F = 150.0, 272.0, 116.0
HW, FLOOR, CEIL = 1.30, 1.05, -1.05
SP = 1.05
ZN, ZF = 0.42, 10.0
VPX, VPY = VPX0, VPY0

def P(x, y, z):
    z = max(z, 0.30)
    return (VPX + x*F/z, VPY + y*F/z)
def quad(p1,p2,p3,p4,fill,op=1.0,extra=''):
    pts=' '.join(f'{a:.1f},{b:.1f}' for a,b in (p1,p2,p3,p4))
    o=f' opacity="{op:.3f}"' if op<1 else ''
    return f'<polygon points="{pts}" fill="{fill}"{o}{extra}/>'
def fog(z): # distance haze
    return max(0.0, min(0.90, (z-1.25)/6.2))

def frame(t, seed=7):
    rnd = random.Random(seed)
    global VPX, VPY
    VPX = VPX0 + 2.6*math.sin(t*0.63) + 1.2*math.sin(t*1.41)
    VPY = VPY0 + 1.8*math.sin(t*0.88)
    trav = t*1.02
    # flicker: global + one stuttering strip
    fl = 1.0
    ph = (t*1.7) % 6.0
    if ph < 0.22: fl = 0.55 + 0.45*abs(math.sin(ph*60))
    elif 3.0 < ph < 3.16: fl = 0.42
    glob = 0.93 + 0.07*math.sin(t*9.1) * (1 if ph>0.3 else 0.3)

    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 310 551">',
         '<defs>',
         '<linearGradient id="tube" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#eafdf8"/><stop offset="1" stop-color="#9fd2c6"/></linearGradient>',
         '<linearGradient id="glass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0e1c21"/><stop offset="0.6" stop-color="#030607"/><stop offset="1" stop-color="#0a1418"/></linearGradient>',
         '<radialGradient id="vg" cx="0.5" cy="0.50" r="0.70"><stop offset="0.34" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.94"/></radialGradient>',
         '<radialGradient id="pool" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#8fd3c6" stop-opacity="0.22"/><stop offset="1" stop-color="#8fd3c6" stop-opacity="0"/></radialGradient>',
         '</defs>',
         '<rect width="310" height="551" fill="#040709"/>']

    # far end wall
    a=P(-HW,CEIL,ZF); b=P(HW,CEIL,ZF); c=P(HW,FLOOR,ZF); d=P(-HW,FLOOR,ZF)
    s.append(quad(a,b,c,d,'#071014'))
    s.append(f'<rect x="{a[0]+6:.1f}" y="{a[1]+7:.1f}" width="{(b[0]-a[0])-12:.1f}" height="{(d[1]-a[1])-13:.1f}" fill="#050b0e"/>')
    dz=P(0,CEIL*0.55,ZF)
    s.append(f'<rect x="{dz[0]-11:.1f}" y="{dz[1]-4:.1f}" width="22" height="8" rx="1" fill="#04100e"/>')
    s.append(f'<text x="{dz[0]:.1f}" y="{dz[1]+2.6:.1f}" text-anchor="middle" font-family="DejaVu Sans Mono" font-size="6" fill="#3f9c88">1:04</text>')

    bays=[]
    k0 = int(trav/SP)
    for k in range(k0, k0+14):
        z = k*SP - trav + ZN
        if ZN-SP < z < ZF: bays.append(z)
    bays.sort(reverse=True)

    for z in bays:
        z2 = z+SP
        if z2 <= 0.30: continue
        h = fog(z)
        rb1=P(-HW,CEIL,z); rb2=P(HW,CEIL,z)
        # ceiling panel
        s.append(quad(P(-HW,CEIL,z2),P(HW,CEIL,z2),P(HW,CEIL,z),P(-HW,CEIL,z),'#15262c',1-h*0.75))
        s.append(quad(P(-0.16,CEIL,z2),P(0.16,CEIL,z2),P(0.16,CEIL,z),P(-0.16,CEIL,z),'#0e1b20',1-h*0.8))
        for vv in (-0.10,-0.03,0.04,0.11):
            va=P(vv,CEIL,z2); vb=P(vv,CEIL,z)
            s.append(f'<line x1="{va[0]:.1f}" y1="{va[1]:.1f}" x2="{vb[0]:.1f}" y2="{vb[1]:.1f}" stroke="#1d3138" stroke-width="{max(0.3,1.0/z):.2f}" opacity="{1-h:.2f}"/>')
        # floor
        s.append(quad(P(-HW,FLOOR,z2),P(HW,FLOOR,z2),P(HW,FLOOR,z),P(-HW,FLOOR,z),'#080f12',1-h*0.6))
        s.append(f'<line x1="{rb1[0]:.1f}" y1="{rb1[1]:.1f}" x2="{rb2[0]:.1f}" y2="{rb2[1]:.1f}" stroke="#223b42" stroke-width="{max(0.5,1.8/z):.2f}" opacity="{1-h*0.85:.2f}"/>')
        for sgn in (-1,1):
            X = HW*sgn
            # wall
            s.append(quad(P(X,CEIL,z2),P(X,CEIL,z),P(X,FLOOR,z),P(X,FLOOR,z2),
                          '#13232a' if sgn<0 else '#0e1b21',1-h*0.7))
            # window
            s.append(quad(P(X,-0.38,z2),P(X,-0.38,z),P(X,0.12,z),P(X,0.12,z2),'url(#glass)',1-h*0.5))
            ph = ((z + trav*2.2) % 1.45)/1.45
            if ph < 0.30:
                gl = (1-abs(ph/0.30-0.5)*2)
                s.append(quad(P(X,-0.33,z2),P(X,-0.33,z),P(X,0.06,z),P(X,0.06,z2),'#f0c177',(1-h)*0.42*gl))
                s.append(quad(P(X,-0.36,z2),P(X,-0.36,z),P(X,0.10,z),P(X,0.10,z2),'#f0c177',(1-h)*0.14*gl))
            s.append(quad(P(X,-0.38,z2),P(X,-0.38,z),P(X,-0.18,z),P(X,-0.18,z2),'#bfe4da',(1-h)*0.10))
            s.append(quad(P(X,-0.40,z2),P(X,-0.40,z),P(X,-0.355,z),P(X,-0.355,z2),'#28434a',1-h*0.6))
            s.append(quad(P(X,0.12,z2),P(X,0.12,z),P(X,0.155,z),P(X,0.155,z2),'#28434a',1-h*0.6))
            mm1=P(X,-0.40,z); mm2=P(X,0.155,z)
            s.append(f'<line x1="{mm1[0]:.1f}" y1="{mm1[1]:.1f}" x2="{mm2[0]:.1f}" y2="{mm2[1]:.1f}" stroke="#28434a" stroke-width="{max(0.5,2.2/z):.2f}" opacity="{1-h*0.7:.2f}"/>')
            # ad / map strip above window
            s.append(quad(P(X,-0.74,z2),P(X,-0.74,z),P(X,-0.46,z),P(X,-0.46,z2),
                          '#12302f' if sgn<0 else '#101f25',1-h*0.7))
            # seat back + cushion
            s.append(quad(P(X,0.16,z2),P(X,0.16,z),P(X,0.46,z),P(X,0.46,z2),'#0e2f2b',1-h*0.6))
            s.append(quad(P(X,0.46,z2),P(X,0.46,z),P(X*0.56,0.50,z),P(X*0.56,0.50,z2),'#164a42',1-h*0.55))
            s.append(quad(P(X*0.56,0.50,z2),P(X*0.56,0.50,z),P(X*0.56,FLOOR,z),P(X*0.56,FLOOR,z2),'#071a17',1-h*0.6))
            for q in (0.30, 0.62):
                qa=P(X*(1-q*0.44),0.46+q*0.04,z2); qb=P(X*(1-q*0.44),0.46+q*0.04,z)
                s.append(f'<line x1="{qa[0]:.1f}" y1="{qa[1]:.1f}" x2="{qb[0]:.1f}" y2="{qb[1]:.1f}" stroke="#2a7a6c" stroke-width="{max(0.3,1.1/z):.2f}" opacity="{(1-h)*0.45:.2f}"/>')
            s.append(quad(P(X*0.56,0.50,z2),P(X*0.56,0.50,z),P(X*0.56,0.66,z),P(X*0.56,0.66,z2),'#050f0d',(1-h)*0.55))
            # seat divider
            m=P(X,0.16,z); m2=P(X,0.50,z)
            s.append(f'<line x1="{m[0]:.1f}" y1="{m[1]:.1f}" x2="{m2[0]:.1f}" y2="{m2[1]:.1f}" stroke="#07211d" stroke-width="{max(0.4,1.6/z):.2f}" opacity="{1-h:.2f}"/>')
            # ceiling light strip
            lx = 0.56*sgn
            s.append(quad(P(lx-0.042,CEIL,z2),P(lx+0.042,CEIL,z2),P(lx+0.042,CEIL,z),P(lx-0.042,CEIL,z),
                          'url(#tube)',(1-h*0.55)*(fl if sgn<0 else 1.0)*glob))
            s.append(quad(P(lx-0.14,CEIL,z2),P(lx+0.14,CEIL,z2),P(lx+0.14,CEIL,z),P(lx-0.14,CEIL,z),
                          '#bde9de',0.10*(1-h)*(fl if sgn<0 else 1.0)))
            # light pool on floor
            pf=P(lx,FLOOR,z+SP*0.5); rr=max(4, 30/ (z+0.4))
            s.append(f'<ellipse cx="{pf[0]:.1f}" cy="{pf[1]:.1f}" rx="{rr:.1f}" ry="{rr*0.42:.1f}" fill="url(#pool)" opacity="{(1-h)*0.75*(fl if sgn<0 else 1):.2f}"/>')
            st1=P(lx,FLOOR,z2); st2=P(lx,FLOOR,z)
            s.append(f'<line x1="{st1[0]:.1f}" y1="{st1[1]:.1f}" x2="{st2[0]:.1f}" y2="{st2[1]:.1f}" stroke="#8fd3c6" stroke-width="{max(1.0,7.0/z):.2f}" opacity="{(1-h)*0.16*(fl if sgn<0 else 1):.2f}"/>')
            br=P(0.96*sgn,-0.78,z)
            s.append(f'<line x1="{br[0]:.1f}" y1="{br[1]:.1f}" x2="{P(1.22*sgn,-0.86,z)[0]:.1f}" y2="{P(1.22*sgn,-0.86,z)[1]:.1f}" stroke="#4a656c" stroke-width="{max(0.4,2.0/z):.2f}" opacity="{1-h:.2f}"/>')
            # grab rail
            r1=P(0.96*sgn,-0.70,z2); r2=P(0.96*sgn,-0.70,z)
            s.append(f'<line x1="{r1[0]:.1f}" y1="{r1[1]:.1f}" x2="{r2[0]:.1f}" y2="{r2[1]:.1f}" stroke="#5f828a" stroke-width="{max(0.5,3.0/z):.2f}" opacity="{1-h*0.8:.2f}"/>')
            # hanging strap
            if z > 1.0:
                hx=P(0.96*sgn,-0.70,z+SP*0.45); hb=P(0.96*sgn,-0.44,z+SP*0.45)
                sw=max(0.4,1.8/z)
                s.append(f'<line x1="{hx[0]:.1f}" y1="{hx[1]:.1f}" x2="{hb[0]:.1f}" y2="{hb[1]:.1f}" stroke="#4c6b72" stroke-width="{sw:.2f}" opacity="{1-h:.2f}"/>')
                er=max(1.2,11/z)
                s.append(f'<ellipse cx="{hb[0]:.1f}" cy="{hb[1]+er*0.9:.1f}" rx="{er*0.72:.1f}" ry="{er:.1f}" fill="none" stroke="#4c6b72" stroke-width="{sw:.2f}" opacity="{1-h:.2f}"/>')
        # stanchion pole every 3rd bay
        if int(round((z+trav)/SP)) % 3 == 0:
            for sgn in (-1,1):
                p1=P(0.86*sgn,CEIL,z); p2=P(0.86*sgn,FLOOR,z)
                s.append(f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" stroke="#6d9099" stroke-width="{max(0.6,4.2/z):.2f}" opacity="{1-fog(z)*0.8:.2f}"/>')

    # floor grooves
    fl_l=P(-HW,FLOOR,ZN-SP*0.5); fl_r=P(HW,FLOOR,ZN-SP*0.5)
    for i in range(11):
        x = fl_l[0] + (fl_r[0]-fl_l[0])*i/10.0
        s.append(f'<line x1="{x:.1f}" y1="{fl_l[1]:.1f}" x2="{VPX:.1f}" y2="{VPY:.1f}" stroke="#1b2f35" stroke-width="0.7" opacity="0.8"/>')

    # the seated figure, fixed in the car; passes the camera
    zf = 7.0 - trav
    if 1.15 < zf < ZF:
        h=fog(zf); sc=F/zf
        hx,hy = P(-0.72, 0.02, zf)
        s.append(f'<g opacity="{1-h*0.8:.2f}">')
        bw=0.30*sc; 
        bx,by = P(-0.72,0.46,zf)
        s.append(f'<ellipse cx="{bx:.1f}" cy="{by:.1f}" rx="{bw*1.1:.1f}" ry="{bw*0.3:.1f}" fill="#03070a" opacity="0.65"/>')
        s.append(f'<path d="M{bx-bw:.1f} {by:.1f} L{bx-bw*0.92:.1f} {hy+bw*0.5:.1f} Q{bx:.1f} {hy-bw*0.1:.1f} {bx+bw*0.92:.1f} {hy+bw*0.5:.1f} L{bx+bw:.1f} {by:.1f} Z" fill="#2f4a52"/>')
        s.append(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{bw*0.62:.1f}" fill="#c3cdd1"/>')
        s.append(f'<path d="M{hx-bw*0.62:.1f} {hy:.1f} a{bw*0.62:.1f} {bw*0.62:.1f} 0 0 1 {bw*1.24:.1f} 0 z" fill="#38565f"/>')
        s.append(f'<ellipse cx="{hx-bw*0.24:.1f}" cy="{hy-bw*0.06:.1f}" rx="{bw*0.07:.1f}" ry="{bw*0.11:.1f}" fill="#2a3338" opacity="0.6"/>')
        s.append(f'<ellipse cx="{hx+bw*0.24:.1f}" cy="{hy-bw*0.06:.1f}" rx="{bw*0.07:.1f}" ry="{bw*0.11:.1f}" fill="#2a3338" opacity="0.6"/>')
        # breath
        bp=(t*0.55)%1.0
        if bp<0.45:
            s.append(f'<ellipse cx="{hx+bw*(0.5+bp*1.4):.1f}" cy="{hy+bw*(0.45+bp*0.5):.1f}" rx="{bw*(0.22+bp*0.75):.1f}" ry="{bw*(0.15+bp*0.5):.1f}" fill="#dff3ee" opacity="{0.20*(1-bp/0.45):.2f}"/>')
        s.append('</g>')

    s.append('<rect width="310" height="551" fill="url(#vg)"/>')
    s.append('</svg>')
    return ''.join(s)

def render(name, nframes, t0=0.0, speed=1.0, seed=7):
    d=f'{OUT}/{name}'; os.makedirs(d, exist_ok=True)
    for i in range(nframes):
        t = t0 + i/FPS*speed
        open(f'{d}/f.svg','w').write(frame(t, seed))
        subprocess.run(['rsvg-convert','-w','1080','-h','1920',f'{d}/f.svg','-o',f'{d}/{i:04d}.png'],check=True)
    os.remove(f'{d}/f.svg')
    subprocess.run(f'ffmpeg -v error -y -framerate {FPS} -i {d}/%04d.png -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p {OUT}/{name}.mp4', shell=True, check=True)
    print(name, nframes, 'ok'); sys.stdout.flush()

if __name__ == '__main__':
    render('walk', 540, t0=0.0, speed=1.0)
