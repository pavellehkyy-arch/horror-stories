import os, subprocess, sys
from PIL import ImageFont
W,H,FPS=1080,1920,30
FONT="/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-ExtraBold.ttf"
S="/home/claude/build/scenes"; A="/home/claude/build/anim"
for d in ("caps7","clips7","out"): os.makedirs(d, exist_ok=True)
exec(open('segs.py').read())
SP=1.07; G1,G2=21.215,36.075; O1,O2=4.00,8.70
def m(t):
    t=t/SP
    return t if t<G1 else (t+O1 if t<G2 else t+O2)
C=[(m(a), m(b), TXT[i]) for i,(a,b) in enumerate(SEGS)]
PA_A=(21.40,25.10); PA_B=(40.00,44.50); END=90.4
e=lambda i,d=0.0: C[i][1]+d

SHOTS=[
 (0.00, e(0,0.10), 'clip','ext1'),
 (e(0,0.10), e(0,0.37), 'clip','glitchA'),
 (e(0,0.37), e(1,0.25), 'clip','hero_idle',0.0),
 (e(1,0.25), e(2,-0.45), 'clip','win2',0.0),
 (e(2,-0.45), e(2,-0.28), 'clip','glitchB'),
 (e(2,-0.28), C[3][0]-0.10, 'clip','win2',1.4),
 (C[3][0]-0.10, e(3,0.30), 'still','s_clock','in'),
 (e(3,0.30), e(4,0.25), 'clip','hero_idle',1.3),
 (e(4,0.25), e(5,0.20), 'walk',3.4),
 (e(5,0.20), e(6,0.25), 'still','s5a','in'),
 (e(6,0.25), e(7,0.30), 'clip','hero_rake',0.0),
 (e(7,0.30), e(8,0.20), 'clip','win2',2.2),
 (e(8,0.20), e(9,0.20), 'clip','ext2'),
 (e(9,0.20), e(10,0.25), 'clip','win2',0.7),
 (e(10,0.25), PA_A[0]+1.75, 'still','s6','in'),
 (PA_A[0]+1.75, PA_A[1]+0.50, 'clip','hero_look',0.0),
 (PA_A[1]+0.50, e(11,0.25), 'walk',8.6),
 (e(11,0.25), e(12,0.30), 'clip','hero_idle',0.6),
 (e(12,0.30), e(13,0.30), 'clip','hero_phone',0.0),
 (e(13,0.30), e(16,0.20), 'fit','phone_a'),
 (e(16,0.20), e(17,0.25), 'clip','hero_phone',1.1),
 (e(17,0.25), PA_B[0]+1.70, 'still','s6','in'),
 (PA_B[0]+1.70, e(19,0.30), 'clip','hero_look',0.4),
 (e(19,0.30), e(23,0.35), 'fit','phone_b'),
 (e(23,0.35), e(24,0.25), 'still','s2','in'),
 (e(24,0.25), e(25,0.25), 'clip','hero_look',0.9),
 (e(25,0.25), e(26,0.25), 'punch','s2',0.561,0.534),
 (e(26,0.25), e(27,0.30), 'punch','s2',0.748,0.563),
 (e(27,0.30), e(28,0.35), 'clip','hero_reflect',0.0),
 (e(28,0.35), e(29,0.30), 'clip','hero_stand',0.0),
 (e(29,0.30), e(31,0.20), 'still','s5a','in'),
 (e(31,0.20), e(33,0.35), 'still','s5','out'),
 (e(33,0.35), e(35,0.25), 'fit','doors'),
 (e(35,0.25), e(37,0.25), 'fit','faceshot_raw'),
 (e(37,0.25), e(39,0.30), 'still','s3','in'),
 (e(39,0.30), e(40,0.25), 'still','s3','out'),
 (e(40,0.25), END, 'fit','choice3'),
]
def run(c):
    r=subprocess.run(c,shell=True,capture_output=True,text=True)
    if r.returncode: print('FAIL',c[:150]); print(r.stderr[-1800:]); raise SystemExit(1)
def dur(f):
    return float(subprocess.run(f'ffprobe -v error -show_entries format=duration -of csv=p=0 {f}',
                shell=True,capture_output=True,text=True).stdout.strip())
ENC='-c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -r 30 -vsync cfr'
files=[]
for i,sh in enumerate(SHOTS):
    a,b=sh[0],sh[1]; d=round(b-a,3); o=f'clips7/s{i:02d}.mp4'
    if d<0.06: continue
    k=sh[2]
    if k=='clip':
        ss=sh[4] if len(sh)>4 else 0.0
        avail=dur(f'{A}/{sh[3]}.mp4')-ss
        if avail < d-0.02:
            f=d/max(0.1,avail)
            run(f'ffmpeg -v error -y -ss {ss} -i {A}/{sh[3]}.mp4 -vf "setpts={f:.5f}*PTS,scale={W}:{H},format=yuv420p" -t {d} {ENC} {o}')
        else:
            run(f'ffmpeg -v error -y -ss {ss} -i {A}/{sh[3]}.mp4 -t {d} -vf "scale={W}:{H},format=yuv420p" {ENC} {o}')
    elif k=='fit':
        src=f'{A}/{sh[3]}.mp4'; f=d/dur(src)
        run(f'ffmpeg -v error -y -i {src} -vf "setpts={f:.5f}*PTS,scale={W}:{H},format=yuv420p" -t {d} {ENC} {o}')
    elif k=='walk':
        run(f'ffmpeg -v error -y -ss {sh[3]} -i {A}/walk.mp4 -t {d} -vf "scale={W}:{H},format=yuv420p" {ENC} {o}')
    elif k=='punch':
        _,_,_,img,cxr,cyr=sh
        run(f'ffmpeg -v error -y -loop 1 -framerate {FPS} -t {d} -i {S}/{img}.png '
            f'-vf "zoompan=z=\'2.0+0.5*on/({FPS}*{d})\':d=1:x=\'iw*{cxr}-(iw/zoom/2)\':y=\'ih*{cyr}-(ih/zoom/2)\':s={W}x{H}:fps={FPS}" {ENC} {o}')
    else:
        img,dr=sh[3],sh[4]
        z=f"1.03+0.07*on/({FPS}*{d})" if dr=='in' else f"1.10-0.07*on/({FPS}*{d})"
        px="iw/2-(iw/zoom/2)+(on/%d)*14-7"%(FPS*d)
        run(f'ffmpeg -v error -y -loop 1 -framerate {FPS} -t {d} -i {S}/{img}.png '
            f'-vf "zoompan=z=\'{z}\':d=1:x=\'{px}\':y=\'ih/2-(ih/zoom/2)\':s={W}x{H}:fps={FPS}" {ENC} {o}')
    files.append(o)
open('clips7.txt','w').write("\n".join(f'file {f}' for f in files)+"\n")
run('ffmpeg -v error -y -f concat -safe 0 -i clips7.txt -c copy bg7.mp4')
print('bg ok'); sys.stdout.flush()

def chunks(text, n=3):
    w=text.split(); L=len(w)
    if L<=3: return [text]
    k=-(-L//3); base,rem=divmod(L,k)
    sizes=[base+1]*rem+[base]*(k-rem)
    out=[]; i=0
    for s in sizes: out.append(" ".join(w[i:i+s])); i+=s
    return out
def size_for(t):
    for s in (104,96,88,80,72):
        if ImageFont.truetype(FONT,s).getlength(t)<=940: return s
    return 66
HL={0:"STOP"}
YEL="#FFD23F"
def emit(txt, st, en, idx, hlword=None):
    out=[]; size=size_for(txt)
    f=ImageFont.truetype(FONT,size)
    base=(f"fontfile={FONT}:fontsize={size}:borderw=8:bordercolor=black@0.92:"
          f"shadowx=0:shadowy=8:shadowcolor=black@0.55:y=h*0.735-text_h/2:"
          f"enable='between(t,{st:.2f},{en:.2f})'")
    if hlword and hlword in txt.split():
        words=txt.split(); parts=[]; cur=[]
        for w in words:
            if w==hlword:
                if cur: parts.append((" ".join(cur), False)); cur=[]
                parts.append((w, True))
            else: cur.append(w)
        if cur: parts.append((" ".join(cur), False))
        widths=[f.getlength(p[0]) for p in parts]
        sp=f.getlength(" ")
        total=sum(widths)+sp*(len(parts)-1)
        x=(1080-total)/2
        for (p,isHL),wd in zip(parts,widths):
            fn=f"caps7/c{idx:03d}_{len(out)}.txt"; open(fn,"w").write(p)
            out.append(f"drawtext={base}:textfile={fn}:fontcolor={YEL if isHL else 'white'}:x={x:.0f}")
            x += wd+sp
    else:
        fn=f"caps7/c{idx:03d}.txt"; open(fn,"w").write(txt)
        out.append(f"drawtext={base}:textfile={fn}:fontcolor=white:x=(w-text_w)/2")
    return out

F=[]; idx=0
for ci,(a,b,t) in enumerate(C):
    if not t: continue
    ch=chunks(t)
    wc=[len(x.split()) for x in ch]; tot=sum(wc)
    LEAD=0.15
    start=max(0.0,a-LEAD); span=(b+0.24)-start
    cur=start
    for j,x in enumerate(ch):
        dd=span*wc[j]/tot
        st=cur; en=cur+dd if j<len(ch)-1 else b+0.28
        F.extend(emit(x, st, en, idx, HL.get(ci))); idx+=1
        cur=en
for lbl,txt,st,en in [("pa1",'"DO NOT ALIGHT."',PA_A[0]+0.05,PA_A[0]+1.55),
                      ("pa2",'"NO ONE IS ALIGHTING"',PA_A[0]+2.05,PA_A[0]+3.05),
                      ("pa3",'"TONIGHT."',PA_A[0]+3.05,PA_A[1]+0.25),
                      ("pb1",'"REMAIN SEATED."',PA_B[0]+0.05,PA_B[0]+1.35),
                      ("pb2",'"REMAIN SEATED,"',PA_B[0]+2.30,PA_B[0]+3.10),
                      ("pb3",'"MR. MAREK."',PA_B[0]+3.10,PA_B[1]+0.25)]:
    p=f"caps7/{lbl}.txt"; open(p,"w").write(txt)
    F.append(f"drawtext=fontfile={FONT}:textfile={p}:fontsize={size_for(txt)}:fontcolor=#CFEEE6:borderw=8:"
             f"bordercolor=black@0.92:shadowx=0:shadowy=8:shadowcolor=black@0.55:"
             f"x=(w-text_w)/2:y=h*0.735-text_h/2:enable='between(t,{st:.2f},{en:.2f})'")
for lbl,txt,yy,st in [("q1","1   STAY SEATED",0.250,C[38][0]-0.15),("q2","2   GET OFF",0.345,C[40][0]-0.15)]:
    p=f"caps7/{lbl}.txt"; open(p,"w").write(txt)
    F.append(f"drawtext=fontfile={FONT}:textfile={p}:fontsize=62:fontcolor=white:box=1:"
             f"boxcolor=black@0.78:boxborderw=28:x=(w-text_w)/2:y=h*{yy}:"
             f"enable='between(t,{st:.2f},{C[40][1]+0.25:.2f})'")
print('captions', len(F)); sys.stdout.flush()
src='bg7.mp4'
for n in range(0,len(F),14):
    dst=f'z_{n}.mp4'; run(f'ffmpeg -v error -y -i {src} -vf "{",".join(F[n:n+14])}" {ENC} {dst}'); src=dst
GRADE=("split=2[ga][gb];[gb]gblur=sigma=20,eq=brightness=-0.14[gbb];"
       "[ga][gbb]blend=all_mode=screen:all_opacity=0.20,"
       "noise=alls=5:allf=t,eq=contrast=1.05:saturation=1.04")
run(f'ffmpeg -v error -y -i {src} -vf "{GRADE}" {ENC} graded.mp4'); src='graded.mp4'
run(f'ffmpeg -v error -y -i {src} -i mix2.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest '
    f'-movflags +faststart "out/DO NOT ALIGHT - ep1 v5.mp4"')
print('done')
