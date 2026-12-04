---
name: horror-video
description: Kompletní recept na animované hororové video na výšku pro Reels/TikTok ve stylu série DO NOT ALIGHT. Použij vždy, když mám vytvořit nový díl nebo video v tomhle stylu.
---

# Hororové video — recept

Plná dokumentace, generátory a hotový díl:
**https://github.com/pavellehkyy-arch/horror-stories**
Na začátku práce si repozitář naklonuj a čti `SKILL.md` a `recipe/`.

Obraz nevzniká v generátoru videa. Každý záběr je Python, který vyrobí
N snímků SVG, ty se renderují přes `rsvg-convert` a skládají v `ffmpeg`.

## Výstup

1080×1920, 30 fps, 85–95 s, pod 50 MB. Chladná modrozelená paleta,
vypravěč ve druhé osobě, titulky po 2–3 slovech, volba v komentářích.

## Pořadí práce — neměnit

Když se začne obrazem, vznikne hezké video bez motoru.

1. **Příběh** — dva zdroje, zasazená bomba, nemožné účetnictví
2. **Scénář a titulky**
3. **Hlasy** (ElevenLabs) — a *počkat na ně*, délky frází určují střihovou osu
4. **Zvuková osa** — detekce pauz, vložené mezery, mix
5. **Vizuální plotny** (SVG)
6. **Animované záběry** (generátory)
7. **Sestavení** (ffmpeg)
8. **Kontrola**

## Motor příběhu

Dva zdroje informací, oba pro postavu autorita, oba tvrdí opak.
**Každý má informaci, kterou mít nemůže** — jeden tvrdý důkaz proti
každému, oba stejného typu, ani jeden nevysvětlitelný tím druhým.
Tím je volba na konci nerozhodnutelná a ne hádanka s řešením.

Nefunguje: jeden zdroj zjevně děsivý, druhý zjevně normální.

Než začneš psát, napiš si **obě verze pravdy**. Obě musí sedět se vším,
co epizoda ukáže.

## Nepřekročitelná pravidla

1. Druhá osoba, přítomný čas. Divák *je* postava.
2. Zasazená bomba v prvních 15 s, návrat v posledních 25 s, **stejný záběr**.
3. Horor je v účetnictví, ne v krvi — číslo, které nesedí, ne monstrum.
4. Žádná krev, žádná bytost v záběru. Hrozba je informace.
5. Konkrétní čísla (1:04, ROUTE 9, CAR 1407) dělají věrohodnost.
6. Konec je volba, ne odhalení. Obě možnosti po obratu podezřelé.
7. Max 3 slova na titulek, nikdy osamocené slovo, předstih 0,15 s před hlasem.
8. Jedna žlutá v celém videu — jedno slovo v hooku.
9. Jedna teplá barva — přijde až v klimaxu.
10. Ticho jako zvuk: žádný ruch prostředí až do klimaxu.
11. 35–40 střihů na 90 s, žádný záběr přes 3,5 s, v každém se něco hýbe.

## Technické pasti

- **Nikdy `-stream_loop`** na záběr delší než klip — viditelně skočí na
  začátek. Použij `setpts` a klip natáhni na délku záběru.
- **Bloom přes `blend=screen` posune barvy do fialova.** Záři dělej
  v rendereru, ne filtrem přes hotové video.
- **Zrno přes CRF 17 vyrobí 1,17 GB.** S `noise` jeď CRF 21 a `maxrate`.
- Velikost titulků dopočítej měřením v Pillow, ne odhadem ze znaků.
- Text titulků předávej `drawtext` přes `textfile=`, ne `text=`.
- ~80 `drawtext` filtrů aplikuj po dávkách po 14 ve více průchodech.
- U perspektivního průjezdu musí blízká rovina přesahovat přes okraje
  rámu, jinak zůstanou po stranách černé pruhy. Symetrii rozbij
  rozkývaným úběžníkem, jinak se to čte jako tunel.
- Narace z ElevenLabs neobsahuje místo pro hlášení — mezeru vlož
  do zvukové osy sám, uprostřed detekované pauzy.
- Naraci zrychli `atempo=1.07` a všechny detekované časy děl 1.07.

## Co prodává realismus

V tomhle pořadí: světla probleskující za okny · ventilační mřížky
a žebra · odlesky zdrojů protažené po podlaze · držáky madel ·
prošívání na sedačkách · šmouhy a odraz na skle · filmové zrno.

## Koncová karta

**Nedělej z ní grafiku.** Poskládej ji ze dvou skutečných snímků filmu —
horní polovina je místo, kam dojedeš při volbě 1, spodní při volbě 2.
Divák se pak rozhoduje mezi dvěma místy, která právě viděl.
Výzva ke komentáři slibuje další díl podle hlasování.
