import math, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
OUT='anim'; W,H=1080,1920
FB="/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-ExtraBold.ttf"
FM="/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-Medium.ttf"
f_t = ImageFont.truetype(FB, 62); f_n = ImageFont.truetype(FB, 46)
f_s = ImageFont.truetype(FM, 27); f_q = ImageFont.truetype(FB, 72)
f_c = ImageFont.truetype(FB, 44); f_x = ImageFont.truetype(FM, 25)
f_l = ImageFont.truetype(FB, 25)

def panel(src, box_h, dim, crop_y=0.5):
    im = Image.open(src).convert('RGB')
    r = max(W/im.width, box_h/im.height)
    im = im.resize((int(im.width*r), int(im.height*r)), Image.LANCZOS)
    top = int((im.height-box_h)*crop_y)
    im = im.crop((int((im.width-W)/2), top, int((im.width-W)/2)+W, top+box_h))
    return ImageEnhance.Brightness(im).enhance(dim)

TOP = panel('anim/walk/0300.png', 640, 0.62, 0.42)
BOT = panel('anim/faceshot/0086.png', 640, 0.78, 0.26)

def tint(im, rgb, a):
    ov = Image.new('RGB', im.size, rgb)
    return Image.blend(im, ov, a)
TOP = tint(TOP, (18,70,66), 0.28)
BOT = tint(BOT, (84,52,12), 0.22)

def smooth(x): x=max(0.,min(1.,x)); return x*x*(3-2*x)

def fade_edges(im, px=70):
    m = Image.new('L', im.size, 255); d = ImageDraw.Draw(m)
    for i in range(px):
        v = int(255*(i/px))
        d.line([(0,i),(im.width,i)], fill=v)
        d.line([(0,im.height-1-i),(im.width,im.height-1-i)], fill=v)
    base = Image.new('RGB', im.size, (5,8,10))
    return Image.composite(im, base, m)
TOP = fade_edges(TOP); BOT = fade_edges(BOT)

def pill(d, cx, y, num, label, sub, accent, dark, sc=1.0, op=1.0):
    pad = 26
    tw = d.textlength(label, font=f_t)
    bw = int((tw + 150 + pad*2)*sc); bh = int(132*sc)
    x0 = cx - bw//2; y0 = y - bh//2
    d.rounded_rectangle([x0,y0,x0+bw,y0+bh], radius=int(26*sc), fill=dark, outline=accent, width=max(2,int(4*sc)))
    r = int(38*sc); ccx = x0+int(34*sc)+r
    d.ellipse([ccx-r, y0+bh//2-r, ccx+r, y0+bh//2+r], fill=accent)
    nb = d.textbbox((0,0), num, font=f_n)
    d.text((ccx-(nb[2]-nb[0])/2 - nb[0], y0+bh//2-(nb[3]-nb[1])/2 - nb[1]), num, font=f_n, fill=(6,16,15))
    tx = ccx + r + int(24*sc)
    d.text((tx, y0+int(26*sc)), label, font=f_t, fill=(255,255,255))
    d.text((tx, y0+int(90*sc)), sub, font=f_s, fill=accent)

def frame(p):
    im = Image.new('RGB',(W,H),(5,8,10))
    k1 = smooth(min(1,(p-0.02)/0.20)); k2 = smooth(min(1,(p-0.18)/0.20))
    if k1>0:
        off = int((1-k1)*-W*0.4)
        im.paste(TOP.point(lambda v: int(v*k1)), (off, 150))
    if k2>0:
        off = int((1-k2)*W*0.4)
        im.paste(BOT.point(lambda v: int(v*k2)), (off, 840))
    d = ImageDraw.Draw(im)
    lw = d.textlength("ONE OF THEM IS LYING", font=f_l)
    d.text((W/2-lw/2, 70), "ONE OF THEM IS LYING", font=f_l, fill=(150,178,174))
    d.line([(W/2-lw/2-40,100),(W/2-lw/2-14,100)], fill=(70,100,96), width=3)
    d.line([(W/2+lw/2+14,100),(W/2+lw/2+40,100)], fill=(70,100,96), width=3)
    if p>0.26:
        s = smooth(min(1,(p-0.26)/0.14))
        pill(d, W//2, 700, "1", "STAY SEATED", "trust the voice that knows your name",
             (62,160,144), (9,44,41), sc=0.92+0.08*s)
    if p>0.40:
        s = smooth(min(1,(p-0.40)/0.14))
        pill(d, W//2, 1424, "2", "GET OFF", "trust the man with the blind camera",
             (214,158,52), (56,36,8), sc=0.92+0.08*s)
    if p>0.54:
        s = smooth(min(1,(p-0.54)/0.16))
        q = "WHO DO YOU TRUST?"
        qw = d.textlength(q, font=f_q)
        d.text((W/2-qw/2, 1548+int(26*(1-s))), q, font=f_q, fill=(255,255,255))
    if p>0.66:
        s = smooth(min(1,(p-0.66)/0.14))
        pulse = 1.0+0.03*math.sin(p*24)
        bw = int(760*s*pulse); bh = int(104*s*pulse)
        x0 = W//2-bw//2; y0 = 1680
        d.rounded_rectangle([x0,y0,x0+bw,y0+bh], radius=bh//2, fill=(47,143,120))
        d.rounded_rectangle([x0,y0,x0+bw,y0+bh], radius=bh//2, outline=(132,214,190), width=3)
        t = "COMMENT 1 OR 2"
        tw = d.textlength(t, font=f_c)
        if s>0.5: d.text((W/2-tw/2, y0+28), t, font=f_c, fill=(5,22,19))
        if p>0.72:
            sub = "the most voted ending becomes EPISODE 2"
            sw = d.textlength(sub, font=f_x)
            d.text((W/2-sw/2, 1812), sub, font=f_x, fill=(158,186,182))
            a = int(120+110*math.sin(p*22))
            d.polygon([(W/2,1884),(W/2-18,1862),(W/2+18,1862)], fill=(a,a+20,a+16))
    return im

n=150; d=f'{OUT}/choice3'; os.makedirs(d,exist_ok=True)
for i in range(n): frame(i/(n-1)).save(f'{d}/{i:04d}.png')
subprocess.run(f'ffmpeg -v error -y -framerate 30 -i {d}/%04d.png -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p {OUT}/choice3.mp4',shell=True,check=True)
print('choice3 ok')
