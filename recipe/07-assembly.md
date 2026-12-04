# 7. Sestavení

Řídí `pipeline/build.py`.

## Střihová osa

Záběry se nekotví na absolutní čas, ale na **konce frází**:

```python
e = lambda i, d=0.0: C[i][1] + d     # konec fráze i, plus odsazení

SHOTS = [
  (0.00,        e(0, 0.10),  'clip',  'ext1'),
  (e(0, 0.10),  e(0, 0.37),  'clip',  'glitchA'),
  (e(0, 0.37),  e(1, 0.25),  'clip',  'hero_idle', 0.0),
  ...
]
```

Když se změní narace, osa se přepočítá sama.

Cíl: **35–40 střihů na 90 s.** Žádný záběr přes 3,5 s, většina kolem 1,5.

## Čtyři druhy záběrů

| Druh | Co dělá |
|---|---|
| `clip` | hotová animace; když je kratší než místo, **časově se natáhne** |
| `fit` | animace vždy natažená přesně na délku záběru |
| `walk` | výřez z dlouhého průjezdu |
| `still` | plotna s pomalým nájezdem (`zoompan`) + mikro-posun |
| `punch` | prudký nájezd na konkrétní bod plotny |

**Nikdy `-stream_loop`.** Když je slot delší než klip, smyčka viditelně
skočí na začátek. Místo toho:

```python
avail = dur(clip) - ss
if avail < d - 0.02:
    f = d / avail
    # setpts=f*PTS  → klip se zpomalí přesně na délku záběru
```

Tohle byla jedna z chyb, které bylo vidět na první pohled.

## Titulky

Každý blok je samostatný `drawtext` s `enable='between(t,a,b)'`.
Filtrů je ~80, takže se aplikují **po dávkách po 14** v několika
průchodech — jeden filtergraph s osmdesáti `drawtext` je nespolehlivý.

```
drawtext=fontfile=FiraSans-ExtraBold.ttf:textfile=caps/c000.txt:
  fontsize=<dopočítaná>:fontcolor=white:
  borderw=8:bordercolor=black@0.92:shadowx=0:shadowy=8:shadowcolor=black@0.55:
  x=(w-text_w)/2:y=h*0.735-text_h/2:enable='between(t,1.20,2.05)'
```

Text dávej **do souboru** (`textfile=`), ne do `text=`. Apostrofy
a uvozovky ve `text=` rozbíjejí filtergraph.

## Finální úprava

```bash
-vf "noise=alls=4:allf=t,eq=contrast=1.05:saturation=1.05"
-c:v libx264 -preset medium -crf 21 -maxrate 13M -bufsize 20M
-pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart
```

Výsledek ~36 MB na 90 s.

## Chyby, které stály čas

**Bloom přes `blend=screen` posune barvy do fialova.** Zkoušel jsem
`split → gblur → blend=all_mode=screen:all_opacity=0.20` pro záři zářivek.
Studená zelená se změnila v mauve a zelená bunda zmizela. Záři dělej
v rendereru (světlejší polygon s nízkou opacity kolem zdroje), ne filtrem
přes hotové video.

**Zrno přes CRF 17 vyhnalo soubor na 1,17 GB.** `noise` zásadně zvedá
datový tok. S nasazeným zrnem jeď CRF 21 a `maxrate`.

**Titulky přetékaly přes okraj.** Velikost písma se musí dopočítat
měřením v Pillow (`ImageFont.getlength`), ne odhadem ze znaků.

**Osamocená slova na konci věty.** Dělení po pevných trojicích vyrobí
`3+3+1`. Použij `k = ceil(n/3)` a zbytek rozpusť.

**Titulky kulhaly za hlasem.** Chybí předstih. 0,15 s stačí.

**Skill otevřený před sběrem materiálu.** Když si otevřeš návod na
formát dřív, než máš obsah, vznikne vyleštěná prázdná šablona.
