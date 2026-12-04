import random, subprocess, os
from PIL import Image, ImageChops
OUT='anim'
src = Image.open(f'{OUT}/face_g.png').convert('RGB')
W,H = src.size

def glitch(img, rnd, amt=1.0):
    out = img.copy()
    n = rnd.randint(7, 16)
    ys = sorted(rnd.sample(range(0, H), n*2))
    for i in range(0, len(ys)-1, 2):
        y0, y1 = ys[i], ys[i+1]
        if y1 - y0 < 4: continue
        band = out.crop((0, y0, W, y1))
        dx = int(rnd.gauss(0, 46*amt))
        out.paste(band.transform(band.size, Image.AFFINE, (1,0,-dx,0,1,0)), (0, y0))
    r,g,b = out.split()
    sr = int(rnd.gauss(0, 20*amt)); sb = int(rnd.gauss(0, 20*amt))
    r = r.transform(r.size, Image.AFFINE, (1,0,-sr,0,1,0))
    b = b.transform(b.size, Image.AFFINE, (1,0,-sb,0,1,0))
    out = Image.merge('RGB', (r,g,b))
    px = out.load()
    for y in range(0, H, 3):
        for x in range(0, W, 1):
            c = px[x,y]; px[x,y] = (int(c[0]*0.74), int(c[1]*0.74), int(c[2]*0.74))
    return out

def seq(name, n, seed, amt=1.0, fps=30):
    d=f'{OUT}/{name}'; os.makedirs(d, exist_ok=True)
    rnd = random.Random(seed)
    for i in range(n):
        f = glitch(src, rnd, amt * (0.5 + rnd.random()))
        f.save(f'{d}/{i:04d}.png')
    subprocess.run(f'ffmpeg -v error -y -framerate {fps} -i {d}/%04d.png -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p {OUT}/{name}.mp4', shell=True, check=True)
    print(name,'ok')

seq('glitchA', 8, 11, 1.0)
seq('glitchB', 5, 29, 1.3)
seq('glitchC', 4, 47, 0.8)
