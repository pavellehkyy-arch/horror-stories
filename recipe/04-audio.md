# 4. Zvuková osa

Zvuk vzniká **před obrazem**. Časy frází určují, kde se střihá.

## Detekce frází

```bash
ffmpeg -hide_banner -i vo.mp3 -af silencedetect=noise=-36dB:d=0.25 -f null - 2>&1 | grep silence
```

Z toho vznikne seznam dvojic `(start, konec)` pro každou frázi. V ep01 jich
bylo 42 — přesně tolik, kolik má scénář vět. Ty dvojice se zapíšou do
`pipeline/segments_example.py` jako `SEGS` a texty jako `TXT`
(`None` tam, kde titulek nemá být, protože obsah nese obraz — třeba SMS).

Pro poslední dlouhou frázi spusť detekci znovu na užším úseku s jemnějším
prahem, aby se rozdělila.

## Zrychlení

Narace z ElevenLabs bývá o něco pomalejší, než formát snese:

```bash
ffmpeg -i vo.mp3 -af "atempo=1.07" vof.wav
```

Výška hlasu zůstane. Všechny detekované časy se pak dělí `1.07`.

## Vložené mezery

Narace neobsahuje místo pro hlášení. Rozřízni ji a vlož ticho:

```
b1 = 0 … 21.215        (konec věty před hlášením)
h1 = ticho 4.00 s      ← sem patří hlášení 1
b2 = 21.215 … 36.075
h2 = ticho 4.70 s      ← sem patří hlášení 2
b3 = 36.075 … konec
h3 = ticho 4.20 s      ← prostor pro koncovou kartu
```

Posuny pro přepočet časů titulků:

```python
def m(t):
    t = t / 1.07
    return t if t < 21.215 else (t + 4.00 if t < 36.075 else t + 8.70)
```

Řež **uprostřed detekované pauzy**, ne na hraně slova.

## Hlášení jako tlampač

```
highpass=f=320, lowpass=f=3400,
acompressor=threshold=-18dB:ratio=6,
volume=3.0, aecho=0.8:0.6:40:0.25,
adelay=<ms>|<ms>
```

Bez pásmové filtrace zní hlášení jako druhý vypravěč a iluze se rozpadne.

## Ruchy

**Ticho je záměr.** Žádný ruch kolejí až do klimaxu.

```
# rumble: nastoupí až s „vlak zpomaluje"
anoisesrc=c=brown:a=0.45, lowpass=f=110, afade=t=in:st=69.0:d=2.2
# podkladový bed po celou dobu, skoro neslyšný
anoisesrc=c=brown:a=0.30, lowpass=f=70, volume=0.18
```

## Mix

```
amix=inputs=5:duration=longest:normalize=0,
alimiter=limit=0.95,
afade=t=out:st=<konec-1>:d=1.0
```

Hlasitosti v ep01: narace 1.0, hlášení 0.85, rumble 0.34, bed 0.5.
`normalize=0` je nutné — jinak `amix` všechno ztiší na pětinu.

Hotový skript: `pipeline/audio.sh`.
