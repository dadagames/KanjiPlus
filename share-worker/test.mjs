// Run with:  node --test test.mjs   (Node 18 or newer, no packages needed)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import worker from './worker.js';

class MockKV {
  constructor() { this.m = new Map(); this.puts = []; this.hook = null; }
  async get(k) { if (this.hook) { const v = this.hook(k); if (v !== undefined) return v; } return this.m.has(k) ? this.m.get(k) : null; }
  async put(k, v, opts) { this.m.set(k, v); this.puts.push([k, opts]); }
}
const GOOD = 'KP1.' + 'abcDEF012_-'.repeat(20);
const mkEnv = extra => Object.assign({ DECKS: new MockKV(), ALLOWED_ORIGINS: 'https://dadagames.github.io' }, extra || {});
const call = (env, method, path, { body, origin, ip, headers, raw } = {}) => {
  const h = new Headers(headers || {});
  if (origin) h.set('Origin', origin);
  if (ip) h.set('CF-Connecting-IP', ip);
  if (body !== undefined && !raw) h.set('Content-Type', 'application/json');
  return worker.fetch(new Request('https://share.example' + path, { method, headers: h, body: body === undefined ? undefined : (raw ? body : JSON.stringify(body)) }), env);
};
const json = async r => JSON.parse(await r.text());
const SITE = 'https://dadagames.github.io';

test('health check', async () => {
  const r = await call(mkEnv(), 'GET', '/');
  assert.equal(r.status, 200);
  assert.deepEqual(await json(r), { ok: true, service: 'kanjiplus-share' });
});

test('upload then download gives the same code back', async () => {
  const env = mkEnv();
  const up = await call(env, 'POST', '/decks', { body: { code: GOOD }, origin: SITE, ip: '1.1.1.1' });
  assert.equal(up.status, 201);
  const { id } = await json(up);
  assert.match(id, /^[ABCDEFGHJKMNPQRSTUVWXYZ23456789]{8}$/);
  assert.equal(up.headers.get('Access-Control-Allow-Origin'), SITE);
  assert.equal(up.headers.get('Vary'), 'Origin');
  const down = await call(env, 'GET', '/decks/' + id, { origin: SITE });
  assert.equal(down.status, 200);
  assert.deepEqual(await json(down), { code: GOOD });
  assert.match(down.headers.get('Cache-Control'), /max-age=300/);
});

test('the deck is stored with an expiry of two years', async () => {
  const env = mkEnv();
  await call(env, 'POST', '/decks', { body: { code: GOOD }, ip: '2.2.2.2' });
  const deckPut = env.DECKS.puts.find(p => p[0].startsWith('d:'));
  assert.equal(deckPut[1].expirationTtl, 60 * 60 * 24 * 730);
  const ratePut = env.DECKS.puts.find(p => p[0].startsWith('r:'));
  assert.ok(ratePut[1].expirationTtl >= 3600);
});

test('uploading the same code twice returns the same id and stores one deck', async () => {
  const env = mkEnv();
  const a = await json(await call(env, 'POST', '/decks', { body: { code: GOOD }, ip: '3.3.3.3' }));
  const r2 = await call(env, 'POST', '/decks', { body: { code: GOOD }, ip: '3.3.3.3' });
  assert.equal(r2.status, 200);
  assert.equal((await json(r2)).id, a.id);
  assert.equal([...env.DECKS.m.keys()].filter(k => k.startsWith('d:')).length, 1);
});

test('short codes are accepted with a dash, spaces and lower case', async () => {
  const env = mkEnv();
  const { id } = await json(await call(env, 'POST', '/decks', { body: { code: GOOD }, ip: '4.4.4.4' }));
  for (const form of [id.toLowerCase(), id.slice(0, 4) + '-' + id.slice(4), id.slice(0, 4) + '%20' + id.slice(4)]) {
    const r = await call(env, 'GET', '/decks/' + form);
    assert.equal(r.status, 200, form);
    assert.equal((await json(r)).code, GOOD);
  }
});

test('things that are not deck codes are refused', async () => {
  const env = mkEnv();
  for (const body of [{}, { code: 5 }, { code: '' }, { code: 'KP2.abc' }, { code: 'XX1.abc' }, { code: 'KP1.' }, { code: 'KP1.abc def' }, { code: 'KP1.abc<script>' }, { code: ['KP1.abc'] }, null]) {
    const r = await call(env, 'POST', '/decks', { body, ip: '5.5.5.5' });
    assert.equal(r.status, 400, JSON.stringify(body));
    assert.ok((await json(r)).error);
  }
  const bad = await call(env, 'POST', '/decks', { body: '{nope', raw: true, ip: '5.5.5.5' });
  assert.equal(bad.status, 400);
  assert.equal([...env.DECKS.m.keys()].length, 0);
});

test('a deck that is too big is refused with 413', async () => {
  const env = mkEnv();
  const huge = 'KP1.' + 'a'.repeat(1200001);
  const r = await call(env, 'POST', '/decks', { body: { code: huge }, ip: '6.6.6.6' });
  assert.equal(r.status, 413);
  assert.equal(env.DECKS.m.size, 0);
  const edge = 'KP1.' + 'a'.repeat(1199990);
  assert.equal((await call(env, 'POST', '/decks', { body: { code: edge }, ip: '6.6.6.6' })).status, 201);
});

test('unknown and malformed short codes', async () => {
  const env = mkEnv();
  assert.equal((await call(env, 'GET', '/decks/ABCDEFGH')).status, 404);
  assert.equal((await call(env, 'GET', '/decks/short')).status, 400);
  assert.equal((await call(env, 'GET', '/decks/' + 'A'.repeat(40))).status, 400);
  assert.equal((await call(env, 'GET', '/decks/%E0%A4%A')).status, 400);
  assert.equal((await call(env, 'GET', '/nothing')).status, 404);
  assert.equal((await call(env, 'DELETE', '/decks/ABCDEFGH')).status, 405);
  assert.equal((await call(env, 'GET', '/decks')).status, 405);
  assert.equal((await call(env, 'PUT', '/decks', { body: {} })).status, 405);
});

test('only the allowed sites may use it from a browser', async () => {
  const env = mkEnv();
  const bad = await call(env, 'POST', '/decks', { body: { code: GOOD }, origin: 'https://evil.example', ip: '7.7.7.7' });
  assert.equal(bad.status, 403);
  assert.equal(bad.headers.get('Access-Control-Allow-Origin'), null);
  assert.equal(env.DECKS.m.size, 0);
  const dev = await call(env, 'POST', '/decks', { body: { code: GOOD }, origin: 'http://localhost:8765', ip: '7.7.7.7' });
  assert.equal(dev.status, 201);
  assert.equal(dev.headers.get('Access-Control-Allow-Origin'), 'http://localhost:8765');
  const other = await call(env, 'GET', '/decks/ABCDEFGH', { origin: 'https://evil.example' });
  assert.equal(other.headers.get('Access-Control-Allow-Origin'), null);
  const custom = mkEnv({ ALLOWED_ORIGINS: 'https://a.example, https://b.example' });
  assert.equal((await call(custom, 'POST', '/decks', { body: { code: GOOD }, origin: 'https://b.example', ip: '8.8.8.8' })).status, 201);
  assert.equal((await call(custom, 'POST', '/decks', { body: { code: GOOD + 'x' }, origin: SITE, ip: '8.8.8.8' })).status, 403);
});

test('browser preflight requests', async () => {
  const env = mkEnv();
  const ok = await call(env, 'OPTIONS', '/decks', { origin: SITE });
  assert.equal(ok.status, 204);
  assert.equal(ok.headers.get('Access-Control-Allow-Origin'), SITE);
  assert.match(ok.headers.get('Access-Control-Allow-Methods'), /POST/);
  assert.match(ok.headers.get('Access-Control-Allow-Headers'), /Content-Type/);
  assert.equal((await call(env, 'OPTIONS', '/decks', { origin: 'https://evil.example' })).status, 403);
});

test('one visitor can only add so many new decks per hour', async () => {
  const env = mkEnv({ HOURLY_LIMIT: '3' });
  for (let i = 0; i < 3; i++) assert.equal((await call(env, 'POST', '/decks', { body: { code: GOOD + i }, ip: '9.9.9.9' })).status, 201);
  const blocked = await call(env, 'POST', '/decks', { body: { code: GOOD + 'x' }, ip: '9.9.9.9' });
  assert.equal(blocked.status, 429);
  assert.equal(blocked.headers.get('Retry-After'), '3600');
  assert.equal((await call(env, 'POST', '/decks', { body: { code: GOOD + 'x' }, ip: '9.9.9.10' })).status, 201);
  // re-sharing something that is already there never counts against the limit
  assert.equal((await call(env, 'POST', '/decks', { body: { code: GOOD + '0' }, ip: '9.9.9.9' })).status, 200);
  // the visitor's address is not stored as text
  assert.ok(![...env.DECKS.m.keys()].some(k => k.includes('9.9.9.9')));
});

test('ids always use the safe alphabet and are all different', async () => {
  const env = mkEnv({ HOURLY_LIMIT: '100000' });
  const ids = new Set();
  for (let i = 0; i < 400; i++) {
    const r = await call(env, 'POST', '/decks', { body: { code: 'KP1.' + i + '_' + 'z'.repeat(i % 7) }, ip: '10.0.0.1' });
    assert.equal(r.status, 201);
    ids.add((await json(r)).id);
  }
  assert.equal(ids.size, 400);
  for (const id of ids) assert.match(id, /^[ABCDEFGHJKMNPQRSTUVWXYZ23456789]{8}$/);
});

test('if two different decks land on the same id the second gets another one', async () => {
  const env = mkEnv();
  const first = await json(await call(env, 'POST', '/decks', { body: { code: GOOD }, ip: '11.0.0.1' }));
  // pretend some other deck already sits where GOOD2 would go: make GOOD2's first id taken
  const GOOD2 = GOOD + 'b';
  const probe = mkEnv();
  const wanted = (await json(await call(probe, 'POST', '/decks', { body: { code: GOOD2 }, ip: '11.0.0.2' }))).id;
  env.DECKS.m.set('d:' + wanted, 'KP1.someone-elses-deck');
  const second = await call(env, 'POST', '/decks', { body: { code: GOOD2 }, ip: '11.0.0.2' });
  assert.equal(second.status, 201);
  const id2 = (await json(second)).id;
  assert.notEqual(id2, wanted);
  assert.notEqual(id2, first.id);
  assert.equal((await json(await call(env, 'GET', '/decks/' + id2))).code, GOOD2);
  assert.equal(env.DECKS.m.get('d:' + wanted), 'KP1.someone-elses-deck');
});

test('when every candidate id is taken it says so instead of overwriting', async () => {
  const env = mkEnv();
  env.DECKS.hook = k => (k.startsWith('d:') ? 'KP1.other' : undefined);
  const r = await call(env, 'POST', '/decks', { body: { code: GOOD }, ip: '12.0.0.1' });
  assert.equal(r.status, 503);
  assert.equal(env.DECKS.puts.length, 0);
});

test('a broken storage answer gives a calm 500', async () => {
  const env = mkEnv();
  env.DECKS.get = async () => { throw new Error('boom'); };
  const r = await call(env, 'GET', '/decks/ABCDEFGH', { origin: SITE });
  assert.equal(r.status, 500);
  assert.match((await json(r)).error, /try again/i);
  assert.equal(r.headers.get('Access-Control-Allow-Origin'), SITE);
});

test('the answer to the site is plain JSON with the right headers', async () => {
  const env = mkEnv();
  const r = await call(env, 'POST', '/decks', { body: { code: GOOD }, origin: SITE, ip: '13.0.0.1' });
  assert.match(r.headers.get('Content-Type'), /application\/json/);
  assert.equal(r.headers.get('X-Content-Type-Options'), 'nosniff');
  assert.equal(r.headers.get('Cache-Control'), 'no-store');
});
