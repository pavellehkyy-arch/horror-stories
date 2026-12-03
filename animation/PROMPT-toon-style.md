# Prompt pro nový chat: kreslený (toon) styl náhledu SEAT 14

Zkopíruj všechno pod čárou do nového chatu v Claude Code (repo `horror-stories`) a přilož referenční fotku (screenshot z reelsu „POV: A stranger is driving your school bus“).

---

Pracuješ v repu `horror-stories`. Šetři limit: odpovídej česky a stručně, nečti celé soubory, hledej přes `grep -n`, kontrolní obrázky prohlížej jen jako jeden souhrnný list.

**Výchozí stav:** na větvi `claude/intelligent-ritchie-1qodx0` je hotový 4s náhled ve složce `animation/blender/preview_4s/` (Blender přes Python modul `bpy`, render Cycles na CPU):
- `build_scene.py` (~830 řádků): autobus, děti, řidič, zpětné zrcátko, POV kamera Eliho, 3 záběry, 120 snímků. Všechny materiály vznikají ve funkci `mat()`, nastavení renderu je v `render_settings()`. Volby: `--frames 1-120` nebo `15,60,110`, `--scale` (% z 1080×1920), `--samples`, `--out`.
- `compose.py`: zvětšení, vinětace, titulek, zvuk z ElevenLabs (`sfx_bus_elevenlabs.mp3`) → mp4.
- Pokud tvoje větev tyhle soubory nemá: `git fetch origin claude/intelligent-ritchie-1qodx0 && git checkout FETCH_HEAD -- animation/`.

**Instalace (jednou, pár minut, běží na pozadí):**
`python3 -m venv /tmp/bv && /tmp/bv/bin/pip install -q bpy==5.2.5` (Python 3.13). Spouštění: `/tmp/bv/bin/python build_scene.py ...`

## Úkol
Přidej do `build_scene.py` přepínač `--style toon` (výchozí zůstane současný styl), který scénu vykreslí kresleně jako na přiložené fotce. **Scénu, postavy, kameru ani záběry neměň.**

Znaky referenčního stylu: černé obrysy kolem tvarů (cca 2–3 px při 1080 px šířky), ploché barvy se 2 tóny (světlo a jemný stín), žádné textury, žádný šum, mírně zelenošedá paleta, jasný strop.

Doporučené řešení (rychlé na CPU):
1. **Materiály** v `mat()`: při `toon` plochá barva přes Emission (síla ~1) a druhý, o ~25 % tmavší tón podle prahu z uzlu Ambient Occlusion nebo směru normály ke světlu. Žádné odlesky. Krajina za okny (`fog=True`) zůstane, jak je.
2. **Obrysy:** obrácený obal (inverted hull). Na konci `build()` přidej každému meshi modifikátor Solidify (tloušťka ~0,006–0,01 m, `use_flip_normals=True`, `material_offset` na černý materiál) a černý materiál, který je přes Geometry → Backfacing vidět jen zezadu (jinak průhledný). Freestyle nepoužívej, při stovkách objektů je pomalý.
3. **Zrcátko** nech jako kovové zrcadlo: odráží ploché materiály, takže oči řidiče zůstanou vidět.
4. **Render při `toon`:** samples 4–6, odšumění vypnout, pokud je obraz čistý, `max_bounces` 1–2, bez hloubky ostrosti a bez motion bluru. View transform `Standard` (ať barvy sedí na hex).

## Postup (kvůli limitu přesně takhle)
1. Uprav kód (`mat()`, `render_settings()`, krátká funkce na obrysy). Nevypisuj mi kód do chatu.
2. Jeden testovací běh: `--style toon --frames 15,60,110 --scale 35`. Slož ho do JEDNOHO obrázku vedle sebe, prohlédni si ho a změř čas na snímek. Oprav jen to, co je zjevně špatně (nejvýš 2 kola).
3. Plný render na pozadí: `--style toon --frames 1-120 --scale 67 --out frames_toon` a pak `python3 compose.py frames_toon preview_4s_toon.mp4`. Na průběh se nedívej, počkej na notifikaci o dokončení.
4. Pošli mi `preview_4s_toon.mp4` a v 1–2 větách napiš čas na snímek a odhad pro celý 3min díl (5 400 snímků).
5. Commitni a pushni skripty a mp4 (bez složek se snímky). Do `animation/README.md` přidej 2 řádky o `--style toon`.

ElevenLabs ani jiné placené nástroje nepoužívej, zvuk už máme.
