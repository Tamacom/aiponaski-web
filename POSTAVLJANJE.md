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
