/*
  KanjiPlus deck share worker (Cloudflare Workers + one KV namespace)

  It does one small job: it keeps a mnemonic deck code (the long "KP1.…" text the site
  makes) under a short code such as 7KQ4-M2XB, so people can post that in the forum
  instead of a very long link.

    POST /decks        body {"code":"KP1.…"}   ->  {"id":"7KQ4M2XB"}
    GET  /decks/{id}                           ->  {"code":"KP1.…"}

  The worker never reads or understands the deck. It only checks that the text looks like a
  KanjiPlus deck code and is not too big. Nothing about the person is stored: the visitor's
  address is only hashed and kept for one hour so one person cannot upload endlessly.

  Bindings (set in the Cloudflare dashboard, on the worker's Settings page):
    DECKS            KV namespace (required)
    ALLOWED_ORIGINS  comma-separated list of sites allowed to call this worker
                     (default https://dadagames.github.io)
    HOURLY_LIMIT     new decks per visitor per hour (default 20)
*/

const ID_ALPHABET = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'; // 31 characters, no I L O 0 1
const ID_LEN = 8;
const CODE_RE = /^KP[01]\.[A-Za-z0-9_-]+$/;
const MAX_CODE = 1200000;            // characters, roughly 900 kB of compressed deck
const TTL = 60 * 60 * 24 * 730;      // a deck is kept for two years from its last upload
const DEFAULT_ORIGINS = ['https://dadagames.github.io'];
const DEV_ORIGIN = /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/;

const enc = new TextEncoder();

async function sha256(text) {
  return new Uint8Array(await crypto.subtle.digest('SHA-256', enc.encode(text)));
}
const toHex = bytes => Array.from(bytes, b => b.toString(16).padStart(2, '0')).join('');

// The same code always gets the same id, so uploading it twice does not store it twice.
// If two different codes ever land on the same id, the next attempt uses a different salt.
async function idFor(code, attempt) {
  const h = await sha256(attempt ? code + '#' + attempt : code);
  let id = '';
  for (let i = 0; id.length < ID_LEN && i < h.length; i++) {
    if (h[i] < 248) id += ID_ALPHABET[h[i] % ID_ALPHABET.length]; // 248 = 8 * 31: no bias
  }
  while (id.length < ID_LEN) id += ID_ALPHABET[0];
  return id;
}

function allowedOrigins(env) {
  const raw = env && env.ALLOWED_ORIGINS;
  return raw ? String(raw).split(',').map(s => s.trim()).filter(Boolean) : DEFAULT_ORIGINS;
}
function originOk(origin, env) {
  return allowedOrigins(env).includes(origin) || DEV_ORIGIN.test(origin);
}

function reply(status, body, origin, env, extra) {
  const h = new Headers({ 'Content-Type': 'application/json; charset=utf-8', 'X-Content-Type-Options': 'nosniff' });
  if (origin && originOk(origin, env)) {
    h.set('Access-Control-Allow-Origin', origin);
    h.set('Vary', 'Origin');
  }
  if (extra) for (const k in extra) h.set(k, extra[k]);
  return new Response(JSON.stringify(body), { status, headers: h });
}

async function handleUpload(request, env, origin) {
  const declared = parseInt(request.headers.get('Content-Length') || '0', 10);
  if (declared > MAX_CODE + 200) return reply(413, { error: 'That deck is too big to share by short code. Use the long link or the file instead.' }, origin, env);
  const text = await request.text();
  if (text.length > MAX_CODE + 200) return reply(413, { error: 'That deck is too big to share by short code. Use the long link or the file instead.' }, origin, env);
  let body;
  try { body = JSON.parse(text); } catch (e) { return reply(400, { error: 'The request was not valid JSON.' }, origin, env); }
  const code = body && body.code;
  if (typeof code !== 'string' || !CODE_RE.test(code)) return reply(400, { error: 'That is not a KanjiPlus deck code.' }, origin, env);
  if (code.length > MAX_CODE) return reply(413, { error: 'That deck is too big to share by short code. Use the long link or the file instead.' }, origin, env);

  // Same code again: hand back the id it already has (and keep it alive for longer).
  let free = null;
  for (let attempt = 0; attempt < 6; attempt++) {
    const id = await idFor(code, attempt);
    const existing = await env.DECKS.get('d:' + id);
    if (existing === code) {
      await env.DECKS.put('d:' + id, code, { expirationTtl: TTL });
      return reply(200, { id }, origin, env, { 'Cache-Control': 'no-store' });
    }
    if (existing === null && free === null) free = id;
    if (existing === null) break;
  }
  if (free === null) return reply(503, { error: 'The share server could not make a free short code. Please try again.' }, origin, env);

  // One visitor can only add so many new decks per hour.
  const limit = Math.max(1, parseInt(env.HOURLY_LIMIT || '20', 10) || 20);
  const ip = request.headers.get('CF-Connecting-IP') || request.headers.get('X-Forwarded-For') || 'unknown';
  const who = toHex((await sha256('kanjiplus|' + ip)).slice(0, 8));
  const hour = Math.floor(Date.now() / 3600000);
  const rkey = 'r:' + who + ':' + hour;
  const used = parseInt((await env.DECKS.get(rkey)) || '0', 10) || 0;
  if (used >= limit) {
    return reply(429, { error: 'You have shared a lot of decks in the last hour. Please try again later.' }, origin, env, { 'Retry-After': '3600', 'Cache-Control': 'no-store' });
  }
  await env.DECKS.put(rkey, String(used + 1), { expirationTtl: 4000 });
  await env.DECKS.put('d:' + free, code, { expirationTtl: TTL });
  return reply(201, { id: free }, origin, env, { 'Cache-Control': 'no-store' });
}

async function handleFetch(idRaw, env, origin) {
  const id = String(idRaw || '').replace(/[-\s]/g, '').toUpperCase();
  if (!/^[A-Z0-9]{8}$/.test(id)) return reply(400, { error: 'A short code has 8 letters and numbers, like 7KQ4-M2XB.' }, origin, env);
  const code = await env.DECKS.get('d:' + id);
  if (code === null) return reply(404, { error: 'No deck was found under that short code.' }, origin, env, { 'Cache-Control': 'no-store' });
  return reply(200, { code }, origin, env, { 'Cache-Control': 'public, max-age=300' });
}

export default {
  async fetch(request, env) {
    const origin = request.headers.get('Origin') || '';
    try {
      const url = new URL(request.url);
      const path = url.pathname.replace(/\/+$/, '') || '/';
      if (request.method === 'OPTIONS') {
        if (origin && !originOk(origin, env)) return new Response(null, { status: 403 });
        const h = new Headers({ 'Access-Control-Allow-Methods': 'GET, POST, OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type', 'Access-Control-Max-Age': '86400', 'Vary': 'Origin' });
        if (origin) h.set('Access-Control-Allow-Origin', origin);
        return new Response(null, { status: 204, headers: h });
      }
      if (path === '/') return reply(200, { ok: true, service: 'kanjiplus-share' }, origin, env);
      if (path === '/decks' && request.method === 'POST') {
        if (origin && !originOk(origin, env)) return reply(403, { error: 'This site is not allowed to use the share server.' }, '', env);
        return await handleUpload(request, env, origin);
      }
      const m = /^\/decks\/([^/]+)$/.exec(path);
      if (m && request.method === 'GET') {
        let id = m[1];
        try { id = decodeURIComponent(id); } catch (e) {}
        return await handleFetch(id, env, origin);
      }
      if (path === '/decks' || m) return reply(405, { error: 'That method is not allowed here.' }, origin, env, { Allow: 'GET, POST, OPTIONS' });
      return reply(404, { error: 'Not found.' }, origin, env);
    } catch (e) {
      return reply(500, { error: 'The share server had a problem. Please try again later.' }, origin, env);
    }
  },
};
