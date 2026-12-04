# 3. Hlasy (ElevenLabs)

## Obsazení

Dva hlasy, výrazně odlišné.

| Role | Charakter | Použité v ep01 |
|---|---|---|
| Vypravěč | americký, tlumený, nehraje přes příběh | Brady J — Gripping Suspense Voice, `kmjgtnoB3DMXA9wZpudu` |
| Rozhlas / hlášení | zralý, formální, bez emoce | Alexander Black — Professional Narrator, `20BLHNU68Kmgsrc8Ixqj` |

Hlasy hledej přes `creative_list_voices` — ID z paměti nepoužívej, mění se.
Hledej „narration suspense", gender male, jazyk en. **Nehledej hlubokou
dokumentární basu** — formát potřebuje blízký, skoro šeptaný hlas.

## Postup

1. `creative_create_flow` — jeden flow pro celý díl.
2. `creative_generate_speech` s `estimate_only: true` — odhad ceny.
   Narace ~1200 znaků ≈ 2300 kreditů ≈ 23 ¢ za dvě verze.
3. Tentýž call bez `estimate_only`. **Nikdy nevolej podruhé jako retry** —
   účtuje se další generování.
4. Uživatel si vybere take ve widgetu a pošle mp3.

Model: `eleven_v4` kvůli inline tagům.

## Narace jako jeden souvislý take

Negeneruj 43 klipů. Jeden souvislý take drží tempo a pauzy mezi větami
pak slouží jako střihové body (viz `04-audio.md`).

Tagy používej střídmě:

```
[quiet, close to the mic] Imagine the metro doesn't stop. ...
[slowly] So how is he seeing you?
[whispering] So who do you trust?
```

## Hlášení

Obě hlášení v jednom souboru, oddělená `[long pause]`. Rozsekají se pak
podle detekce ticha.

```
[flat, formal public address announcement, no emotion] Do not alight.
[pause] No one is alighting tonight.

[long pause]

[flat, formal, slightly slower] Remain seated. [pause] Remain seated, Mister Marek.
```

## Pozor

- Narace **neobsahuje místo pro hlášení**. Vypravěč mluví plynule.
  Mezeru musíš do zvukové osy vložit sám — viz `04-audio.md`.
- Pro cizí jméno v hlášení piš `Mister`, ne `Mr.` — jinak to model
  přečte jako „em ar".
