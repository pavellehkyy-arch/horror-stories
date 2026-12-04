# horror-stories

Pipeline na animované hororové video na výšku pro Reels a TikTok.
Celý obraz vzniká z SVG, které se generují v Pythonu, renderují přes
`rsvg-convert` a skládají v `ffmpeg`. Hlasy z ElevenLabs.

**Hlavní soubor: [`SKILL.md`](SKILL.md)** — postup od příběhu po hotový soubor.

| Složka | Co v ní je |
|---|---|
| [`recipe/`](recipe/) | osm kapitol receptu — příběh, scénář, hlasy, zvuk, vizuál, animace, sestavení, kontrola |
| [`pipeline/`](pipeline/) | funkční generátory a sestavovací skripty |
| [`episodes/`](episodes/) | hotové díly |

## Hotové díly

### ep01 — DO NOT ALIGHT, „Nine Stations"
90 s. Poslední metro nezastavuje. Hlas v rozhlase říká nevystupovat,
otec z dispečinku píše vystoupit. Oba vědí něco, co vědět nemohou.

`episodes/ep01-do-not-alight/`

## Požadavky

```
ffmpeg, ffprobe, rsvg-convert, python3 (Pillow)
fonty: Fira Sans ExtraBold, DejaVu Sans, DejaVu Sans Mono
ElevenLabs (hlasy)
```
