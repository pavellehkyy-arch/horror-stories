# 2. Scénář a titulky

## Struktura (~90 s)

| Část | Podíl | Obsah |
|---|---|---|
| Hook | 0–8 s | paradox ve dvou větách: špatná věc je dobrá |
| Setup | 8–20 s | čas, místo, proč jsi sám, **zasazená bomba** |
| První nepatřičnost | 20–38 s | autorita se chová špatně |
| Senzorika | 38–42 s | jeden detail proti očekávání |
| Kontakt | 42–55 s | druhý zdroj se ozve |
| Protitah | 55–62 s | první zdroj odpoví, prozradí nemožnou znalost |
| Důkazy | 62–78 s | druhá nemožná znalost, obrat |
| Návrat bomby | 78–84 s | nemožné účetnictví |
| Klimax | 84–88 s | prostor se otevře, antagonista |
| Volba | 88–95 s | dvě možnosti + otázka |

## Hook

Dvě tvrzení, která si odporují, spojená do jedné věty.

> „Představ si, že metro nezastaví na žádné stanici — a je to jediná věc,
> co tě drží naživu."

Mozek musí dojet do konce, aby to srovnal. To je ta retence.

**Nefunguje:** hrozba bez paradoxu („v metru je něco divného"),
prozrazení zápletky, otázka bez obsahu.

## Titulky

- **Max 3 slova na blok.** Nikdy osamocené slovo na konci.
- Rozdělení: `k = ceil(počet_slov / 3)`, pak rovnoměrně s rozpuštěným
  zbytkem. Pro 5 slov → 3+2. Pro 7 → 3+2+2. Nikdy 3+3+1.
- **Předstih 0,15 s** před hlasem. Bez něj titulky viditelně kulhají.
- Žádné mezery mezi bloky — další blok začíná tam, kde předchozí končí.
- Velikost se dopočítá tak, aby se blok vešel do 940 px z 1080.
- Pozice `y = 0.735 × výška`. Níž ji na Instagramu překryje popisek.
- Černý obrys 8 px + stín 8 px dolů. Bez toho se bílá ztratí na světlém záběru.

### Jedna žlutá

V celém videu smí být **jedno** zvýrazněné slovo, a to v hooku. V ep01 je
to „STOP" v `DOESN'T STOP`. Technicky: blok se vykreslí jako dva `drawtext`
vedle sebe, šířky se změří v Pillow a dopočítá se `x`, aby zůstal
vycentrovaný. Viz `emit()` v `pipeline/build.py`.

## Hlášení / cizí hlas

Repliky druhého hlasu se sázejí **v uvozovkách a jinou barvou**
(`#CFEEE6`), aby divák poznal, že to není vypravěč.

## Volba

> Když zůstaneš, věříš *[jedné nemožné znalosti]*.
> Když vystoupíš, věříš *[druhé nemožné znalosti]*.
> Tak komu věříš?

Obě možnosti musí po obratu vypadat podezřele. Když je jedna zjevně
správná, komentáře se nerozjedou.
