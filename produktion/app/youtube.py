"""YouTube-Anbindung ohne Zusatzpakete (nur Python-Standardbibliothek).
- OAuth "Desktop-App" mit Loopback-Weiterleitung auf diese lokale App
- Upload per Resumable-Upload (videos.insert), Vorschaubild per thumbnails.set
Zugangsdaten liegen in daten/ (nicht in Git)."""
import http.client, json, os, secrets, time, urllib.error, urllib.parse, urllib.request

DATEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'daten')
CLIENT = os.path.join(DATEN, 'client_secret.json')
TOKEN = os.path.join(DATEN, 'token.json')
SCOPES = 'https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly'
os.makedirs(DATEN, exist_ok=True)
_state = {}


def client():
    if not os.path.exists(CLIENT): return None
    d = json.load(open(CLIENT))
    return d.get('installed') or d.get('web')


def save_client(text):
    d = json.loads(text)
    c = d.get('installed') or d.get('web')
    if not c or 'client_id' not in c or 'client_secret' not in c:
        raise ValueError('Das ist keine OAuth-Client-Datei (client_id / client_secret fehlen).')
    with open(CLIENT, 'w') as f: json.dump(d, f)
    os.chmod(CLIENT, 0o600)


def auth_url(redirect):
    c = client()
    st = secrets.token_urlsafe(16); _state['s'] = st; _state['redirect'] = redirect
    q = {'client_id': c['client_id'], 'redirect_uri': redirect, 'response_type': 'code', 'scope': SCOPES,
         'access_type': 'offline', 'prompt': 'consent', 'state': st}
    return 'https://accounts.google.com/o/oauth2/v2/auth?' + urllib.parse.urlencode(q)


def _post(url, data):
    req = urllib.request.Request(url, urllib.parse.urlencode(data).encode(), {'Content-Type': 'application/x-www-form-urlencoded'})
    return json.load(urllib.request.urlopen(req, timeout=30))


def finish_auth(code, state):
    if state != _state.get('s'): raise ValueError('Ungültiger Anmeldevorgang (state passt nicht).')
    c = client()
    tok = _post('https://oauth2.googleapis.com/token', {'code': code, 'client_id': c['client_id'], 'client_secret': c['client_secret'],
                                                        'redirect_uri': _state['redirect'], 'grant_type': 'authorization_code'})
    tok['expires_at'] = time.time() + tok.get('expires_in', 3600) - 60
    tok['verbunden_am'] = time.time()   # Google-App im Testmodus: Refresh-Token gilt 7 Tage ab Zustimmung
    _save(tok)


TESTMODUS_TAGE = None   # Client liegt seit 16.12.2026 in einem Projekt "In Produktion": keine 7-Tage-Grenze mehr. Bei Testmodus wieder 7 setzen.


class Abgelaufen(RuntimeError):
    pass


def _save(tok):
    with open(TOKEN, 'w') as f: json.dump(tok, f)
    os.chmod(TOKEN, 0o600)


def _load():
    tok = json.load(open(TOKEN))
    if 'verbunden_am' not in tok:   # ältere Token-Datei: Erstellzeit der Datei nehmen
        st = os.stat(TOKEN); tok['verbunden_am'] = getattr(st, 'st_birthtime', st.st_mtime); _save(tok)
    return tok


def ablauf():
    """Zeitpunkt (Unix), an dem die Verbindung im Testmodus abläuft, oder None."""
    if not TESTMODUS_TAGE or not os.path.exists(TOKEN): return None
    return _load()['verbunden_am'] + TESTMODUS_TAGE * 86400


def markiere(**kw):
    tok = _load(); tok.update(kw); _save(tok)


def merker(k):
    return _load().get(k) if os.path.exists(TOKEN) else None


def access_token():
    if not os.path.exists(TOKEN): raise RuntimeError('Nicht mit YouTube verbunden.')
    tok = _load()
    if tok.get('abgelaufen'): raise Abgelaufen('YouTube-Verbindung abgelaufen. Am Mac neu verbinden (Einstellungen).')
    if time.time() > tok.get('expires_at', 0):
        c = client()
        try:
            new = _post('https://oauth2.googleapis.com/token', {'refresh_token': tok['refresh_token'], 'client_id': c['client_id'],
                                                                'client_secret': c['client_secret'], 'grant_type': 'refresh_token'})
        except urllib.error.HTTPError as e:
            if e.code in (400, 401) and b'invalid_grant' in e.read():
                tok['abgelaufen'] = True; _save(tok)
                raise Abgelaufen('YouTube-Verbindung abgelaufen. Am Mac neu verbinden (Einstellungen).')
            raise
        tok['access_token'] = new['access_token']; tok['expires_at'] = time.time() + new.get('expires_in', 3600) - 60
        _save(tok)
    return tok['access_token']


def disconnect():
    if os.path.exists(TOKEN): os.remove(TOKEN)


def status():
    s = {'client': client() is not None, 'verbunden': os.path.exists(TOKEN), 'kanal': None, 'fehler': None,
         'ablauf': ablauf(), 'abgelaufen': bool(merker('abgelaufen'))}
    if s['ablauf'] and time.time() > s['ablauf']: s['abgelaufen'] = True
    if s['abgelaufen']:
        s['verbunden'] = False; s['fehler'] = 'Verbindung abgelaufen (7-Tage-Grenze im Testmodus). Bitte neu verbinden.'
        return s
    if s['verbunden']:
        try:
            req = urllib.request.Request('https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true',
                                         headers={'Authorization': 'Bearer ' + access_token()})
            items = json.load(urllib.request.urlopen(req, timeout=20)).get('items', [])
            s['kanal'] = items[0]['snippet']['title'] if items else '(kein Kanal gefunden)'
        except Exception as e:
            s['fehler'] = str(e)
    return s


def upload(path, meta, progress=lambda p: None):
    """meta: title, description, tags, publishAt (ISO-UTC oder None), madeForKids, synthetic. Gibt die Video-ID zurück.
    Hochgeladen wird immer als 'private'; mit publishAt veröffentlicht YouTube zum Termin."""
    size = os.path.getsize(path)
    body = {'snippet': {'title': meta['title'], 'description': meta.get('description', ''), 'tags': meta.get('tags', []),
                        'categoryId': '27', 'defaultLanguage': 'en', 'defaultAudioLanguage': 'en'},
            'status': {'privacyStatus': 'private', 'selfDeclaredMadeForKids': bool(meta.get('madeForKids')),
                       'containsSyntheticMedia': bool(meta.get('synthetic'))}}
    if meta.get('publishAt'): body['status']['publishAt'] = meta['publishAt']
    conn = http.client.HTTPSConnection('www.googleapis.com', timeout=120)
    conn.request('POST', '/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status', json.dumps(body),
                 {'Authorization': 'Bearer ' + access_token(), 'Content-Type': 'application/json; charset=UTF-8',
                  'X-Upload-Content-Length': str(size), 'X-Upload-Content-Type': 'video/mp4'})
    r = conn.getresponse(); txt = r.read()
    if r.status != 200: raise RuntimeError(f'Upload-Start fehlgeschlagen ({r.status}): {txt[:400]!r}')
    loc = urllib.parse.urlparse(r.getheader('Location'))
    chunk = 8 * 1024 * 1024; pos = 0
    with open(path, 'rb') as f:
        while pos < size:
            f.seek(pos); data = f.read(chunk); end = pos + len(data) - 1
            for versuch in range(5):
                try:
                    c2 = http.client.HTTPSConnection(loc.netloc, timeout=300)
                    c2.request('PUT', loc.path + '?' + loc.query, data, {'Authorization': 'Bearer ' + access_token(),
                                                                       'Content-Length': str(len(data)), 'Content-Range': f'bytes {pos}-{end}/{size}'})
                    r = c2.getresponse(); txt = r.read(); break
                except OSError:
                    if versuch == 4: raise
                    time.sleep(3 * (versuch + 1))
            if r.status in (200, 201):
                progress(1.0); vid = json.loads(txt)['id']; break
            if r.status != 308: raise RuntimeError(f'Upload abgebrochen ({r.status}): {txt[:400]!r}')
            rng = r.getheader('Range'); pos = int(rng.split('-')[1]) + 1 if rng else pos
            progress(pos / size)
    thumb = meta.get('thumbnail')
    if thumb and os.path.exists(thumb):
        try:
            c3 = http.client.HTTPSConnection('www.googleapis.com', timeout=120)
            c3.request('POST', f'/upload/youtube/v3/thumbnails/set?videoId={vid}', open(thumb, 'rb').read(),
                       {'Authorization': 'Bearer ' + access_token(), 'Content-Type': 'image/png' if thumb.endswith('.png') else 'image/jpeg'})
            r = c3.getresponse(); r.read()
        except Exception:
            pass  # Vorschaubild optional (erfordert bestätigten Kanal)
    return vid
