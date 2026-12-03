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
# Repliky: (soubor, od s v souboru, do s, kdy v sekundách videa, hlasitost, titulek nebo None, postava = růžově)
VO = 1.5
LINES = [
    ('vo_a.mp3', 0.08, 3.96, 0.3, VO, None, False),  # hook má vlastní nápis
    ('vo_a.mp3', 4.24, 5.68, 4.3, VO, 'Nobody else looked up.', False),
    ('theo.mp3', 0.16, 3.04, 6.0, 1.3, "Eli. You're being weird again.", True),
    ('vo_a.mp3', 5.92, 11.12, 9.2, VO, "I'm not supposed to have a phone on the bus. Mom gave it to me anyway. For emergencies.", False),
    ('vo_w.mp3', 0.14, 2.36, 15.0, 1.8, None, False),
    ('vo_a.mp3', 11.24, 12.8, 18.0, VO, 'Who knows my seat number?', False),
    ('vo_w.mp3', 2.71, 4.96, 21.0, 1.8, 'Nina. Nina! Look at the driver.', False),
    ('vo_a.mp3', 12.92, 15.2, 24.5, VO, "She couldn't hear me. Nobody could.", False),
    ('vo_w.mp3', 5.26, 7.6, 31.0, 1.8, None, False),
    ('vo_a.mp3', 15.32, 19.76, 34.5, VO, "Whose name? Mr. Price's? I opened my mouth... and closed it.", False),
    ('marcus_raw.mp3', 0.0, 1.6, 41.37, 1.6, 'Sit down, Marcus.', True),
    ('vo_a.mp3', 19.84, 22.64, 46.3, VO, 'He knew Marcus. He knows all our names.', False),
    ('vo_a.mp3', 22.72, 28.32, 51.0, VO, "Every day we turn left at the gas station. Today we didn't turn. School was the other way.", False),
    ('vo_w.mp3', 8.04, 10.52, 61.0, 1.8, None, False),
    ('drv2.mp3', 0.16, 4.16, 64.3, 1.6, 'Eleven... twelve... thirteen...', True),
    ('jenna.mp3', 0.4, 3.76, 68.6, 1.4, 'Mister? This is my stop. I live right there.', True),
    ('drv2.mp3', 4.45, 6.64, 72.4, 1.6, 'Not today, Jenna. Sit down.', True),
    ('vo_w.mp3', 10.72, 12.76, 77.0, 1.8, None, False),
    ('vo_b.mp3', 0.16, 2.12, 81.0, VO, 'The bump. Now.', False),
    ('vo_b.mp3', 2.56, 7.56, 87.3, VO, 'Nobody screamed. Nobody followed me. The bus just... kept going.', False),
    ('vo_w.mp3', 13.02, 15.44, 95.0, 1.8, None, False),
    ('vo_b.mp3', 7.87, 11.84, 99.5, VO, 'The first house was dark. Empty. I kept walking.', False),
    ('vo_b.mp3', 11.92, 14.4, 110.5, VO, 'Three dots. Then nothing.', False),
    ('vo_b.mp3', 14.48, 16.48, 116.5, VO, 'There. A light in the window.', False),
    ('vo_b.mp3', 16.54, 20.32, 124.0, VO, 'The bus was waiting. Doors open. Nobody got off.', False),
    ('vo_b.mp3', 20.56, 21.76, 131.5, VO, 'Somebody was home.', False),
    ('eli_raw.mp3', 1.55, 3.05, 151.0, 1.5, 'Eli?', True),
    ('vo_b.mp3', 21.88, 25.2, 153.0, VO, 'I never told anyone my name. Not even the texts.', False),
    ('vo_w.mp3', 15.9, 17.52, 161.0, 1.8, None, False),
    ('woman2.mp3', 0.08, 2.8, 163.0, 1.5, 'Come in, sweetheart. You must be freezing.', True),
    ('woman2.mp3', 3.12, 4.56, 166.0, 1.5, "We've been waiting for you.", True),
    ('vo_b.mp3', 25.44, 27.6, 168.6, VO, 'So... what would you do?', False),
]
CAPS = [(t, t + (e - s) + 0.4, txt, who) for f, s, e, t, v, txt, who in LINES if txt]
CAPS = [(a, min(b, CAPS[i + 1][0]) if i + 1 < len(CAPS) else b, x, w) for i, (a, b, x, w) in enumerate(CAPS)]
SOUNDS = [  # (soubor, začátek s, hlasitost, ořez začátku s)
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
            f = font(64)
            y0 = int(H * 0.86) if t >= 168 else int(H * 0.64)
            for i, ln in enumerate(wrap(txt, f, 920, d)):
                outlined(d, (W // 2, y0 + i * 80), ln, f, PINK if spoken else (255, 255, 255))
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

# Střih: ponechané úseky zdrojového času (s). Repliky ani zvuky v nich se nepřeřezávají.
KEEP = [(0, 19.9), (20.3, 27.2), (30.3, 39.2), (40.6, 44.2), (46.0, 49.3), (50.5, 57.0), (60.3, 75.0),
        (76.3, 79.3), (80.0, 85.0), (86.0, 92.6), (94.3, 97.6), (98.5, 103.8), (105.2, 108.4), (110.0, 113.2),
        (115.8, 119.0), (123.5, 128.0), (130.8, 133.0), (134.9, 137.2), (140.0, 143.5), (150.5, 156.6),
        (160.3, 167.8), (168.0, 176.0)]

def src_frames():
    out = []
    for a, b in KEEP:
        out += list(range(int(round(a * FPS)), int(round(b * FPS))))
    return out

def m(t):
    """Zdrojový čas → čas ve střihu; čas ve vystřiženém úseku → začátek dalšího úseku. Vrací (čas, ořez navíc)."""
    acc = 0.0
    for a, b in KEEP:
        if t < a:
            return acc, a - t
        if t <= b:
            return acc + t - a, 0.0
        acc += b - a
    return acc, 0.0

def out_len():
    return sum(b - a for a, b in KEEP)

# ---- displej telefonu ve scéně (rohy z ep1.py --corners)
import json
CORN = {}
_cp = os.path.join(HERE, 'phone_corners.json')
if os.path.exists(_cp):
    CORN = {int(k): v for k, v in json.load(open(_cp)).items()}
SW, SH = 360, 720

def screen_img(t):
    im = Image.new('RGB', (SW, SH), (14, 16, 20))
    d = ImageDraw.Draw(im)
    past = [r for r in RULES if r[0] <= t]
    clock = past[-1][1] if past else '07:11'
    if 105.4 <= t < 113.5:  # chat
        d.text((SW // 2, 40), 'UNKNOWN NUMBER', font=font(22), fill=SIGNAL, anchor='mm')
        if t >= 106.8:
            d.rounded_rectangle((120, 90, SW - 20, 150), 22, fill=(61, 125, 212))
            d.text((140, 104), 'who is this?', font=font(26), fill=(255, 255, 255))
            if 107.6 <= t < 110.2:
                d.rounded_rectangle((20, 170, 130, 225), 22, fill=(58, 62, 67))
                for i in range(3):
                    c = (235, 235, 235) if int((t * 3) % 3) == i else (140, 140, 140)
                    d.ellipse((40 + i * 28, 188, 58 + i * 28, 206), fill=c)
            if t >= 110.2:
                d.text((SW - 20, 162), 'Read 07:26', font=font(18), fill=(150, 150, 150), anchor='ra')
        return im
    d.text((SW // 2, 95), clock, font=font(86), fill=(235, 238, 242), anchor='mm')
    d.text((SW // 2, 160), 'Tuesday', font=font(24), fill=(170, 175, 182), anchor='mm')
    y = 215
    for t0, clk, txt, dur in reversed(past[-3:]):  # nejnovější nahoře
        new = t - t0 < dur
        e = min(1.0, (t - t0) / 0.25)
        f = font(23)
        lines = wrap(txt, f, SW - 70, d)
        h = 58 + 28 * len(lines)
        x0 = int((1 - e) * SW) if new else 0
        d.rounded_rectangle((14 + x0, y, SW - 14 + x0, y + h), 20, fill=(50, 54, 60) if new else (32, 35, 40))
        d.text((32 + x0, y + 14), 'UNKNOWN NUMBER · ' + clk, font=font(16), fill=SIGNAL)
        for i, ln in enumerate(lines):
            d.text((32 + x0, y + 40 + 28 * i), ln, font=f, fill=(255, 255, 255) if new else (190, 192, 196))
        y += h + 12
    return im

def persp(src_pts, dst_pts):
    A, bb = [], []
    for (x, y), (u, v) in zip(dst_pts, src_pts):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        bb += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(bb, float))

def phone_screen(base, i, t):
    q = CORN.get(i)
    if not q:
        return base
    pts = [(x * W, y * H) for x, y in q]  # pořadí BL, BR, TR, TL
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x0, y0, x1, y1 = int(min(xs)) - 2, int(min(ys)) - 2, int(max(xs)) + 3, int(max(ys)) + 3
    sub = [(x - x0, y - y0) for x, y in pts]
    co = persp([(0, SH), (SW, SH), (SW, 0), (0, 0)], sub)
    warped = screen_img(t).transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, tuple(co), Image.BICUBIC)
    poly = Image.new('L', warped.size, 0)
    ImageDraw.Draw(poly).polygon(sub, fill=255)
    reg = np.asarray(base.crop((x0, y0, x1, y1))).astype(np.int16)
    scr = np.array((183, 197, 205), np.int16)  # barva prázdného displeje v renderu
    near = (np.abs(reg - scr).sum(-1) < 90) | (reg.sum(-1) > 480)  # ruce a rámeček zůstanou nahoře
    mask = np.asarray(poly) * near
    base.paste(warped, (x0, y0), Image.fromarray(mask.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6)))
    return base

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
    base = phone_screen(Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS), i, t)
    a = (np.asarray(base).astype(np.float32) * vignette()).clip(0, 255).astype(np.uint8)
    im = Image.fromarray(a).convert('RGBA')
    caption(im, t); notif(im, t); chat(im, t); choice(im, t)
    return im.convert('RGB')

# ---- čisté hranice replik: střih v tichu mezi slovy (časy slov z ElevenLabs jsou jen přibližné)
_PCM = {}
def pcm(f):
    if f not in _PCM:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(SFX, f), '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                             capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32)
        r = np.sqrt(np.convolve(x * x, np.ones(160) / 160, 'same'))[::160]  # RMS po 10 ms
        _PCM[f] = (r, r.max())
    return _PCM[f]

def clean_cut(f, s0, e):
    r, mx = pcm(f)
    quiet = r < 0.015 * mx
    run = 6  # ticho aspoň 60 ms
    j = int(s0 * 100)
    while j > 0 and not quiet[max(0, j - run):j].all():  # zpět ze začátku slova k tichu
        j -= 1
        if j < s0 * 100 - 40:
            j = int(s0 * 100) - 3; break
    a = max(0, j - 2)
    j = int(e * 100) - 5
    while j < len(r) - run and not quiet[j:j + run].all():  # dopředu z konce slova k tichu
        j += 1
        if j > e * 100 + 40:
            j = int(e * 100) + 5; break
    b = min(len(r), j + 3)
    return a / 100, b / 100

def audio(path):
    ins, flt, n = [], [], 0
    def add(f, start, vol, trim=0.0, loop=False, dur=None, fade=False):
        nonlocal n
        fp = os.path.join(SFX, f)
        if not os.path.exists(fp):
            print('chybí zvuk', f); return None
        start, extra = m(start)
        trim += extra
        if dur:
            dur -= extra
            if dur <= 0:
                return None
        ins.extend((['-stream_loop', '-1'] if loop else []) + ['-i', fp])
        chain = f'[{n}:a]atrim=start={trim:.3f}' + (f':duration={dur:.3f}' if dur else '') + ',asetpts=PTS-STARTPTS'
        if fade and dur:
            chain += f',afade=t=in:d=0.02,afade=t=out:st={max(0, dur - 0.04):.3f}:d=0.04'
        flt.append(f'{chain},volume={vol},adelay={int(start * 1000)}:all=1[a{n}]')
        n += 1
        return n - 1
    bus_end = m(86.0)[0]
    bg = [add('bus.mp3', 0, 0.55, 0, loop=True, dur=86.0)]
    ins_b = len(ins)
    bg += [add('birds.mp3', 87.0, 0.6, 0, loop=True, dur=DUR - 87.0)]
    bg += [add(*x) for x in SOUNDS]
    bg = [k for k in bg if k is not None]
    vo = []
    for f, s0, e, t, v, *_ in LINES:
        a, b = clean_cut(f, s0, e)
        vo.append(add(f, t - (s0 - a), v, a, dur=b - a, fade=True))
    vo = [k for k in vo if k is not None]
    duck = [f"volume=enable='between(t,{m(t)[0] - 0.5:.2f},{m(t)[0]:.2f})':volume=0.15" for t, *_ in RULES]
    duck += [f"volume=enable='between(t,{m(136.0)[0]:.2f},{m(137.2)[0]:.2f})':volume=0.2"]
    duck += [f"volume=enable='between(t,{m(t)[0] - 0.1:.2f},{m(t)[0] + e - s0 + 0.2:.2f})':volume=0.45" for f, s0, e, t, *_ in LINES]
    flt.append(''.join(f'[a{k}]' for k in bg) + f'amix=inputs={len(bg)}:normalize=0,' + ','.join(duck) + '[bg]')
    flt.append(''.join(f'[a{k}]' for k in vo) + f'amix=inputs={len(vo)}:normalize=0[vo]')
    flt.append('[bg][vo]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100[out]')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *ins, '-filter_complex', ';'.join(flt),
                    '-map', '[out]', '-t', f'{out_len():.3f}', '-ac', '2', '-ar', '44100', path], check=True)
    return path

def check():
    """Varuje, když střih přeřízne repliku."""
    for f, s0, e, t, v, txt, _ in LINES:
        if not any(a <= t and t + e - s0 <= b + 0.05 for a, b in KEEP):
            print('!! replika přes střih:', t, txt or f)

def main():
    check()
    au = audio(os.path.join(HERE, 'mix.wav'))
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if au:
        cmd += ['-i', au, '-c:a', 'aac', '-b:a', '192k']
    cmd += ['-vf', 'fps=30', '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-shortest', OUT]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in src_frames():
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
