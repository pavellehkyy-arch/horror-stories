# Prompt pro Claude Code — SEAT 14, úvodních 12 sekund (demo v2)

Zkopíruj všechno od čáry níž do Claude Code ve složce s naklonovaným repozitářem `horror-stories`.

---

Pracuješ v repozitáři `horror-stories`. Nejdřív si přečti:

- `episodes/seat-14-part-1-the-porch-light.md` — scénář dílu
- `references/production.md` — vizuální styl, paleta, titulky, zvuk
- `references/series-bible.md` — svět a mantinely
- `animation/hook_demo/` — **předchozí pokus, který neuspěl.** Projdi si `still.png`, ať víš, čemu se vyhnout.

## Co bylo na předchozím pokusu špatně

Tohle jsou konkrétní důvody, proč se dělá nová verze. Ber je jako akceptační kritéria:

1. **Nešlo poznat, že je to autobus.** Záběr ukazoval sedačku a palubku bez kontextu. Chyběly řady sedadel, ulička, okna, madla, pohyb.
2. **Postava neměla obličej.** Celé to bylo z přísného POV, takže divák neměl na koho se dívat a s kým cítit.
3. **Zpětné zrcátko nefungovalo.** Nečitelné a kompozičně matoucí. **V tomhle demu zrcátko vůbec nepoužívej** — řidiče uvidíme zezadu z uličky, což je přirozený pohled dítěte ze zadní řady.

## Zadání

Vyrob v **Blenderu (Python API, headless)** úvodních **12,0 sekund** dílu 1.

**Výstup:** `animation/blender/demo_v2/demo_v2.mp4` — 1080×1920, 30 fps, 360 snímků, H.264.

Scéna se buduje **skriptem**, ne ručním klikáním. Musí jít reprodukovat a verzovat.

## Postavy

Tři děti v posledních dvou řadách. Každá musí být rozpoznatelná **podle siluety**, ne podle barvy.

| | **ELI, 10** | **NINA, 10** | **THEO, 11** |
|---|---|---|---|
| Role | hlavní postava | ta, co mu uvěří první | ta, co pochybuje |
| Vlasy | tmavé kudrny, nízká silueta | culíky s korálky, vysoká silueta | kulich, vlasy schované |
| Oblečení | zelená mikina s kapucí | červená prošívaná bunda | šedý svetr, brýle |
| Sedí | čtrnáctka, poslední řada vlevo u okna | poslední řada vpravo | předposlední řada vlevo, otočený dozadu |
| Výraz | soustředěný, napjatý | zvědavá → vážná | znuděný → nejistý |

**Obličeje jsou povinné a musí být čitelné na mobilu.** Oči ať zabírají aspoň 2 % výšky obrazu v detailech. Styl obličeje: jednoduchý, ploché barvy, výrazné oči, minimální ústa — **žádný realismus**. Mimika stačí ve třech polohách (klid / pozvednuté obočí / přimhouřené oči) přes shape keys.

Řidič: jen záda a ramena, **fleecová bunda s vyšitým PRICE**, obličej v tomhle demu nevidíme vůbec.

## Set — interiér školního autobusu

Nejdůležitější úkol. **Test: zastav libovolný snímek, ukaž ho někomu, kdo nic neví. Do jedné sekundy musí říct „školní autobus".** Když to neřekne, set není hotový.

Povinné prvky:
- **Řady sedaček po obou stranách s uličkou uprostřed**, ubíhající do dálky k řidiči. Tohle je ten jediný nejdůležitější obraz celého setu.
- **Okna po obou stranách** s ranním světlem a **ubíhající krajinou** (mlha, holé stromy, pole)
- **Žlutá** — aspoň jeden kus karoserie viditelný v okně (předek autobusu v zatáčce) nebo žlutý rám oken zevnitř
- **Madla a držadla** u stropu
- **Nouzové dveře vzadu** s červenou pákou a nápisem EMERGENCY EXIT
- **Gumová podlaha** s protiskluzovým pruhem v uličce
- Batohy, bundy přes opěradla, **visící popruh, který se houpe**
- 6–8 dalších dětí jako statisté v předních řadách, rozostřené, bez detailu

**Autobus musí být v pohybu.** Statický autobus nevypadá jako autobus:
- celý obraz se jemně houpe (nízká amplituda, nepravidelně)
- krajina za okny ubíhá
- popruh a šňůrky od kapuce se kývají
- občasný otřes na nerovnosti (2× za 12 sekund)

## Záběrník

Šest záběrů, dialog anglicky (vypálené titulky řeš až jako samostatnou vrstvu).

| # | Čas | Záběr | Obsah |
|---|---|---|---|
| 1 | 0,0–2,0 | **Celek z uličky dozadu** | Zadní část autobusu. Všechny tři děti v záběru. Ranní světlo z oken. Tenhle záběr musí jednoznačně říct „školní autobus". |
| 2 | 2,0–4,0 | **Polodetail Eli** | Dívá se dopředu přes opěradla. Replika: **„That's not Mr. Price."** |
| 3 | 4,0–5,5 | **Detail Theo** | Brýle, kulich, znuděný. Pokrčí rameny. Replika: **„So? Drivers swap."** |
| 4 | 5,5–7,5 | **Pohled Eliho očima dopředu uličkou** | Řidičova záda. Pomalý přísun kamery. Doostří se vyšívka **PRICE**. Bez repliky. |
| 5 | 7,5–9,5 | **Nina se nakloní do uličky** | Podívá se dopředu, vrátí se zpátky. Replika: **„...His name's on it."** |
| 6 | 9,5–12,0 | **Trojzáběr, všichni tři** | 1,5 s ticho. Pak Nina: **„Eli. Where's Mr. Price?"** Dojezd na Eliho obličej. Střih do černé. |

Střihy jsou tvrdé, žádné prolínačky. Záběr 4 je jediný s pohybem kamery.

## Styl

Podle `references/production.md`:
- **stylizované 3D, ploché barvy, žádné textury**, jednoduchá geometrie
- měkké ambientní světlo zepředu a z oken, žádné ostré stíny
- paleta: sedačky `#2f4f3a`, ranní mlha `#aab3b6`, fleece `#2e3f3a`, nit vyšívky `#e9e2d2`
- **signální barva `#f26b2a` se v tomhle demu nesmí objevit nikde** — je rezervovaná pro notifikace
- mírná vinětace, lehká hloubka ostrosti (statisté vepředu rozostření)
- renderuj v **EEVEE**, ne Cycles — rychlost je důležitější než fyzikální přesnost a styl je plochý

## Technické požadavky

- Blender 4.x, Python API, headless (`blender -b -P build_scene.py`)
- **Kolekce:** `bus_interior`, `characters`, `extras`, `camera_rig`, `lighting`, `props`
- Oči jako **samostatné objekty**, aby šel pohled animovat nezávisle
- Ústa přes shape keys, otvírání na slabiky — **žádný plnohodnotný lip sync**, referenční styl ho nemá
- `render.sh` spustí celý řetěz: scéna → snímky → ffmpeg → mp4
- Titulky **nerenderuj do obrazu** — až jako samostatnou vrstvu s alfa kanálem, ať jdou měnit bez nového renderu scény
- Set autobusu musí být **znovupoužitelný pro celou sérii.** Z tohohle setu budou vycházet všechny další záběry dílu 1 i dílů 2–5.

## Akceptační kritéria

Než mi to ukážeš, projdi si tohle:

- [ ] Zastavený snímek z kteréhokoliv záběru → cizí člověk do 1 s řekne „školní autobus"
- [ ] Každé ze tří dětí poznám **podle siluety** i v černobílém náhledu
- [ ] Obličeje a oči jsou čitelné při šířce 400 px (velikost na mobilu)
- [ ] Žádný snímek není úplně statický
- [ ] Vyšívka PRICE je v záběru 4 čitelná
- [ ] Signální oranžová se nikde neobjevuje

## Mantinely

- Žádná krev, brutalita ani lekačka.
- Řidič v tomhle demu nic nedělá — jen řídí.
- Dětem se nic nestane.
- Nic nadpřirozeného.

## Postup

1. **Nejdřív mi napiš, jak scénu rozvrhneš** — layout autobusu, rozmístění kamer, jak postavíš postavy. Nic nestav, dokud to neodsouhlasím.
2. Postav set a pošli mi **jeden statický render celku** (záběr 1). Počkej na reakci.
3. Teprve pak postavy, animaci a render celých 12 sekund.
4. Nakonec do `animation/README.md` dopiš, jak se render spouští, a napiš mi, co ze setu je znovupoužitelné a co bude potřeba dostavět pro třetí dějství (ranní cesta + veranda).
