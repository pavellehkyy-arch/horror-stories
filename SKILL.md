---
name: horror-video
description: Kompletní recept na animované hororové video na výšku (Reels/TikTok) ve stylu série DO NOT ALIGHT — vlastní SVG generátory, ElevenLabs hlasy, ffmpeg sestavení. Použij vždy, když mám vytvořit nový díl nebo nové video v tomhle stylu.
---

# Hororové video — kompletní recept

> Přenositelná zkrácená verze pro instalaci do Clauda je
> [`skills/horror-video/`](skills/horror-video/) (nebo hotový balíček
> [`skills/horror-video.skill`](skills/horror-video.skill)).
> Tahle stránka je plná verze pro práci uvnitř repozitáře.

Tenhle repozitář **není** teorie. Je to funkční pipeline, která vyrobila
`episodes/ep01-do-not-alight/`. Když chce uživatel „vytvořit video",
postupuj podle téhle stránky a sahej do `recipe/` pro detaily.

## Co to vyrábí

Svislé video 1080×1920, 30 fps, 85–95 s, ~35 MB. Minimalistická 3D-plochá
animace v chladné modrozelené paletě, vypravěč ve druhé osobě, titulky po
2–3 slovech, volba v komentářích na konci. **Žádný externí video generátor** —
obraz vzniká z SVG, které si Claude napíše sám, vyrenderuje přes `rsvg-convert`
a poskládá v `ffmpeg`.

## Pořadí práce (neměnit)

Tohle pořadí je důležité. Když se začne obrazem, vznikne hezké video bez příběhu.

1. **Příběh** → `recipe/01-story.md`
   Vymysli dva zdroje, které si odporují, zasazenou bombu a nemožné účetnictví.
   Teprve když tohle drží, pokračuj.
2. **Scénář a titulky** → `recipe/02-script.md`
3. **Hlasy** → `recipe/03-voice.md`
   Vygeneruj přes ElevenLabs. **Počkej na hlasy, než budeš stavět obraz** —
   délky frází určují střihovou osu.
4. **Zvuková osa** → `recipe/04-audio.md`
   Detekce pauz, vložené mezery pro rozhlas, mix. Tím vznikne časová kostra.
5. **Vizuální plotny** → `recipe/05-visual.md`
6. **Animované záběry** → `recipe/06-animation.md`
7. **Sestavení** → `recipe/07-assembly.md`
8. **Kontrola** → `recipe/08-checklist.md`

## Nepřekročitelná pravidla

1. **Dva zdroje, oba autorita, jeden lže.** Každý má informaci, kterou mít
   nemůže. Divák nemá nástroj, jak rozhodnout. To je celý motor.
2. **Druhá osoba, přítomný čas.** Divák *je* postava.
3. **Zasazená bomba v prvních 15 s**, návrat v posledních 25 s.
4. **Horor je v účetnictví, ne v krvi.** Číslo, které nesedí — ne monstrum.
5. **Žádná krev, žádná bytost v záběru.** Hrozba je informace.
6. **Konkrétní čísla.** 1:04, ROUTE 9, CAR 1407. Specifičnost dělá věrohodnost.
7. **Konec je volba, ne odhalení.** Dvě možnosti, obě po obratu podezřelé.
8. **Max 3 slova na titulek**, s 0,15 s předstihem před hlasem.
9. **Jedna žlutá.** V celém videu smí být jedno zvýrazněné slovo v hooku.
10. **Ticho jako zvuk.** Žádný ruch kolejí/motoru až do klimaxu.

## Rychlý start pro nový díl

```bash
cd pipeline
# 1. uprav generátory na nové prostředí (barvy, geometrie)
python3 carwalk.py        # průjezd prostorem
python3 hero.py           # záběry hlavní postavy
python3 face.py           # antagonista + plotna pro glitch
python3 glitch.py         # glitchové prostřihy
python3 shots2.py         # okno + telefon
python3 choice3.py        # koncová karta
bash audio.sh             # zvuková osa z vo.mp3 + pa.mp3
python3 build.py          # sestavení + titulky
```

Podrobně, včetně toho, co se kdy pokazilo, je v `recipe/07-assembly.md`.
