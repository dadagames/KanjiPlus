/*
  KanjiPlus contact worker (Cloudflare Workers, no storage needed)

  It does one small job: it takes a message typed into the Contact form on the Help page and
  emails it to the person who runs the site, so the site never has to show that email address.
  The address only exists here, as a secret setting on the worker.

    POST /   body {"topic":"bug","message":"…","reply":"a@b.c","details":"…","hp":""}
             ->  {"ok":true}  or  {"ok":false,"error":"…"}
    GET  /   ->  {"ok":true,"configured":true}   (a quick way to check the worker is set up)

  Emails are sent with Resend (resend.com). Its free plan allows 100 emails a day and 3,000 a month,
  and without a verified domain it can send to the address the Resend account was created with.
  That is exactly what is needed here, so no domain of your own is required.

  Setting it up (about ten minutes):
    1. Create a free account at resend.com using the email address that should receive the messages.
       Open API Keys, create a key with "Sending access", and copy it.
    2. In the Cloudflare dashboard open Workers & Pages, create a Worker, open its code editor,
       replace everything with this file and deploy.
    3. On the worker's Settings page, under Variables and Secrets, add two entries of type Secret:
         RESEND_API_KEY   the key from step 1
         TO_EMAIL         the same email address you used for the Resend account
       Redeploy if the dashboard asks you to.
    4. Open the worker's address in a browser. It should show {"ok":true,"configured":true}.
       Put that address between the quotes of window.KANJI_CONTACT_URL in index.html.

  Optional settings (also in the dashboard):
    ALLOWED_ORIGINS  comma-separated list of sites allowed to call this worker
                     (default https://dadagames.github.io)

  What it checks: the message must come from an allowed site, be valid JSON of a sensible size,
  contain a message of 3 to 1,000 characters, and leave the hidden "hp" field empty (real people
  never see that field; simple spam bots fill it in). Nothing is stored. The visitor's reply address
  is only used as the Reply-To of the email, and only when they chose to type one.
*/

const DEFAULT_ORIGINS = ['https://dadagames.github.io'];
const TOPICS = {
  bug: 'Something is not working',
  idea: 'An idea or request',
  mistake: 'A mistake in a lesson, word or translation',
  question: 'A question',
  other: 'Something else',
};
const MAX_BODY = 8000;      // bytes of request
const MAX_MESSAGE = 1000;   // characters
const MAX_DETAILS = 700;
const MAX_REPLY = 120;
const EMAIL_RE = /^[^\s@<>"',;]+@[^\s@<>"',;]+\.[^\s@<>"',;]+$/;

function allowedOrigins(env) {
  const raw = env && env.ALLOWED_ORIGINS;
  return raw ? String(raw).split(',').map(s => s.trim()).filter(Boolean) : DEFAULT_ORIGINS;
}

function reply(status, body, origin, env) {
  const h = new Headers({
    'Content-Type': 'application/json; charset=utf-8',
    'X-Content-Type-Options': 'nosniff',
    'Cache-Control': 'no-store',
  });
  if (origin && allowedOrigins(env).includes(origin)) {
    h.set('Access-Control-Allow-Origin', origin);
    h.set('Vary', 'Origin');
  }
  return new Response(JSON.stringify(body), { status, headers: h });
}

// Keeps line breaks, drops other control characters, and cuts to a length.
function clean(value, max) {
  if (typeof value !== 'string') return '';
  return value
    .replace(/\r\n?/g, '\n')
    .replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F\u202A-\u202E\u2066-\u2069]/g, '')
    .trim()
    .slice(0, max);
}

export default {
  async fetch(request, env) {
    const origin = request.headers.get('Origin') || '';

    if (request.method === 'OPTIONS') {
      const h = new Headers({
        'Access-Control-Allow-Methods': 'POST, GET, OPTIONS',
        'Access-Control-Allow-Headers': 'Content-Type',
        'Access-Control-Max-Age': '86400',
      });
      if (origin && allowedOrigins(env).includes(origin)) {
        h.set('Access-Control-Allow-Origin', origin);
        h.set('Vary', 'Origin');
      }
      return new Response(null, { status: 204, headers: h });
    }

    if (request.method === 'GET') {
      return reply(200, { ok: true, configured: !!(env && env.RESEND_API_KEY && env.TO_EMAIL) }, origin, env);
    }
    if (request.method !== 'POST') return reply(405, { ok: false, error: 'POST only' }, origin, env);

    if (!allowedOrigins(env).includes(origin)) return reply(403, { ok: false, error: 'Not allowed' }, origin, env);
    if (!env || !env.RESEND_API_KEY || !env.TO_EMAIL) {
      return reply(500, { ok: false, error: 'The contact form is not set up yet' }, origin, env);
    }

    const declared = Number(request.headers.get('Content-Length') || 0);
    if (declared > MAX_BODY) return reply(413, { ok: false, error: 'Too big' }, origin, env);
    let text;
    try { text = await request.text(); } catch (e) { return reply(400, { ok: false, error: 'Bad request' }, origin, env); }
    if (text.length > MAX_BODY) return reply(413, { ok: false, error: 'Too big' }, origin, env);
    let data;
    try { data = JSON.parse(text); } catch (e) { return reply(400, { ok: false, error: 'Bad request' }, origin, env); }
    if (!data || typeof data !== 'object' || Array.isArray(data)) return reply(400, { ok: false, error: 'Bad request' }, origin, env);

    // A field real visitors never see. If it has anything in it, say thanks and send nothing.
    if (typeof data.hp === 'string' && data.hp.trim() !== '') return reply(200, { ok: true }, origin, env);

    const message = clean(data.message, MAX_MESSAGE);
    if (message.length < 3) return reply(400, { ok: false, error: 'Please write a message' }, origin, env);
    const topicKey = Object.prototype.hasOwnProperty.call(TOPICS, data.topic) ? data.topic : 'other';
    let replyTo = clean(data.reply, MAX_REPLY).replace(/\s+/g, '');
    if (!EMAIL_RE.test(replyTo)) replyTo = '';
    const details = clean(data.details, MAX_DETAILS);

    const body =
      'Topic: ' + TOPICS[topicKey] + '\n' +
      'Reply address: ' + (replyTo || '(not given)') + '\n\n' +
      message +
      (details ? '\n\n---\n' + details : '');

    const payload = {
      from: 'KanjiPlus contact form <onboarding@resend.dev>',
      to: [String(env.TO_EMAIL).trim()],
      subject: 'KanjiPlus: ' + TOPICS[topicKey],
      text: body,
    };
    if (replyTo) payload.reply_to = replyTo;

    try {
      const r = await fetch('https://api.resend.com/emails', {
        method: 'POST',
        headers: { 'Authorization': 'Bearer ' + env.RESEND_API_KEY, 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      if (!r.ok) {
        console.log('Resend refused the message with status ' + r.status);
        return reply(502, { ok: false, error: 'Could not send' }, origin, env);
      }
    } catch (e) {
      console.log('Could not reach Resend');
      return reply(502, { ok: false, error: 'Could not send' }, origin, env);
    }
    return reply(200, { ok: true }, origin, env);
  },
};
