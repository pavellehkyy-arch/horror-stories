# 5. Vizuální styl

## Formát

1080×1920, 30 fps. SVG se autoruje v souřadnicích `0 0 310 551`
(poměr 9:16) a renderuje:

```bash
rsvg-convert -w 1080 -h 1920 scene.svg -o scene.png
```

Statické plotny renderuj na **1620×2880** (1,5×), aby snesly nájezd.

## Paleta

| Použití | Barva |
|---|---|
| Zářivka | `#e9fbf6` → `#9fd2c6` |
| Stěny vozu | `#13232a` / `#0e1b21` |
| Sedačky | `#0e2f2b` → `#164a42` |
| Bunda hlavní postavy | `#2f6b4a` → `#12301f` |
| Pleť | `#f0e6da` → `#a8998c` |
| **Teplá (jen klimax)** | `#e8ab4e`, `#c99038`, `#efc772` |
| Žlutá (jen hook) | `#FFD23F` |

**Pravidlo jediné teplé barvy:** celé video běží ve studené modrozelené.
Jantarová přijde až s otevřením dveří. Divák to necítí jako barvu, ale jako
nebezpečí. Když se teplá objeví dřív, beat nefunguje.

Každá plotna končí vinětou:

```xml
<radialGradient id="vg" cx="0.5" cy="0.46" r="0.70">
  <stop offset="0.38" stop-color="#000" stop-opacity="0"/>
  <stop offset="1" stop-color="#000" stop-opacity="0.9"/>
</radialGradient>
```

## Hlavní postava

Generátor `hero()` v `pipeline/hero.py`, parametry `turn`, `down`, `glow`,
`sc`, `breath`.

Prvky: čepice s ohrnutým lemem, vlasy pod ní, **zelená bunda**
(vazba na SMS „you're wearing the green jacket"), sluchátka na krku,
popruh batohu, límec se zipem.

Obličej: oči s odleskem a obočím, náznak nosu tenkou linkou, **žádná pusa**.
To drží styl „bezobličejový, ale živý" a divák se může s postavou ztotožnit.

Dech: elipsa s radiálním přechodem, opacity `0.55·(1-k)²`. S plnou
krycí barvou vypadá jako skvrna.

## Antagonista

`face_svg()` v `pipeline/face.py`.

Bledá hlava pod dispečerskou čepicí, dvě tenké tmavé srpky místo očí,
úšklebek přes celý obličej se svislými zuby. Parametr `grin` ho rozšiřuje.

**Vlastní návrh, ne překreslená cizí postava.** Pokud stavíš nový díl,
nech design vzniknout znovu — jinak se série stane kopií.

Objevuje se třikrát: dva glitchové prostřihy v hooku, pak naplno po
otevření prostoru. **Po tom plném odhalení už žádný glitch.**

## Interiér — co prodává realismus

Pořadí podle účinku:

1. **Tunelová světla probleskující za okny.** Jediná věc, která prodá,
   že vlak jede.
2. Stropní ventilační mřížky a žebra mezi poli.
3. Odlesky zářivek protažené po podlaze.
4. Držáky madel u stěny.
5. Prošívání na sedačkách (dvě tenké linky).
6. Mastné šmouhy a odraz interiéru na skle okna.
7. Jemné filmové zrno přes hotové video (`noise=alls=4:allf=t`).

## Telefon

Obrazovka musí být čitelná, takže telefon zabírá většinu výšky rámu.
Bubliny: šířka `min(186, znaky × velikost × 0.60 + 22)`. Text zalamuj
ručně — automatické zalomení v SVG neexistuje a text přeteče.

Nahoře notifikační banner, který sjede shora s odskokem, drží ~2,5 s
a zmizí. Ta jediná animace stačí.
