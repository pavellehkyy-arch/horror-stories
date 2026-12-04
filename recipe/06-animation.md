# 6. Animované záběry

Obraz nevzniká v generátoru videa. Každý animovaný záběr je **Python,
který vyrobí N snímků SVG**, ty se vyrenderují a spojí:

```python
for i in range(n):
    open('f.svg','w').write(frame(i/(n-1)))
    subprocess.run(['rsvg-convert','-w','1080','-h','1920','f.svg','-o',f'{i:04d}.png'])
subprocess.run('ffmpeg -framerate 30 -i %04d.png -c:v libx264 -crf 17 -pix_fmt yuv420p out.mp4')
```

Rychlost: ~0,2 s na snímek. 540 snímků ≈ 2 minuty.

## Průjezd prostorem — `carwalk.py`

Nejdůležitější kus. Perspektivní projekce počítaná snímek po snímku:

```python
VPX0, VPY0, F = 150.0, 272.0, 116.0      # úběžník a ohnisko
HW, FLOOR, CEIL = 1.30, 1.05, -1.05      # polovina šířky, podlaha, strop
SP = 1.05                                 # rozestup polí
ZN, ZF = 0.42, 10.0                       # blízká a daleká rovina

def P(x, y, z):
    return (VPX + x*F/z, VPY + y*F/z)
```

Pole se recyklují: `z = k*SP - trav + ZN`, a když vyjedou za kameru,
vrátí se dozadu. Tím vzniká nekonečný průjezd.

**Co jsem si při ladění ověřil:**

- `F = 168` a `ZN = 1.5` dává katedrálu, ne vůz. Zuž ohnisko na ~116.
- `ZN` musí být tak malé, aby nejbližší geometrie **přesahovala přes
  okraje rámu**. Při `ZN = 1.5` zůstanou po stranách černé pruhy.
- Dokonalá symetrie se čte jako tunel. Rozbij ji rozkývaným úběžníkem:
  `VPX = VPX0 + 2.6·sin(t·0.63) + 1.2·sin(t·1.41)`.
- Vzdálenost musí mít mlhu: `fog(z) = clamp((z-1.25)/6.2, 0, 0.90)`,
  použij jako `opacity = 1 - fog(z)·k`.

Mihotání zářivek: jedna strana má nepravidelný výpadek.

```python
ph = (t*1.7) % 6.0
fl = 0.55 + 0.45*abs(sin(ph*60)) if ph < 0.22 else (0.42 if 3.0 < ph < 3.16 else 1.0)
```

## Záběry postavy — `hero.py`

Šest záběrů ze stejného generátoru:

| Záběr | Co dělá |
|---|---|
| `hero_idle` | sedí, dýchá, přes obličej přejede světlo |
| `hero_phone` | dívá se dolů, obrazovka svítí zespodu, při zprávě cukne |
| `hero_look` | zvedne hlavu k hlášení |
| `hero_stand` | postaví se, kamera odjede nahoru |
| `hero_reflect` | **odraz v okně, za ním se vynoří tvář** |
| `hero_rake` | profil, světla přejíždějí přes tvář |

`hero_reflect` je nejsilnější beat videa: divák uvidí antagonistu dřív
než postava.

## Okno — `shots2.py`

Čtyři vrstvy s různou rychlostí (parallax):

| Vrstva | Rychlost | Obsah |
|---|---|---|
| Daleká stěna | `p·300` | obklad, sloupy, staniční cedule |
| Střední | `p·760` | pilíře, lavičky, koše |
| Zářivky | `p·1500` | stropní pásy + rozmazané dohasínání |
| Hrana nástupiště | `p·2400` | tmavé bloky, nejvíc rozmazané |

Rozmazání: každý prvek se vykreslí dvakrát posunutě s nižší opacity.

Na skle navíc odraz interiéru a statické mastné šmouhy — ty prodají,
že se díváme přes tabuli, ne otvorem.

## Telefon — `shots2.py`

Posloupnost: tři pulzující tečky „píše" → bublina vyskočí zespodu
(`scale 0.86 → 1.0`, `oy 16 → 0`) → telefon cukne
(`3.4·sin((p-land)·150)` po dobu 0,16 s) → shora sjede banner.

## Glitch — `glitch.py`

Nedělej v SVG. Vezmi hotovou plotnu a rozbij ji v Pillow:

```python
# náhodné vodorovné pásy posunuté do stran
# posun kanálů R a B o ±20 px
# ztmavení každého třetího řádku na 74 %
```

8 snímků stačí. Dva prostřihy v hooku, víc je únavné.

## Koncová karta — `choice3.py`

**Nedělej z ní grafiku.** Posklád ji ze dvou **skutečných snímků filmu**:
horní polovina je místo, kam dojedeš, když zůstaneš, spodní je to, ke
komu jdeš, když vystoupíš. Divák se pak nerozhoduje mezi dvěma nápisy,
ale mezi dvěma místy, která právě viděl.

Panely najedou z protilehlých stran, cedulky vyskočí, dole zůstane
otázka a výzva ke komentáři.

Sazba přes Pillow (`ImageDraw`, `ImageFont`), ne SVG — je potřeba měřit
šířky textu a kompozitovat obrázky.
