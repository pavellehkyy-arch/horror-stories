"""Složí náhled: snímky z Blenderu + vinětace + titulková vrstva (alfa) + zvuk → mp4.

python3 compose.py [frames_dir] [out.mp4]
Titulková vrstva se ukládá zvlášť do titles/ (PNG s alfou), jde měnit bez renderu scény.
"""
import os, sys, math, subprocess, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FR = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'frames')
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'preview_4s.mp4')
W, H, FPS = 1080, 1920, 30
FONT = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
SIGNAL = (242, 107, 42)
LINES = [("Mr. Price's jacket.", (255, 255, 255)), ("Not Mr. Price.", SIGNAL)]
T_IN, T_DUR, RISE = 0.10, 0.35, 18
TOP = 250  # horní třetina

def title_layer(t):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    u = max(0.0, min(1.0, (t - T_IN) / T_DUR))
    if u <= 0:
        return im
    e = 1 - (1 - u) ** 3
    f = ImageFont.truetype(FONT, 84)
    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ds, d = ImageDraw.Draw(shadow), ImageDraw.Draw(im)
    y = TOP + RISE * (1 - e)
    for txt, col in LINES:
        w = d.textlength(txt, font=f)
        x = (W - w) / 2
        ds.text((x, y + 5), txt, font=f, fill=(0, 0, 0, int(170 * e)))
        d.text((x, y), txt, font=f, fill=(*col, int(255 * e)))
        y += 108
    shadow = shadow.filter(ImageFilter.GaussianBlur(9))
    return Image.alpha_composite(shadow, im)

def vignette():
    y, x = np.mgrid[0:H, 0:W]
    r = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H / 2) / (H * 0.6)) ** 2)
    v = 1 - 0.38 * np.clip(r - 0.45, 0, 1) ** 1.6
    return v[..., None]

def main():
    frames = sorted(glob.glob(os.path.join(FR, 'f*.png')))
    tdir, cdir = os.path.join(HERE, 'titles'), os.path.join(HERE, 'comp')
    os.makedirs(tdir, exist_ok=True)
    os.makedirs(cdir, exist_ok=True)
    vig = vignette()
    rng = np.random.default_rng(14)
    for i, p in enumerate(frames):
        t = i / FPS
        base = Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS)
        a = np.asarray(base).astype(np.float32) * vig
        a += rng.normal(0, 2.2, a.shape[:2])[..., None]  # jemné zrno
        base = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
        tl = title_layer(t)
        tl.save(os.path.join(tdir, f't{i + 1:04d}.png'))
        Image.alpha_composite(base, tl).convert('RGB').save(os.path.join(cdir, f'c{i + 1:04d}.png'))
    dur = len(frames) / FPS
    wav = os.path.join(cdir, 'hum.wav')
    sfx = os.environ.get('SFX', os.path.join(HERE, 'sfx_bus_elevenlabs.mp3'))
    if os.path.exists(sfx):  # zvuk z ElevenLabs, srovnaný na hlasitost pro sociální sítě
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', sfx, '-t', f'{dur}',
            '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11,afade=t=in:d=0.1,afade=t=out:st=%.2f:d=0.2' % (dur - 0.2),
            '-ar', '48000', wav], check=True)
        sfx = None
    if sfx is not None:  # bez souboru: syntetický podkres
        # podkres: nízký hum motoru + rachot, dva otřesy (0,9 s a 2,45 s), střih na C ztiší
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error',
            '-f', 'lavfi', '-i', f'anoisesrc=color=brown:amplitude=0.5:duration={dur}:seed=14',
            '-f', 'lavfi', '-i', f'sine=frequency=48:duration={dur}',
            '-f', 'lavfi', '-i', f'sine=frequency=96:duration={dur}',
            '-filter_complex',
            '[0]lowpass=f=180,volume=0.9[n];[1]volume=0.35[s1];[2]volume=0.12,tremolo=f=7:d=0.4[s2];'
            '[n][s1][s2]amix=inputs=3:normalize=0,'
            "volume='1+1.8*exp(-pow((t-0.9)*9,2))+1.8*exp(-pow((t-2.45)*9,2))-0.35*gte(t,2.9)':eval=frame,"
            'afade=t=in:d=0.15,afade=t=out:st=%.2f:d=0.25,alimiter=limit=0.7' % (dur - 0.25),
            wav], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS),
        '-i', os.path.join(cdir, 'c%04d.png'), '-i', wav,
        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'slow',
        '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', OUT], check=True)
    print('hotovo:', OUT)

if __name__ == '__main__':
    main()
