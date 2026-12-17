"""Schwarze Epochen – Studio-App (lokal).
Zeigt alle Videos aus produktion/*/video.json, Freigabe, Wochenplan und YouTube-Upload.
Start: python3 produktion/app/server.py  ->  http://127.0.0.1:8765
Läuft nur lokal (127.0.0.1). Hochgeladen wird ausschließlich nach Klick auf "Freigeben & hochladen"."""
import datetime as dt, json, mimetypes, os, re, subprocess, sys, threading, traceback, urllib.parse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import youtube as YT

APP = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.dirname(APP)
STATIC = os.path.join(APP, 'static')
PLAN = os.path.join(YT.DATEN, 'plan.json')
PORT = int(os.environ.get('PORT', 8765))
LOCK = threading.Lock()
STATUS = ['entwurf', 'pruefen', 'freigegeben', 'hochladen', 'hochgeladen', 'fehler']
DEFAULT_PLAN = {'tage': [0, 2, 4], 'uhrzeit': '16:00', 'proWoche': 3}   # Mo, Mi, Fr
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import themen as TH   # produktion/themen.py
EINST = os.path.join(YT.DATEN, 'einstellungen.json')
SESS = set()


def einst():
    return json.load(open(EINST)) if os.path.exists(EINST) else {}


def einst_save(e):
    with open(EINST, 'w') as f: json.dump(e, f, indent=1)
    os.chmod(EINST, 0o600)


def pw_hash(pw, salt):
    import hashlib
    return hashlib.pbkdf2_hmac('sha256', pw.encode(), bytes.fromhex(salt), 200000).hex()


def lan_ip():
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(('10.255.255.255', 1)); ip = s.getsockname()[0]; s.close(); return ip
    except Exception:
        return '127.0.0.1'


def app_url(vid=None):
    return f'http://{lan_ip()}:{PORT}/' + (f'#v={vid}' if vid else '')


def notify(titel, text, vid=None, prio='default', tags='film_frames'):
    """Push aufs Handy über ntfy (nur wenn ein Thema eingerichtet ist). Gesendet werden nur Titel/Text/Link."""
    import urllib.request
    th = einst().get('ntfy')
    if not th: return False
    try:
        q = urllib.parse.urlencode({'title': titel, 'priority': prio, 'tags': tags, 'click': app_url(vid)})
        req = urllib.request.Request('https://ntfy.sh/' + th + '?' + q, text.encode('utf-8'), {'Content-Type': 'text/plain; charset=utf-8'})
        urllib.request.urlopen(req, timeout=15); return True
    except Exception:
        traceback.print_exc(); return False


def youtube_erinnern():
    """7-Tage-Grenze im Testmodus: einen Tag vorher erinnern, beim Ablauf noch einmal."""
    import time
    if not YT.client() or not os.path.exists(YT.TOKEN): return
    ab = YT.ablauf()
    if not ab and not YT.merker('abgelaufen'): return   # ohne Ablaufdatum nur echte Abbrüche (invalid_grant) melden
    rest = (ab - time.time()) if ab else 0
    wann = dt.datetime.fromtimestamp(ab).strftime('%a %d.%m. %H:%M') if ab else ''
    if rest <= 0 or YT.merker('abgelaufen'):
        if not YT.merker('gemeldetAbgelaufen') and notify('YouTube neu verbinden ⚠️',
                'Die Verbindung ist abgelaufen. Uploads gehen erst wieder nach dem Neu-Verbinden. Am Mac: Studio → Einstellungen → „Neu verbinden“.',
                None, 'high', 'warning'):
            YT.markiere(gemeldetAbgelaufen=True)
    elif rest < 86400 and not YT.merker('gemeldetBald'):
        if notify('YouTube-Verbindung läuft bald ab', f'Läuft ab: {wann}. Am Mac: Studio → Einstellungen → „Neu verbinden“ (30 Sekunden).',
                  None, 'high', 'hourglass'):
            YT.markiere(gemeldetBald=True)


def waechter():
    """Prüft jede Minute: neue Videos zur Prüfung -> einmal benachrichtigen."""
    import time
    while True:
        try:
            for v in videos():
                if v.get('status') == 'pruefen' and not v.get('gemeldetPruefen'):
                    if notify('Video bereit zur Prüfung', v.get('titel', v['id']), v['id'], 'high', 'eyes'):
                        d = load(v['id']); d['gemeldetPruefen'] = True; save(v['id'], d)
        except Exception:
            traceback.print_exc()
        try:
            d = TH.laden(); neu = [t for t in d['themen'] if t['status'] == 'vorschlag' and not t.get('gemeldet')]
            if neu and notify('Neuer Themenplan zur Freigabe', f"{len(neu)} neue Themen, z. B. „{neu[0]['thema']}“. Bitte in der App ansehen.",
                              None, 'default', 'memo'):
                for t in d['themen']:
                    if t in neu: t['gemeldet'] = True
                TH.speichern(d)
        except Exception:
            traceback.print_exc()
        try:
            youtube_erinnern()
        except Exception:
            traceback.print_exc()
        time.sleep(60)


def vpath(vid, *p):
    if not re.fullmatch(r'[\w\-]+', vid): raise ValueError('ungültige ID')
    return os.path.join(PROD, vid, *p)


def load(vid):
    with open(vpath(vid, 'video.json')) as f: return json.load(f)


def save(vid, d):
    with LOCK:
        tmp = vpath(vid, 'video.json.tmp')
        with open(tmp, 'w') as f: json.dump(d, f, indent=1, ensure_ascii=False)
        os.replace(tmp, vpath(vid, 'video.json'))


def dauer(path):
    try:
        return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                                    capture_output=True, text=True, timeout=10).stdout.strip())
    except Exception:
        return None


def info(vid):
    d = load(vid); d['id'] = vid
    mp4 = d.get('datei', 'video.mp4')
    p = vpath(vid, mp4)
    d['hatVideo'] = os.path.exists(p)
    d['dauer'] = dauer(p) if d['hatVideo'] else None
    d['groesseMB'] = round(os.path.getsize(p) / 1e6, 1) if d['hatVideo'] else None
    chk = vpath(vid, 'check')
    d['standbilder'] = sorted(f for f in os.listdir(chk) if f.endswith(('.png', '.jpg')) and not f.startswith('still_')) if os.path.isdir(chk) else []
    d['skript'] = open(vpath(vid, 'skript.md')).read() if os.path.exists(vpath(vid, 'skript.md')) else ''
    return d


def videos():
    out = []
    for n in sorted(os.listdir(PROD)):
        if os.path.exists(os.path.join(PROD, n, 'video.json')):
            try:
                d = info(n); d.pop('skript', None); out.append(d)
            except Exception as e:
                out.append({'id': n, 'titel': n, 'status': 'fehler', 'upload': {'fehler': str(e)}})
    return out


def plan():
    return json.load(open(PLAN)) if os.path.exists(PLAN) else dict(DEFAULT_PLAN)


def termine(n=12):
    """Nächste freie Veröffentlichungstermine nach Plan (lokale Zeit), belegte ausgelassen."""
    p = plan(); hh, mm = map(int, p['uhrzeit'].split(':'))
    belegt = {v.get('termin') for v in videos() if v.get('termin')}
    t = dt.datetime.now().replace(hour=hh, minute=mm, second=0, microsecond=0)
    res = []
    for k in range(1, 120):
        d = t + dt.timedelta(days=k)
        if d.weekday() in p['tage']:
            iso = d.astimezone().isoformat(timespec='minutes')
            res.append({'termin': iso, 'frei': iso not in belegt})
        if len(res) >= n: break
    return res


def upload_job(vid):
    d = load(vid)
    try:
        meta = {'title': d['titel'], 'description': d.get('beschreibung', ''), 'tags': d.get('tags', []),
                'madeForKids': d.get('fuerKinder', False), 'synthetic': d.get('synthetisch', False),
                'thumbnail': vpath(vid, d['vorschaubild']) if d.get('vorschaubild') else None}
        if d.get('termin'):
            meta['publishAt'] = dt.datetime.fromisoformat(d['termin']).astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')

        def prog(x):
            d2 = load(vid); d2['upload']['fortschritt'] = round(x, 3); save(vid, d2)
        yid = YT.upload(vpath(vid, d.get('datei', 'video.mp4')), meta, prog)
        d = load(vid); d['status'] = 'hochgeladen'
        d['upload'] = {'youtubeId': yid, 'fortschritt': 1, 'zeit': dt.datetime.now().isoformat(timespec='seconds'), 'fehler': None}
        wann = dt.datetime.fromisoformat(d['termin']).strftime('%a %d.%m. %H:%M') if d.get('termin') else 'ohne Termin (privat)'
        notify('Hochgeladen ✅', f"{d['titel']} – geplant: {wann}", vid, 'default', 'white_check_mark')
    except Exception as e:
        traceback.print_exc()
        d = load(vid); d['status'] = 'fehler'; d['upload'] = {'fehler': str(e), 'fortschritt': 0}
        notify('Upload fehlgeschlagen', f"{d.get('titel', vid)}: {str(e)[:200]}", vid, 'high', 'warning')
    save(vid, d)


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def send(self, code, body, ctype='application/json'):
        b = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code); self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(b)))
        self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(b)

    def body(self):
        n = int(self.headers.get('Content-Length', 0)); return json.loads(self.rfile.read(n) or b'{}')

    def file(self, path):
        if not os.path.isfile(path): return self.send(404, {'fehler': 'nicht gefunden'})
        size = os.path.getsize(path); ctype = mimetypes.guess_type(path)[0] or 'application/octet-stream'
        rng = self.headers.get('Range')
        if rng and (m := re.match(r'bytes=(\d*)-(\d*)', rng)):
            a = int(m.group(1) or 0); b = int(m.group(2)) if m.group(2) else size - 1; b = min(b, size - 1)
            self.send_response(206); self.send_header('Content-Range', f'bytes {a}-{b}/{size}')
        else:
            a, b = 0, size - 1; self.send_response(200)
        self.send_header('Content-Type', ctype); self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Content-Length', str(b - a + 1)); self.end_headers()
        with open(path, 'rb') as f:
            f.seek(a); left = b - a + 1
            while left > 0:
                chunk = f.read(min(1 << 20, left))
                if not chunk: break
                try: self.wfile.write(chunk)
                except (BrokenPipeError, ConnectionResetError): return
                left -= len(chunk)

    def lokal(self):
        return self.client_address[0] in ('127.0.0.1', '::1')

    def erlaubt(self, p):
        if self.lokal(): return True
        if p in ('/login', '/api/login') or p.startswith('/static/'): return True   # statische Dateien enthalten keine Daten
        c = self.headers.get('Cookie', '')
        m = re.search(r'se_sess=([\w\-]+)', c)
        return bool(m and m.group(1) in SESS)

    def sperre(self):
        if self.path.startswith('/api/') or self.path.startswith('/media/'): return self.send(401, {'fehler': 'Bitte anmelden.'})
        self.send_response(302); self.send_header('Location', '/login'); self.end_headers()

    def do_GET(self):
        u = urllib.parse.urlparse(self.path); p = u.path; q = urllib.parse.parse_qs(u.query)
        if not self.erlaubt(p): return self.sperre()
        try:
            if p == '/login': return self.file(os.path.join(STATIC, 'login.html'))
            if p == '/api/einstellungen':
                e = einst()
                return self.send(200, {'ntfy': e.get('ntfy'), 'passwortGesetzt': bool(e.get('pw')), 'lokal': self.lokal(),
                                       'handyUrl': app_url(), 'netz': os.environ.get('NETZ') == '1'})
            if p == '/' or p.startswith('/static/'):
                return self.file(os.path.join(STATIC, 'index.html' if p == '/' else os.path.basename(p)))
            if p == '/api/videos': return self.send(200, videos())
            if m := re.fullmatch(r'/api/videos/([\w\-]+)', p): return self.send(200, info(m.group(1)))
            if m := re.fullmatch(r'/media/([\w\-]+)/(.+)', p):
                rel = os.path.normpath(urllib.parse.unquote(m.group(2)))
                if rel.startswith('..') or os.path.isabs(rel): return self.send(403, {'fehler': 'verboten'})
                return self.file(vpath(m.group(1), rel))
            if p == '/api/plan': return self.send(200, {'plan': plan(), 'termine': termine()})
            if p == '/api/themen': return self.send(200, {'themen': TH.laden()['themen'], 'status': TH.status()})
            if p == '/api/youtube': return self.send(200, YT.status())
            if p == '/api/youtube/connect':
                if not YT.client(): return self.send(400, {'fehler': 'Erst die Client-Datei hochladen.'})
                return self.send(200, {'url': YT.auth_url(f'http://127.0.0.1:{PORT}/oauth2callback')})
            if p == '/oauth2callback':
                if 'error' in q: msg = 'Anmeldung abgebrochen: ' + q['error'][0]
                else:
                    YT.finish_auth(q['code'][0], q.get('state', [''])[0]); msg = 'Verbunden. Du kannst dieses Fenster schließen.'
                return self.send(200, f'<meta charset=utf-8><body style="font:18px sans-serif;background:#0E0E0F;color:#E6DCC6;padding:40px">{msg}<p><a style="color:#D9A441" href="/#youtube">Zurück zur App</a>'.encode(), 'text/html; charset=utf-8')
            self.send(404, {'fehler': 'unbekannt'})
        except Exception as e:
            traceback.print_exc(); self.send(500, {'fehler': str(e)})

    def do_POST(self):
        p = urllib.parse.urlparse(self.path).path
        if not self.erlaubt(p): return self.sperre()
        try:
            if p == '/api/login':
                import secrets as _s, time as _t
                e = einst(); b = self.body()
                if not e.get('pw') or pw_hash(b.get('passwort', ''), e['salt']) != e['pw']:
                    _t.sleep(1.5); return self.send(403, {'fehler': 'Falsches Passwort.'})
                tok = _s.token_urlsafe(24); SESS.add(tok)
                self.send_response(200); self.send_header('Set-Cookie', f'se_sess={tok}; HttpOnly; SameSite=Strict; Max-Age=2592000; Path=/')
                self.send_header('Content-Type', 'application/json'); self.end_headers(); self.wfile.write(b'{}'); return
            if p == '/api/einstellungen':
                import secrets as _s
                if not self.lokal(): return self.send(403, {'fehler': 'Einstellungen nur am Mac änderbar.'})
                e = einst(); b = self.body()
                if b.get('passwort'):
                    if len(b['passwort']) < 8: return self.send(400, {'fehler': 'Passwort: mindestens 8 Zeichen.'})
                    e['salt'] = _s.token_hex(16); e['pw'] = pw_hash(b['passwort'], e['salt']); SESS.clear()
                if b.get('ntfyNeu'): e['ntfy'] = 'schwarze-epochen-' + _s.token_urlsafe(12).replace('_', '').replace('-', '').lower()
                if b.get('ntfyAus'): e.pop('ntfy', None)
                einst_save(e)
                return self.send(200, {'ntfy': e.get('ntfy'), 'passwortGesetzt': bool(e.get('pw')), 'lokal': True, 'handyUrl': app_url(),
                                       'netz': os.environ.get('NETZ') == '1'})
            if p == '/api/test-benachrichtigung':
                ok = notify('Test 🔔', 'Benachrichtigungen funktionieren. Tippen öffnet die Studio-App.', None, 'default', 'bell')
                return self.send(200 if ok else 400, {'ok': ok} if ok else {'fehler': 'Kein ntfy-Thema eingerichtet oder ntfy nicht erreichbar.'})
            if m := re.fullmatch(r'/api/videos/([\w\-]+)', p):
                vid = m.group(1); d = load(vid); b = self.body()
                if d.get('status') in ('hochladen', 'hochgeladen'): return self.send(409, {'fehler': 'Bereits hochgeladen, Änderungen bitte in YouTube Studio.'})
                for k in ('titel', 'beschreibung', 'tags', 'termin', 'fuerKinder', 'synthetisch', 'checkliste', 'notiz'):
                    if k in b: d[k] = b[k]
                if 'status' in b and b['status'] in ('entwurf', 'pruefen'):
                    if b['status'] != d.get('status'): d['gemeldetPruefen'] = False
                    d['status'] = b['status']
                if len(d.get('titel', '')) > 100: return self.send(400, {'fehler': 'Titel länger als 100 Zeichen.'})
                save(vid, d); return self.send(200, info(vid))
            if m := re.fullmatch(r'/api/videos/([\w\-]+)/freigeben', p):
                vid = m.group(1); d = load(vid); b = self.body()
                if b.get('bestaetigt') is not True: return self.send(400, {'fehler': 'Freigabe nicht bestätigt.'})
                cl = d.get('checkliste', {})
                if not all(cl.get(k) for k in ('angesehen', 'fakten', 'texte', 'ton')):
                    return self.send(400, {'fehler': 'Erst alle Punkte der Prüfliste abhaken.'})
                if d.get('fuerKinder') is None: return self.send(400, {'fehler': 'Bitte „Für Kinder gemacht?“ beantworten.'})
                if not YT.status()['verbunden']: return self.send(400, {'fehler': 'Erst mit YouTube verbinden.'})
                if d.get('status') in ('hochladen', 'hochgeladen'): return self.send(409, {'fehler': 'Läuft bereits / schon hochgeladen.'})
                if d.get('status') == 'cloud': return self.send(409, {'fehler': 'Liegt in der Cloud – bitte dort freigeben.'})
                d['status'] = 'hochladen'; d['upload'] = {'fortschritt': 0, 'fehler': None}; d['freigegeben'] = dt.datetime.now().isoformat(timespec='seconds')
                save(vid, d)
                threading.Thread(target=upload_job, args=(vid,), daemon=True).start()
                return self.send(200, info(vid))
            if p == '/api/themen':
                b = self.body(); d = TH.laden(); geaendert = 0
                for t in d['themen']:
                    if t['status'] != 'vorschlag': continue
                    if b.get('aktion') == 'freigeben' and (b.get('nrs') == 'alle' or t['nr'] in (b.get('nrs') or [])):
                        t['status'] = 'freigegeben'; geaendert += 1
                    elif b.get('aktion') == 'ablehnen' and t['nr'] == b.get('nr'):
                        t['status'] = 'abgelehnt'; t['wunsch'] = str(b.get('wunsch', ''))[:500]; geaendert += 1
                    else: continue
                    t['geaendert'] = dt.datetime.now().isoformat(timespec='seconds')
                if not geaendert: return self.send(400, {'fehler': 'Nichts zu ändern (nur Vorschläge lassen sich freigeben oder ablehnen).'})
                TH.speichern(d)
                return self.send(200, {'themen': d['themen'], 'status': TH.status()})
            if p == '/api/plan':
                b = self.body(); pl = plan()
                if 'tage' in b: pl['tage'] = sorted({int(x) for x in b['tage'] if 0 <= int(x) <= 6})
                if 'uhrzeit' in b and re.fullmatch(r'\d\d:\d\d', b['uhrzeit']): pl['uhrzeit'] = b['uhrzeit']
                pl['proWoche'] = len(pl['tage'])
                with open(PLAN, 'w') as f: json.dump(pl, f)
                return self.send(200, {'plan': pl, 'termine': termine()})
            if p == '/api/youtube/client':
                n = int(self.headers.get('Content-Length', 0)); YT.save_client(self.rfile.read(n).decode())
                return self.send(200, YT.status())
            if p == '/api/youtube/trennen':
                YT.disconnect(); return self.send(200, YT.status())
            self.send(404, {'fehler': 'unbekannt'})
        except ValueError as e:
            self.send(400, {'fehler': str(e)})
        except Exception as e:
            traceback.print_exc(); self.send(500, {'fehler': str(e)})


if __name__ == '__main__':
    netz = os.environ.get('NETZ') == '1'
    if netz and not einst().get('pw'):
        print('Für den Handy-Zugriff zuerst am Mac ein Passwort setzen (Einstellungen), dann mit NETZ=1 starten.'); netz = False
    threading.Thread(target=waechter, daemon=True).start()
    host = '0.0.0.0' if netz else '127.0.0.1'
    print(f'Studio läuft: http://127.0.0.1:{PORT}' + (f'  |  Handy (gleiches WLAN): {app_url()}' if netz else ''))
    ThreadingHTTPServer((host, PORT), H).serve_forever()
