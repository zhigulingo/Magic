#!/usr/bin/env python3
"""Visitor counter for girisimciler.zgo.design. Standard library only; runs on the VPS behind Caddy.

    POST /visits/hit     one page open, sent by the site
    GET  /visits/stats   public totals per day: {"since", "today", "total", "days": [{"date", "visitors", "views"}]}
    python3 server.py report [days]     sources, devices and languages, for the owners only

A visitor is one browser on one network in one day (Istanbul time). No cookies. IP addresses are never stored: they
only go into a hash with a random salt of the day, and the salt and the hashes are deleted when the day is over.
"""
import datetime, hashlib, hmac, json, os, re, secrets, sqlite3, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

DB = os.environ.get('VISITS_DB', '/var/lib/visits/visits.db')
PORT = int(os.environ.get('VISITS_PORT', '8790'))
ORIGIN = os.environ.get('VISITS_ORIGIN', 'https://girisimciler.zgo.design')
PER_NETWORK = int(os.environ.get('VISITS_PER_NETWORK', '150'))   # visitors a day from one IP: an event on one Wi-Fi fits
VIEWS_PER_VISITOR = 200
BOTS = re.compile(r'bot|crawl|spider|slurp|preview|facebookexternalhit|whatsapp|telegram|headless|lighthouse|python|curl|wget|monitor|scrap', re.I)
TZ = ZoneInfo('Europe/Istanbul')
LOCK = threading.Lock()


def today():
    return datetime.datetime.now(TZ).date().isoformat()


def connect():
    db = sqlite3.connect(DB, timeout=10, check_same_thread=False)
    db.executescript('''PRAGMA journal_mode=WAL;
      CREATE TABLE IF NOT EXISTS days(date TEXT PRIMARY KEY, visitors INTEGER NOT NULL DEFAULT 0, views INTEGER NOT NULL DEFAULT 0);
      CREATE TABLE IF NOT EXISTS details(date TEXT, kind TEXT, name TEXT, visitors INTEGER NOT NULL, PRIMARY KEY(date, kind, name));
      CREATE TABLE IF NOT EXISTS salt(date TEXT PRIMARY KEY, value BLOB);
      CREATE TABLE IF NOT EXISTS seen(visitor TEXT PRIMARY KEY, network TEXT, views INTEGER NOT NULL);
      CREATE INDEX IF NOT EXISTS seen_network ON seen(network);''')
    return db


def salt_of(db, day):
    row = db.execute('SELECT value FROM salt WHERE date=?', (day,)).fetchone()
    if row:
        return row[0]
    db.execute('DELETE FROM salt'); db.execute('DELETE FROM seen')          # a new day: yesterday's visitors are forgotten
    value = secrets.token_bytes(32)
    db.execute('INSERT INTO salt VALUES(?,?)', (day, value))
    return value


def hit(db, ip, ua, data):
    if not ua or BOTS.search(ua):
        return 'bot'
    with LOCK, db:
        day = today(); salt = salt_of(db, day)
        mark = lambda s: hmac.new(salt, s.encode(), hashlib.sha256).hexdigest()
        visitor, network = mark(f'{ip}|{ua}'), mark(ip)
        row = db.execute('SELECT views FROM seen WHERE visitor=?', (visitor,)).fetchone()
        if row and row[0] >= VIEWS_PER_VISITOR:
            return 'limit'
        if not row and db.execute('SELECT COUNT(*) FROM seen WHERE network=?', (network,)).fetchone()[0] >= PER_NETWORK:
            return 'limit'
        db.execute('INSERT OR IGNORE INTO days(date) VALUES(?)', (day,))
        db.execute('UPDATE days SET visitors=visitors+?, views=views+1 WHERE date=?', (0 if row else 1, day))
        db.execute('INSERT INTO seen VALUES(?,?,1) ON CONFLICT(visitor) DO UPDATE SET views=views+1', (visitor, network))
        if not row:
            for kind, name in details(ua, data):
                if db.execute('SELECT COUNT(*) FROM details WHERE date=? AND kind=?', (day, kind)).fetchone()[0] >= 200:
                    name = 'other'
                db.execute('INSERT INTO details VALUES(?,?,?,1) ON CONFLICT(date,kind,name) DO UPDATE SET visitors=visitors+1', (day, kind, name))
    return 'ok'


def details(ua, data):
    ref = str(data.get('ref') or '').lower()
    ref = re.sub(r'^www\.', '', ref) if re.fullmatch(r'[a-z0-9.-]{3,80}', ref) else 'direct'
    return [('source', ref), ('lang', 'en' if data.get('lang') == 'en' else 'tr'),
            ('device', 'phone' if re.search(r'Mobi|Android|iPhone', ua) else 'computer or tablet')]


def stats(db):
    with LOCK:
        rows = db.execute('SELECT date, visitors, views FROM days ORDER BY date').fetchall()
    days = [dict(date=d, visitors=v, views=w) for d, v, w in rows]
    now = today()
    return dict(since=days[0]['date'] if days else now, date=now, today=next((d['visitors'] for d in days if d['date'] == now), 0),
                total=sum(d['visitors'] for d in days), days=days)


class Handler(BaseHTTPRequestHandler):
    timeout = 10
    db = None

    def log_message(self, *a):          # no access log: it would hold IP addresses
        pass

    def reply(self, code, body=None):
        raw = b'' if body is None else json.dumps(body).encode()
        self.send_response(code)
        self.send_header('Access-Control-Allow-Origin', ORIGIN); self.send_header('Vary', 'Origin')
        self.send_header('Cache-Control', 'no-store'); self.send_header('Content-Length', str(len(raw)))
        if raw:
            self.send_header('Content-Type', 'application/json')
        self.end_headers(); self.wfile.write(raw)

    def do_GET(self):
        self.reply(200, stats(self.db)) if urlsplit(self.path).path == '/visits/stats' else self.reply(404)

    def do_POST(self):
        self.close_connection = True
        size = self.headers.get('Content-Length', '')
        if urlsplit(self.path).path != '/visits/hit':
            return self.reply(404)
        if self.headers.get('Origin') != ORIGIN or not size.isdigit() or int(size) > 1024:
            return self.reply(400)
        try:
            data = json.loads(self.rfile.read(int(size)))
            assert isinstance(data, dict)
        except Exception:
            return self.reply(400)
        # Caddy sets X-Forwarded-For itself; the last address is the one it saw
        ip = self.headers.get('X-Forwarded-For', self.client_address[0]).split(',')[-1].strip()
        hit(self.db, ip, self.headers.get('User-Agent', '')[:400], data)
        self.reply(200, {k: v for k, v in stats(self.db).items() if k != 'days'})


def report(days):
    db = connect(); since = (datetime.date.fromisoformat(today()) - datetime.timedelta(days=days - 1)).isoformat()
    for d, v, w in db.execute('SELECT * FROM days WHERE date>=? ORDER BY date', (since,)):
        print(f'{d}  visitors {v:5}  page opens {w:5}')
    for kind in ('source', 'lang', 'device'):
        print(f'\n{kind}, last {days} days')
        for n, c in db.execute('SELECT name, SUM(visitors) s FROM details WHERE date>=? AND kind=? GROUP BY name ORDER BY s DESC LIMIT 20', (since, kind)):
            print(f'  {c:5}  {n}')


if __name__ == '__main__':
    if sys.argv[1:2] == ['report']:
        report(int(sys.argv[2]) if len(sys.argv) > 2 else 30)
    else:
        Handler.db = connect()
        ThreadingHTTPServer(('127.0.0.1', PORT), Handler).serve_forever()
