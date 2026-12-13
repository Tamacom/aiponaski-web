// Anketa na karti: "Što mislite: koja prijevara najčešće uspije?"
import { getStore } from '@netlify/blobs';
import { createHash } from 'node:crypto';

const BROJ_ODGOVORA = 6;   // mora odgovarati popisu ANK u index.html
const json = (data, status = 200) => new Response(JSON.stringify(data), {
  status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' }
});

export default async (req) => {
  const store = getStore({ name: 'anketa', consistency: 'strong' });
  const glasovi = (await store.get('glasovi', { type: 'json' })) || Array(BROJ_ODGOVORA).fill(0);

  if (req.method === 'GET') return json({ glasovi });

  if (req.method === 'POST') {
    let b; try { b = await req.json(); } catch { return json({ error: 'Neispravan zahtjev.' }, 400); }
    const i = Number(b.izbor);
    if (!Number.isInteger(i) || i < 0 || i >= BROJ_ODGOVORA) return json({ error: 'Neispravan odgovor.' }, 400);
    // jedan glas s iste adrese
    const ip = req.headers.get('x-nf-client-connection-ip') || req.headers.get('x-forwarded-for') || '';
    const kljuc = 'glas/' + createHash('sha256').update(ip).digest('hex').slice(0, 20);
    if (await store.get(kljuc)) return json({ glasovi });
    await store.set(kljuc, '1');
    glasovi[i] = (glasovi[i] || 0) + 1;
    await store.setJSON('glasovi', glasovi);
    return json({ glasovi });
  }
  return json({ error: 'Metoda nije podržana.' }, 405);
};

export const config = { path: '/api/anketa' };
