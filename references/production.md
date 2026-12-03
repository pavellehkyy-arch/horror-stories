# Produkce

## Vizuální styl
Referenční videa používají **stylizovanou 3D animaci s plochými barvami** — jednoduché postavy, čisté tvary, žádné textury.

Proč to drží:
- Čitelné na malém displeji i v pohybu.
- Levné na opakování — jednou postavený autobus vydrží celou sérii.
- **Nižší realismus snižuje odpor** k napjatému obsahu a zároveň zvyšuje vnímanou autenticitu (vysoký produkční lesk vytváří odstup).
- Konzistentní styl = rozpoznatelnost v gridu.

Paleta: tlumená, dvě dominantní barvy prostředí (zelená sedadla / šedé nebe) + **jedna signální barva** pro napětí, používaná jen na notifikaci a na varovné rekvizity.

## Telefonní UI
Nejdůležitější asset celé série. Vyrob si **jednu šablonu** a používej ji beze změny:

```
┌─────────────────────────────────┐
│ ⚠ UNKNOWN NUMBER        10:14   │   ← signální barva, čas vpravo
├─────────────────────────────────┤
│ RULE ①                          │   ← číslo v kolečku
│ Do NOT give him your phone.     │   ← 1–2 věty, max ~12 slov
│ Say it's dead.                  │
└─────────────────────────────────┘
```
- Notifikace se zobrazuje **přes scénu** (ne jen na displeji v ruce) — divák ji přečte, i když je telefon malý.
- Druhá varianta záběru: **telefon v ruce v detailu**, s viditelným časem. Střídej obě.
- Notifikace drž na obraze **2–2,5 s**. Kratší se nestihne přečíst, delší zabíjí tempo.

## Titulky
- Vypálené, vždy. Video musí fungovat bez zvuku.
- Dialog = krátké fráze v barvě postavy, ne celé věty.
- **Jedna fráze na záběr.** „He's counting us." je lepší než souvětí.
- Bezpečná zóna: střed a horní třetina. Spodek zakrývá UI platformy.
- Klíčové hlášky (ty, které se dají citovat v komentářích) piš výrazněji — ty se stávají memem série.

## Zvuk
Tři vrstvy:
1. **Podkres** — nízký hum motoru / prostoru. Běží celou dobu, drží atmosféru.
2. **Akcenty** — notifikace má vlastní zvuk, vždy stejný. Stane se podpisem série.
3. **Ticho** — nejsilnější nástroj. 1 s před každým pravidlem, 1,5–2 s před finálním obratem.

Žádné lekačky (jump scare). Formát stojí na tísni, ne na úleku — a lekačka divákovi dá uvolnění, které nechceš.

## Rekvizity jako vypravěč
Informace podávej objekty, ne dialogem:
- papír se seznamem („ROUTE 9 / 24 SEATS / 24 KIDS")
- displej s destinací
- účtenka, lístek, formulář
- vysílačka, která neodpovídá

Rekvizita unese víc napětí než věta a dá se na ní zastavit.

## Produkční seznam pro jeden díl
- [ ] 1× šablona notifikace (hotová, neměnná)
- [ ] 5× text pravidla s časem
- [ ] 1× finální rekvizita s volbou
- [ ] 8–12 záběrů prostředí (recyklovatelné napříč díly)
- [ ] 1× zvuk notifikace, 1× podkres
- [ ] seznam titulkových hlášek
