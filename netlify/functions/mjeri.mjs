// Vlastito brojanje bez kolačića: koje dijelove stranice ljudi otvaraju (#vodic, #knjige …)
// i koji gumb vodi na Gumroad. Ne sprema IP adrese ni ništa o osobi, samo zbroj po danu.
// Brojke vidi samo urednica: aiponaski.com/#uredi, upiše ADMIN_KEY i klikne „Pokaži brojke“.
import { getStore } from '@netlify/blobs';
import { createHash } from 'node:crypto';

const json = (data, status = 200) => new Response(JSON.stringify(data), {
  status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' }
});
const OK = /^[a-z0-9:_-]{1,48}$/;
const MAX_PO_DANU = 300;   // najviše događaja s iste adrese u danu (zaštita od botova)

export default async (req) => {
  const store = getStore({ name: 'mjeri', consistency: 'strong' });

  if (req.method === 'POST') {
    let b; try { b = JSON.parse(await req.text()); } catch { return json({ error: 'Neispravan zahtjev.' }, 400); }
    const vrsta = b.s ? 's' : b.k ? 'k' : '';
    const ime = String(b.s || b.k || '').toLowerCase();
    if (!vrsta || !OK.test(ime)) return json({ error: 'Neispravan zahtjev.' }, 400);
    const ua = req.headers.get('user-agent') || '';
    if (/bot|crawl|spider|preview|headless/i.test(ua)) return json({ ok: true });

    const dan = new Date().toISOString().slice(0, 10);
    const ip = req.headers.get('x-nf-client-connection-ip') || req.headers.get('x-forwarded-for') || '';
    const lk = 'limit/' + dan + '/' + createHash('sha256').update(ip + dan).digest('hex').slice(0, 16);
    const n = Number(await store.get(lk)) || 0;
    if (n >= MAX_PO_DANU) return json({ ok: true });
    await store.set(lk, String(n + 1));

    const d = (await store.get('dan/' + dan, { type: 'json' })) || { s: {}, k: {} };
    d[vrsta][ime] = (d[vrsta][ime] || 0) + 1;
    await store.setJSON('dan/' + dan, d);
    return json({ ok: true });
  }

  if (req.method === 'GET') {
    const key = req.headers.get('x-admin-key') || '';
    if (!process.env.ADMIN_KEY || key !== process.env.ADMIN_KEY) return json({ error: 'Pogrešan ključ.' }, 401);
    const dani = {};
    const { blobs } = await store.list({ prefix: 'dan/' });
    for (const x of blobs.sort((a, b) => a.key < b.key ? 1 : -1).slice(0, 90)) {
      dani[x.key.slice(4)] = await store.get(x.key, { type: 'json' });
    }
    return json({ dani });
  }

  return json({ error: 'Metoda nije podržana.' }, 405);
};

export const config = { path: '/api/mjeri' };
