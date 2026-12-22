import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { createServer } from 'node:http';

const ORIGIN = process.env.NEWSLETTER_ALLOWED_ORIGIN || 'https://girisimciler.zgo.design';
const SEGMENT_ID = process.env.NEWSLETTER_SEGMENT_ID || '';
const API_ROOT = 'https://api.resend.com';
const CREDENTIALS = process.env.CREDENTIALS_DIRECTORY || '';
const API_KEY = CREDENTIALS ? readFileSync(`${CREDENTIALS}/resend-api-key`, 'utf8').trim() : '';
const consentVersion = 'creator-team-updates-v1';

if (!API_KEY || !SEGMENT_ID) {
  throw new Error('Newsletter service requires a Resend API credential and segment ID');
}

const buckets = new Map();

function send(res, status, data, headers = {}) {
  res.writeHead(status, {
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'no-store',
    'X-Content-Type-Options': 'nosniff',
    ...headers,
  });
  res.end(JSON.stringify(data));
}

function cors(req, res) {
  if (req.headers.origin !== ORIGIN) return false;
  res.setHeader('Access-Control-Allow-Origin', ORIGIN);
  res.setHeader('Vary', 'Origin');
  res.setHeader('Access-Control-Allow-Methods', 'POST, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');
  return true;
}

function clientKey(req) {
  // Caddy overwrites X-Forwarded-For with its observed client address.
  const ip = String(req.headers['x-forwarded-for'] || req.socket.remoteAddress || 'unknown').split(',').at(-1).trim();
  return createHash('sha256').update(ip).digest('hex').slice(0, 24);
}

function rateLimited(req) {
  const now = Date.now();
  const key = clientKey(req);
  const bucket = buckets.get(key);
  if (!bucket || now - bucket.startedAt >= 60_000) {
    buckets.set(key, { startedAt: now, count: 1 });
    if (buckets.size > 10_000) {
      for (const [k, v] of buckets) if (now - v.startedAt > 60_000) buckets.delete(k);
    }
    return false;
  }
  bucket.count += 1;
  return bucket.count > 6;
}

async function readJson(req) {
  if (!String(req.headers['content-type'] || '').toLowerCase().startsWith('application/json')) {
    throw new Error('content_type');
  }
  const declared = Number(req.headers['content-length'] || 0);
  if (declared > 4096) throw new Error('too_large');
  const chunks = [];
  let length = 0;
  for await (const chunk of req) {
    length += chunk.length;
    if (length > 4096) throw new Error('too_large');
    chunks.push(chunk);
  }
  try { return JSON.parse(Buffer.concat(chunks).toString('utf8')); }
  catch { throw new Error('invalid_json'); }
}

async function resend(path, method, data) {
  const response = await fetch(`${API_ROOT}${path}`, {
    method,
    signal: AbortSignal.timeout(10_000),
    headers: {
      Authorization: `Bearer ${API_KEY}`,
      ...(data ? { 'Content-Type': 'application/json' } : {}),
    },
    ...(data ? { body: JSON.stringify(data) } : {}),
  });
  let payload = {};
  try { payload = await response.json(); } catch { /* provider returned no JSON */ }
  return { ok: response.ok, status: response.status, payload };
}

function alreadyExists(result) {
  const code = String(result.payload?.name || result.payload?.code || '').toLowerCase();
  const message = String(result.payload?.message || '').toLowerCase();
  return result.status === 409 || code.includes('contact_already_exists') || message.includes('already exists');
}

async function saveOptIn(email, language) {
  const consentAt = new Date().toISOString();
  const properties = {
    consented_at: consentAt,
    consent_version: consentVersion,
    signup_source: 'creator-team-site',
    signup_language: language,
  };
  const create = await resend('/contacts', 'POST', {
    email,
    unsubscribed: false,
    segments: [{ id: SEGMENT_ID }],
    properties,
  });
  if (create.ok) return;
  if (!alreadyExists(create)) throw new Error(`resend_create_${create.status}`);

  // The checkbox is a fresh, explicit opt-in. Preserve Resend's global unsubscribe
  // behavior until this point; only a new affirmative form submission re-subscribes.
  const update = await resend(`/contacts/${encodeURIComponent(email)}`, 'PATCH', {
    unsubscribed: false,
    properties,
  });
  if (!update.ok) throw new Error(`resend_update_${update.status}`);
  const add = await resend(
    `/contacts/${encodeURIComponent(email)}/segments/${encodeURIComponent(SEGMENT_ID)}`,
    'POST',
  );
  if (!add.ok && add.status !== 409) throw new Error(`resend_segment_${add.status}`);
}

const server = createServer(async (req, res) => {
  const url = new URL(req.url, 'http://127.0.0.1');
  if (url.pathname !== '/newsletter/subscribe') return send(res, 404, { ok: false });
  if (!cors(req, res)) return send(res, 403, { ok: false });
  if (req.method === 'OPTIONS') {
    res.writeHead(204, {
      'Access-Control-Allow-Origin': ORIGIN,
      'Access-Control-Allow-Methods': 'POST, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type',
      'Cache-Control': 'no-store',
      Vary: 'Origin',
    });
    return res.end();
  }
  if (req.method !== 'POST') return send(res, 405, { ok: false }, { Allow: 'POST, OPTIONS' });
  if (rateLimited(req)) return send(res, 429, { ok: false });

  let input;
  try { input = await readJson(req); }
  catch { return send(res, 400, { ok: false }); }

  // Quietly absorb automated form fills without touching Resend.
  if (typeof input.website === 'string' && input.website.trim()) return send(res, 202, { ok: true });
  if (input.consent !== true) return send(res, 400, { ok: false });
  const email = typeof input.email === 'string' ? input.email.trim().toLowerCase() : '';
  if (email.length > 320 || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return send(res, 400, { ok: false });
  const language = input.language === 'tr' ? 'tr' : 'en';

  try {
    await saveOptIn(email, language);
    return send(res, 202, { ok: true });
  } catch (error) {
    // Do not log email addresses, provider payloads, IP addresses, or API credentials.
    process.stderr.write(`Newsletter provider request failed (${error.message})\n`);
    return send(res, 502, { ok: false });
  }
});

server.on('clientError', (_error, socket) => socket.end('HTTP/1.1 400 Bad Request\r\nConnection: close\r\n\r\n'));
server.on('error', () => {
  process.stderr.write('Newsletter listener startup failed\n');
  process.exit(1);
});
process.on('SIGTERM', () => server.close());
process.on('SIGINT', () => server.close());
server.listen(8788, '127.0.0.1');
