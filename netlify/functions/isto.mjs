// "I meni je stiglo": broji koliko je ljudi dobilo istu prijevaru s karte.
import { getStore } from '@netlify/blobs';
import { createHash } from 'node:crypto';

const json = (data, status = 200) => new Response(JSON.stringify(data), {
  status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' }
});

export default async (req) => {
  const store = getStore({ name: 'isto', consistency: 'strong' });
  const sve = (await store.get('brojevi', { type: 'json' })) || {};

  if (req.method === 'GET') return json(sve);

  if (req.method === 'POST') {
    let b; try { b = await req.json(); } catch { return json({ error: 'Neispravan zahtjev.' }, 400); }
    const id = String(b.id || '');
    if (!/^[a-z0-9-]{3,20}$/i.test(id)) return json({ error: 'Neispravna oznaka.' }, 400);
    // ista osoba može kliknuti jednom po prijavi
    const ip = req.headers.get('x-nf-client-connection-ip') || req.headers.get('x-forwarded-for') || '';
    const kljuc = 'klik/' + createHash('sha256').update(ip + '|' + id).digest('hex').slice(0, 20);
    if (await store.get(kljuc)) return json(sve);
    await store.set(kljuc, '1');
    if (Object.keys(sve).length > 2000 && !sve[id]) return json(sve);
    sve[id] = (sve[id] || 0) + 1;
    await store.setJSON('brojevi', sve);
    return json(sve);
  }
  return json({ error: 'Metoda nije podržana.' }, 405);
};

export const config = { path: '/api/isto' };
