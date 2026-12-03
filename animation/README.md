# Animace

Dvě cesty, které se nevylučují:

## 1. Vektorová vrstva (běží tady, bez instalace)
`hook_demo/gen_hook.py` — Python generuje SVG na snímek, `rsvg-convert` je převede na PNG, `ffmpeg` složí video. Žádný Blender, žádné externí knihovny.

```bash
cd hook_demo
python3 gen_hook.py
for f in frames/*.svg; do rsvg-convert -w 1080 -h 1920 "$f" -o "${f%.svg}.png"; done
ffmpeg -y -framerate 30 -i frames/f%04d.png -c:v libx264 -pix_fmt yuv420p -crf 20 hook_4s.mp4
```

`hook_4s.mp4` je nástřel hooku dílu 1 (0:00–0:04): detail vyšívky PRICE → kamera couvá → zpětné zrcátko s cizím obličejem → oční kontakt ve 2,75 s. Kompozice, timing a titulek odpovídají scénáři; vizuální úroveň ne — je to **kontrolní render timingu**, ne finální obraz.

**K čemu tahle cesta slouží dlouhodobě:** notifikace UNKNOWN NUMBER, pravidla, hodiny, titulkové karty a finální volba. Tyhle assety musí vypadat v každém dílu identicky, a kód to zaručí líp než ruční práce. Exportují se s alfa kanálem a skládají se nad 3D render.

## 2. Blender (prostředí a postavy)
Pro vzhled referenčních videí. Dva sety na celou sérii:
- **A** — interiér autobusu
- **B** — ranní cesta + veranda

Prompt pro Claude Code na první 4 sekundy: [`PROMPT-claude-code-4s.md`](PROMPT-claude-code-4s.md)
