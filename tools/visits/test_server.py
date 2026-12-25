"""python3 test_server.py: the counter on a temporary database, no network."""
import json, os, tempfile, threading, urllib.error, urllib.request
os.environ['VISITS_DB'] = os.path.join(tempfile.mkdtemp(), 'v.db'); os.environ['VISITS_PER_NETWORK'] = '5'
import server as s
s.Handler.db = s.connect(); srv = s.ThreadingHTTPServer(('127.0.0.1', 0), s.Handler)
threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f'http://127.0.0.1:{srv.server_port}/visits/'
CH = 'Mozilla/5.0 (Macintosh) Chrome/140'


def post(ip='1.1.1.1', ua=CH, origin=s.ORIGIN, body=b'{"ref":"www.linkedin.com","lang":"en"}'):
    r = urllib.request.Request(U + 'hit', data=body, headers={'Origin': origin, 'User-Agent': ua, 'X-Forwarded-For': ip, 'Content-Type': 'text/plain'})
    try: return json.load(urllib.request.urlopen(r))
    except urllib.error.HTTPError as e: return e.code


get = lambda: json.load(urllib.request.urlopen(U + 'stats'))
assert get()['total'] == 0
assert post()['today'] == 1 and post()['today'] == 1                      # a reload is the same visitor
assert post(ip='2.2.2.2')['today'] == 2 and post(ua='Mozilla/5.0 (iPhone) Mobile')['total'] == 3
assert post(ip='9.9.9.9', ua='Googlebot/2.1')['today'] == 3               # bots do not count
assert post(origin='https://evil.example') == 400 and post(body=b'x' * 2000) == 400 and post(body=b'[1]') == 400
assert get()['days'][0]['views'] == 4
th = [threading.Thread(target=post, kwargs=dict(ip='3.3.3.3', ua=f'{CH}.{i}')) for i in range(20)]
[t.start() for t in th]; [t.join() for t in th]
assert get()['today'] == 3 + 5, get()                                     # one network is capped, parallel hits are safe
s.today = lambda: '2099-01-01'                                             # the next day
assert post()['today'] == 1 and get()['total'] == 9 and len(get()['days']) == 2
db = s.Handler.db
assert db.execute('SELECT COUNT(*) FROM seen').fetchone()[0] == 1 and db.execute('SELECT COUNT(*) FROM salt').fetchone()[0] == 1
assert dict(db.execute("SELECT name, SUM(visitors) FROM details WHERE kind='source' GROUP BY name")) == {'linkedin.com': 9}
raw = open(os.environ['VISITS_DB'], 'rb').read(); assert b'1.1.1.1' not in raw and b'Chrome' not in raw
print('all checks passed')
