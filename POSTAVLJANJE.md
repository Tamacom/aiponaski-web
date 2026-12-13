# aiponaski.com – postavljanje

## 1. Netlify
1. Netlify → Add new project → Import an existing project → GitHub → `aiponaski-web` → Deploy.
2. Project configuration → Environment variables → dodaj `ADMIN_KEY` (izmisli dugu lozinku, samo za tebe).
3. Forms → Enable form detection (za prijavu na upozorenja e-poštom). Zatim ponovno pokreni deploy.

## 2. Domena aiponaski.com
1. Netlify → Domain management → Add domain → `aiponaski.com`.
2. U Porkbunu isključi preusmjeravanje (URL forwarding) na Gumroad.
3. U Porkbunu upiši DNS zapise koje Netlify pokaže.

## Karta prijevara
- Prijave čitatelja pojavljuju se odmah. Brojevi, poveznice i e-mail adrese uklanjaju se automatski.
- Brisanje: otvori aiponaski.com/#uredi, upiši ADMIN_KEY i klikni Obriši.
- Upozorenja policije i dalje se dodaju ručno u `content/prijave.json`.

## Nakon 6. siječnja
U `index.html` u retku `const GUMROAD=` makni `/BOZIC` s kraja poveznice.

## Što mijenjaš sama (bez diranja koda)
- `content/traka.json` – pokretna traka: dobre vijesti, odlomci iz knjige, savjeti (polje `tip`: dobro / knjiga / savjet).
- `content/upozorenja.json` – upozorenja; polje `primjer` je izmišljena poruka koja se prikaže na mobitelu.
- `content/rjecnik.json` – rječnik pojmova.
- `content/preporuke.json` – preporuke; partnersku poveznicu upiši u polje `aff` (gumb tada dobije oznaku „Partnerska poveznica“).
- `content/bilten.json` – arhiva biltena Tjedno po naški (broj, datum, naslov, uvod, dijelovi).
- Video serija: u `index.html` u popis `VIDEA` upiši YouTube ID uz epizodu.

## Novi dijelovi na serveru
- `/api/isto` – brojač „I meni je stiglo“ na karti.
- `/api/anketa` – anketa „Koja prijevara najčešće uspije?“ (6 odgovora; ako mijenjaš popis ANK u index.html, promijeni i BROJ_ODGOVORA u anketa.mjs).
