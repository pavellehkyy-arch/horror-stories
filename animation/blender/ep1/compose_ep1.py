"""Složí díl 1: snímky z ep1.py (15 fps) + titulky, notifikace, chat, karta volby + zvuk → mp4.

python3 compose_ep1.py [frames_ep1] [seat14_ep1.mp4]
Zvuky čeká ve složce sfx/ (ElevenLabs): marcus_raw.mp3, eli_raw.mp3, bus.mp3, birds.mp3, ping.mp3,
brakes_door.mp3, doorbell.mp3, steps.mp3, door_creak.mp3. Chybějící zvuk se přeskočí.
"""
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FR = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'frames_ep1')
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'seat14_ep1.mp4')
SFX = os.path.join(HERE, 'sfx')
W, H, FPS, DUR = 1080, 1920, 15, 180
BOLD = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
SIGNAL = (242, 107, 42)
PINK = (244, 182, 176)

RULES = [  # (čas, hodiny, text, délka)
    (14.8, '07:12', 'Hood up. Stay in 14.', 2.9),
    (30.8, '07:15', "Don't say his name. He'll answer to it.", 3.0),
    (60.8, '07:19', 'Phone on silent. He counts at the stop.', 3.0),
    (76.6, '07:21', 'Elm corner, he slows for the bump. Back door. Go.', 3.2),
    (94.6, '07:24', "Don't run on the road. House with the light.", 3.0),
    (160.8, '07:31', 'Do NOT go inside.', 5.0),
]
CAPS = [  # (od, do, text, mluvené)
    (4.3, 7.8, 'Nobody else looked up.', False),
    (9.0, 13.0, "I wasn't supposed to have a phone.", False),
    (22.0, 27.0, "She couldn't hear me.", False),
    (35.5, 39.0, "I didn't say his name.", False),
    (41.5, 44.2, 'Sit down, Marcus.', True),
    (46.5, 49.8, 'He knows our names.', False),
    (55.0, 59.0, "He didn't turn.", False),
    (64.5, 67.8, "He's counting.", False),
    (70.0, 75.0, 'The doors closed before she stood up.', False),
    (100.0, 104.0, 'The first house was dark.', False),
    (124.0, 129.0, 'Doors open. Nobody got off.', False),
    (151.0, 154.0, 'Eli?', True),
]
SOUNDS = [  # (soubor, začátek s, hlasitost, ořez začátku s)
    ('marcus_raw.mp3', 41.5 - 0.13, 1.6, 0.0),
    ('eli_raw.mp3', 151.0, 1.5, 1.55),  # před slovem je krátký nádech, ořez,
    ('brakes_door.mp3', 62.8, 0.8, 0.0),
    ('brakes_door.mp3', 70.2, 0.6, 2.0),
    ('steps.mp3', 98.0, 0.7, 0.0),
    ('steps.mp3', 115.0, 0.7, 2.0),
    ('steps.mp3', 130.0, 0.7, 4.0),
    ('doorbell.mp3', 135.3, 0.9, 0.0),
    ('door_creak.mp3', 140.0, 0.9, 0.0),
] + [('ping.mp3', t, 0.9, 0.0) for t, *_ in RULES] + [('ping.mp3', 105.6, 0.6, 0.0)]

def font(s):
    return ImageFont.truetype(BOLD, s)

def outlined(d, xy, txt, f, fill, stroke=7):
    d.text(xy, txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=(15, 15, 18), anchor='mm')

def wrap(txt, f, maxw, d):
    words, lines, cur = txt.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    return lines + [cur]

def caption(im, t):
    d = ImageDraw.Draw(im)
    for a, b, txt, spoken in CAPS:
        if a <= t < b:
            f = font(74)
            for i, ln in enumerate(wrap(txt, f, 900, d)):
                outlined(d, (W // 2, int(H * 0.64) + i * 92), ln, f, PINK if spoken else (255, 255, 255))
    if t < 4.0:  # hook
        f = font(84)
        outlined(d, (W // 2, 300), "Mr. Price's jacket.", f, (255, 255, 255))
        if t > 1.2:
            outlined(d, (W // 2, 410), 'Not Mr. Price.', f, SIGNAL)

def card(im, box, r=34, fill=(22, 24, 27, 235)):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle(box, r, fill=fill)
    im.alpha_composite(lay)

def notif(im, t):
    for t0, clock, txt, dur in RULES:
        if t0 <= t < t0 + dur:
            e = min(1.0, (t - t0) / 0.25)
            y = int(150 + (1 - e) * -260)
            d = ImageDraw.Draw(im)
            f = font(54)
            lines = wrap(txt, f, 820, d)
            h = 130 + 70 * len(lines)
            card(im, (70, y, W - 70, y + h))
            d = ImageDraw.Draw(im)
            d.text((120, y + 40), f'UNKNOWN NUMBER  ·  {clock}', font=font(34), fill=SIGNAL)
            for i, ln in enumerate(lines):
                d.text((120, y + 100 + i * 70), ln, font=f, fill=(255, 255, 255))

def chat(im, t):
    if not (105.4 <= t < 113.5):
        return
    d = ImageDraw.Draw(im)
    card(im, (70, 150, W - 70, 760))
    d = ImageDraw.Draw(im)
    d.text((120, 190), 'UNKNOWN NUMBER', font=font(34), fill=SIGNAL)
    k = min(len('who is this?'), int((t - 105.4) * 9))
    if t < 106.8:  # píše
        d.rounded_rectangle((120, 600, W - 120, 700), 30, fill=(48, 52, 57))
        d.text((150, 618), 'who is this?'[:k] + '|', font=font(46), fill=(230, 230, 230))
    else:
        d.rounded_rectangle((W - 520, 300, W - 120, 400), 36, fill=(61, 125, 212))
        d.text((W - 490, 318), 'who is this?', font=font(46), fill=(255, 255, 255))
        if 107.6 <= t < 110.2:  # tři tečky, pak zmizí
            d.rounded_rectangle((120, 440, 300, 530), 36, fill=(58, 62, 67))
            for i in range(3):
                on = int((t * 3) % 3) == i
                c = (235, 235, 235) if on else (140, 140, 140)
                d.ellipse((150 + i * 45, 470, 180 + i * 45, 500), fill=c)
        if t >= 110.2:
            d.text((W - 300, 410), 'Read 07:26', font=font(28), fill=(150, 150, 150))

def choice(im, t):
    if t < 168:
        return
    card(im, (70, 260, W - 70, 1540), r=40, fill=(18, 19, 22, 240))
    d = ImageDraw.Draw(im)
    y = 320
    d.text((120, y), 'UNKNOWN NUMBER — 07:31', font=font(36), fill=SIGNAL); y += 70
    d.text((120, y), 'Do NOT go inside.', font=font(60), fill=(255, 255, 255)); y += 120
    d.text((120, y), 'SHE KNOWS YOUR NAME.', font=font(58), fill=SIGNAL); y += 150
    for opt, sub in (('GO IN', "she's wearing the depot jacket"), ('RUN', 'she knew you were coming')):
        d.rounded_rectangle((120, y, 180, y + 60), 10, outline=(255, 255, 255), width=5)
        d.text((210, y - 6), opt, font=font(62), fill=(255, 255, 255)); y += 85
        d.text((210, y), sub, font=font(34), fill=(185, 185, 185)); y += 120
    y += 20
    d.text((120, y), 'PART 2 — YOU DECIDE.', font=font(52), fill=(255, 255, 255)); y += 80
    d.text((120, y), 'MOST LIKED COMMENT DECIDES.', font=font(40), fill=(200, 200, 200)); y += 110
    d.text((120, y), 'SEAT 14 — PART 1', font=font(36), fill=SIGNAL)

VIG = None
def vignette():
    global VIG
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        VIG = (1 - 0.32 * np.clip(r - 0.55, 0, 1) ** 1.5)[..., None]
    return VIG

def frame(i):
    t = i / FPS
    p = os.path.join(FR, f'f{i:04d}.png')
    base = Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS)
    a = (np.asarray(base).astype(np.float32) * vignette()).clip(0, 255).astype(np.uint8)
    im = Image.fromarray(a).convert('RGBA')
    caption(im, t); notif(im, t); chat(im, t); choice(im, t)
    return im.convert('RGB')

def audio(path):
    ins, flt, n = [], [], 0
    def add(f, start, vol, trim=0.0, loop=False, dur=None):
        nonlocal n
        fp = os.path.join(SFX, f)
        if not os.path.exists(fp):
            print('chybí zvuk', f); return
        ins.extend((['-stream_loop', '-1'] if loop else []) + ['-i', fp])
        chain = f'[{n}:a]atrim=start={trim}' + (f':duration={dur}' if dur else '') + ',asetpts=PTS-STARTPTS'
        flt.append(f'{chain},volume={vol},adelay={int(start * 1000)}:all=1[a{n}]')
        n += 1
    # podkres: autobus 0–86 s (ticho 1 s před každým pravidlem v autobuse), ptáci od 87 s
    add('bus.mp3', 0, 0.55, 0, loop=True, dur=86.0)
    add('birds.mp3', 87.0, 0.6, 0, loop=True, dur=DUR - 87.0)
    for s in SOUNDS:
        add(*s)
    if not n:
        return None
    duck = ','.join(f"volume=enable='between(t,{t - 1.0},{t})':volume=0.15" for t, *_ in RULES)
    duck += ",volume=enable='between(t,135.8,140.0)':volume=0.2"  # 2 s ticho po zazvonění
    flt.append(''.join(f'[a{k}]' for k in range(n)) + f'amix=inputs={n}:normalize=0,{duck},loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100[out]')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *ins, '-filter_complex', ';'.join(flt),
                    '-map', '[out]', '-t', str(DUR), '-ac', '2', '-ar', '44100', path], check=True)
    return path

def main():
    n = DUR * FPS
    au = audio(os.path.join(HERE, 'mix.wav'))
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if au:
        cmd += ['-i', au, '-c:a', 'aac', '-b:a', '192k']
    cmd += ['-vf', 'fps=30', '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-shortest', OUT]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        pr.stdin.write(frame(i).tobytes())
    pr.stdin.close()
    pr.wait()
    print('hotovo:', OUT)

if __name__ == '__main__':
    if len(sys.argv) > 3 and sys.argv[3] == '--still':  # kontrolní snímky překryvů: časy v s
        for t in sys.argv[4:]:
            frame(int(float(t) * FPS)).save(os.path.join(HERE, f'check_{t}.jpg'), quality=80)
    else:
        main()
