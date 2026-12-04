# pipeline

Funkční skripty, kterými vzniklo ep01. **Cesty uvnitř ukazují na
pracovní adresář, ve kterém se stavělo** (`/home/claude/build`) — při
použití je přepiš, nebo skripty spouštěj z adresáře, kde leží
`vo.mp3`, `pa.mp3` a podadresáře `anim/`, `scenes/`.

| Soubor | Co dělá |
|---|---|
| `carwalk.py` | průjezd vozem, perspektivní generátor, 540 snímků |
| `hero.py` | hlavní postava + šest jejích animovaných záběrů |
| `face.py` | antagonista, odhalovací záběr, plotna pro glitch |
| `glitch.py` | glitchové prostřihy (Pillow) |
| `anim.py` | exteriér vlaku, první verze okna, dveře |
| `shots2.py` | propracované okno a animovaný telefon |
| `choice3.py` | koncová karta ze skutečných snímků (Pillow) |
| `audio.sh` | zvuková osa: zrychlení, mezery, tlampač, mix |
| `build.py` | střihová osa, titulky, sestavení |
| `segments_example.py` | `SEGS` a `TXT` z ep01 jako vzor |
| `scenes/` | statické plotny v SVG |

## Pořadí

```bash
python3 carwalk.py && python3 hero.py && python3 face.py
python3 glitch.py && python3 anim.py && python3 shots2.py && python3 choice3.py
bash audio.sh
python3 build.py
```

## Závislosti

```
ffmpeg, ffprobe, rsvg-convert, python3-pillow
fonty: Fira Sans ExtraBold, DejaVu Sans, DejaVu Sans Mono
```
