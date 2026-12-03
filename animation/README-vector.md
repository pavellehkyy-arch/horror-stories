# Vektorový render (bez Blenderu)

```bash
cd animation
python3 shots_full.py            # 4350 SVG snímků do out/full/
cd out/full
ls *.svg | xargs -P 8 -I{} sh -c 'rsvg-convert -w 1080 -h 1920 "{}" -o "$(basename {} .svg).png"'
ffmpeg -framerate 30 -i f%05d.png -c:v libx264 -pix_fmt yuv420p -crf 20 out.mp4
```

`shots_full.py` bere i rozsah snímků (`python3 shots_full.py 0 545`), takže
se dá renderovat paralelně v několika procesech.

| soubor | co dělá |
|---|---|
| `engine/core.py` | kamera, perspektiva, painter's algorithm, linka, barrel distortion |
| `engine/bus.py` | set A — interiér autobusu (statická část se cachuje) |
| `engine/road.py` | set B — štěrková cesta u lomu, autobus zvenku, prach |
| `engine/chars.py` | kreslené 2D postavy vkládané do scény podle hloubky |
| `engine/overlay.py` | notifikace UNKNOWN NUMBER, displej mobilu, POV klín a ruce, titulky, manifest |
| `shots_full.py` | scénosled celého dílu podle v4 |

Pohled je POV hlavní postavy: kamera sedí v jejích očích na čtrnáctce,
`overlay.pov_lap()` kreslí její vlastní klín a ruce s telefonem.
