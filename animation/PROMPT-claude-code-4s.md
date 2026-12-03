# Prompt pro Claude Code — SEAT 14, díl 1, první 4 sekundy

Zkopíruj celé níže uvedené zadání do Claude Code ve složce s naklonovaným repozitářem `horror-stories`.

---

Pracuješ v repozitáři `horror-stories`. Přečti si nejdřív:

- `episodes/seat-14-part-1-the-porch-light.md` — scénář dílu, sekce 3 (Hook) a 10 (Produkce)
- `references/production.md` — vizuální styl, paleta, titulky, zvuk
- `animation/hook_demo/` — vektorový nástřel stejného záběru; slouží jako **referenční timing**, ne jako cílová vizuální kvalita

## Úkol

Vyrob v Blenderu (Python API, headless) prvních **4,0 sekundy** dílu 1 jako soubor `animation/blender/shot_01_hook/` + vyrenderovaný `shot_01_hook.mp4`.

**Výstup:** 1080×1920, 30 fps, 120 snímků, H.264.

## Obsah záběru

Jediný plynulý pohyb kamery, bez střihu. POV je dítě v poslední řadě školního autobusu, kamera je zhruba ve výšce jeho očí.

| Čas | Co se děje |
|---|---|
| 0,0–0,4 s | Extrémní detail vyšívky **PRICE** na zádech fleecové bundy řidiče. Vidět stehy. |
| 0,4–2,6 s | Kamera plynule couvá a mírně stoupá. Odhalí se: záda řidiče, opěrka sedačky, palubka, čelní sklo a **zpětné zrcátko**. Zpomalující easing (ease-out), ke konci skoro zastaví. |
| 1,5 s | Nabíhá titulek (viz níže). |
| 1,95–2,08 s | Mrknutí očí v zrcátku. |
| 2,75–3,2 s | **Oči v zrcátku se posunou z pohledu na silnici na pohled do kamery.** Nic jiného se nehne. |
| 3,2–4,0 s | Drží. Kamera jen nepatrně dýchá. |

Oční kontakt ve 2,75 s je pointa celého záběru. Musí být malý a nepřehlédnutelný zároveň — žádný zoom, žádný zvukový náraz, jen posun pohledu.

## Vizuální styl

Řiď se `references/production.md`:
- stylizované 3D, **ploché barvy, žádné textury**, jednoduchá geometrie
- měkké ambientní světlo zepředu z čelního skla, bez ostrých stínů
- paleta: zelené sedačky (`#2f4f3a`), šedé ráno (`#aab3b6`), fleece (`#2e3f3a`), nit vyšívky krémová (`#e9e2d2`)
- **signální barva `#f26b2a` se v tomhle záběru objeví jen v titulku** — nikde v prostředí
- mírná vinětace

Postava řidiče je vidět zezadu: hlava, krk, ramena, záda. Obličej je vidět **jen v zrcátku**, a jen pás očí.

## Titulek

Od 1,5 s, náběh 0,35 s, posun zdola o ~18 px, pak drží do konce.

```
Mr. Price's jacket.      ← bílá
Not Mr. Price.           ← #f26b2a
```

Horní třetina, na střed, tučný bezpatkový font, s jemným tmavým stínem pro čitelnost. Nesmí kolidovat se zpětným zrcátkem — ve vektorovém nástřelu k tomu došlo a muselo se to přestavět.

Titulek vyrenderuj jako **samostatnou vrstvu s alfa kanálem** (`title_4s.mov` nebo PNG sekvence), aby šel měnit bez nového renderu scény.

## Jak to postav

- Celá scéna jako **Blender Python skript** (`build_scene.py`), ne ručně klikaná — potřebujeme ji reprodukovatelnou a verzovatelnou.
- Kamera animovaná z klíčových snímků, interpolace odpovídá ease-out z tabulky výše.
- Oči jako samostatné objekty nebo shape keys, aby šel pohled animovat nezávisle.
- `render.sh` spustí celý řetěz: scéna → snímky → ffmpeg → mp4.
- Set autobusu stav tak, aby se **dal použít na celou sérii** — pojmenované kolekce, odděl `bus_interior`, `driver`, `camera`, `lighting`. Ostatní záběry dílu z něj budou vycházet.

## Mantinely

- Žádná krev, žádná brutalita, žádná lekačka.
- Řidič nic nedělá kromě posunu pohledu.
- Nic nadpřirozeného — je to člověk v cizí bundě.

## Až to bude

1. Vyrenderuj `shot_01_hook.mp4` a ukaž mi ho.
2. Ulož scénu a skripty do `animation/blender/shot_01_hook/`.
3. Do `animation/README.md` dopiš, jak se render spouští.
4. Napiš mi, co ze setu autobusu je znovupoužitelné pro další záběry a co bude potřeba dostavět.

Nejdřív mi řekni, jak scénu rozvrhneš, a teprve pak ji stav.
