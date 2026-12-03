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

## 3. Náhled 4 s – Blender přímo z Claude Code (`blender/preview_4s/`)

Ověření, jestli jde 3D vyrábět rovnou přes Clauda bez ruční práce. Celá scéna je kód (`build_scene.py`), Blender běží jako Python modul `bpy` v cloudu.

```bash
pip install bpy==5.2.5          # Python 3.13; nebo Blender 5.x: blender -b -P build_scene.py -- ...
cd blender/preview_4s
BPY=python3 ./render.sh         # snímky (Cycles CPU) → titulky + vinětace + zvuk → preview_4s.mp4
```

- `build_scene.py --frames 20,60 --scale 40` = rychlé kontrolní snímky; `--save` uloží `scene.blend`.
- `--style toon` = kreslený styl jako u animovaných reelsů: ploché barvy přes Emission (2 tóny podle normály a AO), černé obrysy obráceným obalem (Solidify, tloušťka `--outline 0.008` m), zrcátko zůstává zrcadlem; render 6 vzorků bez odšumění, motion bluru a DOF, view transform Standard.
- Kreslený náhled: `build_scene.py --style toon --frames 1-120 --scale 67 --out frames_toon` a `python3 compose.py frames_toon preview_4s_toon.mp4`.
- Kolekce: `bus_interior`, `outside`, `characters`, `extras`, `props`, `camera_rig`, `lighting`.
- Titulky jsou samostatná vrstva s alfou (`titles/`), mění se v `compose.py` bez nového renderu scény.
- Vše POV Eliho (sedadlo 14, kamera `EYE`, jeho tělo je schované, vidět jsou rukávy): A 0–1,2 s pohled uličkou dopředu, plný autobus, Theo kouká přes opěradlo · B 1,2–2,8 s zaostření na záda řidiče → PRICE · C 2,8–4,0 s zpětné zrcátko (`MIRROR`, natočí se samo mezi oči řidiče a `EYE`), ve 3,2 s se řidič podívá přímo na Eliho.
- Zrcátko je skutečné zrcadlo (Cycles), obličej řidiče v něm není podvržený – při změně `EYE` nebo `MIRROR` zůstane odraz správný.
- Render: 4 jádra CPU, 55 % rozlišení, 12 vzorků + odšumění ≈ 25 s na snímek (~50 min za 4 s). S GPU nebo v EEVEE na Macu by to byly minuty.
