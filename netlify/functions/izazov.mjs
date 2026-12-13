// Obiteljski izazov: grupa za kviz Klik ili trik? koju obitelj dijeli na WhatsAppu
// GET  /api/izazov?kod=abc123          -> { kod, ime, lista:[{igrac, ok, n, t}] }
// POST /api/izazov {akcija:'nova', ime} -> nova grupa
// POST /api/izazov {akcija:'rezultat', kod, igrac, ok, n} -> upiše (najbolji) rezultat igrača
import { getStore } from '@netlify/blobs';
import { randomBytes, createHash } from 'node:crypto';

const MAX_IGRACA = 60;
// Najviše toliko radnji na sat s iste internetske adrese (obitelj to nikad ne dosegne)
const LIMIT = { nova: 10, rezultat: 30 };
async function preko(store, req, akcija) {
  const ip = req.headers.get('x-nf-client-connection-ip') || req.headers.get('x-forwarded-for') || 'nepoznato';
  const sat = Math.floor(Date.now() / 3600000);
  const k = `rl/${akcija}/${sat}/` + createHash('sha256').update(ip).digest('hex').slice(0, 20);
  const n = Number(await store.get(k)) || 0;
  if (n >= LIMIT[akcija]) return true;
  await store.set(k, String(n + 1));
  return false;
}
const previse = () => json({ error: 'Previše pokušaja. Pokušajte ponovo za sat vremena.' }, 429);
const json = (data, status = 200) => new Response(JSON.stringify(data), {
  status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' }
});
const cisti = (s, max) => String(s || '').replace(/[<>]/g, '').replace(/\s+/g, ' ').trim().slice(0, max);
const noviKod = () => {
  const a = 'abcdefghjkmnpqrstuvwxyz23456789'; const b = randomBytes(7);
  return Array.from(b, x => a[x % a.length]).join('');
};

export default async (req) => {
  const store = getStore({ name: 'izazov', consistency: 'strong' });
  const url = new URL(req.url);

  if (req.method === 'GET') {
    const kod = cisti(url.searchParams.get('kod'), 12);
    const g = kod && await store.get('g/' + kod, { type: 'json' });
    return g ? json(g) : json({ error: 'Grupa ne postoji.' }, 404);
  }

  if (req.method === 'POST') {
    let b; try { b = await req.json(); } catch { return json({ error: 'Neispravan zahtjev.' }, 400); }

    if (b.akcija === 'nova') {
      if (await preko(store, req, 'nova')) return previse();
      const ime = cisti(b.ime, 40);
      if (ime.length < 2) return json({ error: 'Upišite ime grupe.' }, 400);
      let kod; do { kod = noviKod(); } while (await store.get('g/' + kod));
      const g = { kod, ime, lista: [], nastala: new Date().toISOString() };
      await store.setJSON('g/' + kod, g);
      return json(g);
    }

    if (b.akcija === 'rezultat') {
      const kod = cisti(b.kod, 12), igrac = cisti(b.igrac, 24);
      const n = Number(b.n), ok = Number(b.ok);
      if (!igrac) return json({ error: 'Upišite svoje ime.' }, 400);
      if (!Number.isInteger(n) || n < 1 || n > 40 || !Number.isInteger(ok) || ok < 0 || ok > n) return json({ error: 'Neispravan rezultat.' }, 400);
      if (await preko(store, req, 'rezultat')) return previse();
      const g = await store.get('g/' + kod, { type: 'json' });
      if (!g) return json({ error: 'Grupa ne postoji.' }, 404);
      const k = igrac.toLowerCase();
      const i = g.lista.findIndex(x => x.igrac.toLowerCase() === k);
      if (i >= 0) { if (ok / n >= g.lista[i].ok / g.lista[i].n) g.lista[i] = { igrac, ok, n, t: Date.now() }; }
      else { if (g.lista.length >= MAX_IGRACA) return json({ error: 'Grupa je puna.' }, 400); g.lista.push({ igrac, ok, n, t: Date.now() }); }
      await store.setJSON('g/' + kod, g);
      return json(g);
    }
    return json({ error: 'Nepoznata radnja.' }, 400);
  }
  return json({ error: 'Metoda nije podržana.' }, 405);
};

export const config = { path: '/api/izazov' };
