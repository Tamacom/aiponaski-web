// Prijave čitatelja za kartu prijevara: objavljuju se odmah, ali očišćene od osobnih podataka.
import { getStore } from '@netlify/blobs';
import { createHash, randomUUID } from 'node:crypto';

const ZUPANIJE = ['Međimurska','Virovitičko-podravska','Koprivničko-križevačka','Osječko-baranjska','Istarska','Dubrovačko-neretvanska','Sisačko-moslavačka','Brodsko-posavska','Karlovačka','Zadarska','Vukovarsko-srijemska','Splitsko-dalmatinska','Varaždinska','Krapinsko-zagorska','Zagrebačka','Primorsko-goranska','Šibensko-kninska','Ličko-senjska','Bjelovarsko-bilogorska','Grad Zagreb','Inozemstvo'];
const KANALI = ['SMS','Poziv','WhatsApp / Viber','E-pošta','Facebook / oglas','Na vratima'];
const MAX = 500;            // koliko prijava čuvamo
const PO_DANU = 5;          // najviše prijava s iste adrese dnevno

const json = (data, status = 200) => new Response(JSON.stringify(data), {
  status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' }
});

// Uklanja poveznice, e-mail adrese i duge brojeve (telefoni, kartice, kodovi, OIB).
export function ocisti(t) {
  return String(t || '')
    .replace(/\s+/g, ' ').trim()
    .replace(/[\w.+-]+@[\w-]+(\.[\w-]+)+/g, '[e-mail uklonjen]')
    .replace(/\b(https?:\/\/|www\.)\S+/gi, '[poveznica uklonjena]')
    .replace(/\b[a-z0-9-]+\.(com|net|org|hr|info|top|xyz|site|online|shop|link|ly|me|io|co)(\/\S*)?\b/gi, '[poveznica uklonjena]')
    .replace(/\b\d{6,}\b/g, '[broj uklonjen]')
    .replace(/\+?\d[\d\s./-]{5,}\d/g, m => (m.replace(/\D/g, '').length >= 7 ? '[broj uklonjen]' : m))
    .slice(0, 600);
}

const ucitaj = async store => (await store.get('sve', { type: 'json' })) || [];

export default async (req) => {
  const store = getStore({ name: 'prijave', consistency: 'strong' });

  if (req.method === 'GET') {
    const sve = await ucitaj(store);
    return json(sve.map(({ id, datum, zupanija, kanal, vrsta, poruka }) => ({ id, datum, zupanija, kanal, vrsta, poruka })));
  }

  if (req.method === 'POST') {
    let b; try { b = await req.json(); } catch { return json({ error: 'Neispravan zahtjev.' }, 400); }
    if (b.bot) return json({ ok: true });                       // zamka za robote
    if (!b.suglasnost) return json({ error: 'Potrebna je suglasnost za objavu.' }, 400);
    if (!ZUPANIJE.includes(b.zupanija)) return json({ error: 'Odaberite županiju.' }, 400);
    if (!KANALI.includes(b.kanal)) return json({ error: 'Odaberite kako je poruka stigla.' }, 400);
    const poruka = ocisti(b.poruka);
    if (poruka.replace(/\[[^\]]+\]/g, '').trim().length < 10) return json({ error: 'Napišite barem nekoliko riječi o poruci.' }, 400);

    const ip = req.headers.get('x-nf-client-connection-ip') || req.headers.get('x-forwarded-for') || '';
    const dan = new Date().toISOString().slice(0, 10);
    const kljuc = 'limit/' + dan + '/' + createHash('sha256').update(ip + dan).digest('hex').slice(0, 16);
    const n = Number(await store.get(kljuc)) || 0;
    if (n >= PO_DANU) return json({ error: 'Danas ste već poslali dovoljno prijava. Hvala!' }, 429);
    await store.set(kljuc, String(n + 1));

    const p = { id: randomUUID().slice(0, 8), datum: dan, zupanija: b.zupanija, kanal: b.kanal,
                vrsta: ocisti(b.vrsta).slice(0, 80) || 'Ne znam', poruka };
    const sve = await ucitaj(store);
    sve.unshift(p);
    await store.setJSON('sve', sve.slice(0, MAX));
    return json(p, 201);
  }

  if (req.method === 'DELETE') {
    const key = req.headers.get('x-admin-key') || '';
    if (!process.env.ADMIN_KEY || key !== process.env.ADMIN_KEY) return json({ error: 'Pogrešan ključ.' }, 401);
    const id = new URL(req.url).searchParams.get('id');
    const sve = await ucitaj(store);
    await store.setJSON('sve', sve.filter(p => p.id !== id));
    return json({ ok: true });
  }

  return json({ error: 'Metoda nije podržana.' }, 405);
};

export const config = { path: '/api/prijave' };
