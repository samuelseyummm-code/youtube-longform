"""Läuft in GitHub Actions: lädt EIN freigegebenes Video zu YouTube hoch.
Daten liegen im Zweig "studio" (videos/<id>/meta.json), die Videodatei im Release "video-<id>".
Sperren: ohne Status "freigegeben", volle Prüfliste und Antwort zu "Für Kinder" wird nichts hochgeladen.
TROCKEN=1 prüft nur diese Sperren."""
import base64, datetime as dt, json, os, re, subprocess, sys, tempfile, time, urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'produktion', 'app'))
CHECKS = ('angesehen', 'fakten', 'texte', 'ton')


def pruefen(m):
    """None, wenn hochgeladen werden darf, sonst der Grund."""
    if m.get('status') != 'freigegeben': return f"Status ist „{m.get('status')}“, nicht „freigegeben“."
    if not all((m.get('checkliste') or {}).get(k) is True for k in CHECKS): return 'Prüfliste nicht vollständig.'
    if not isinstance(m.get('fuerKinder'), bool): return '„Für Kinder gemacht?“ ist nicht beantwortet.'
    if not (m.get('titel') or '').strip(): return 'Titel fehlt.'
    return None


def gh(pfad, daten=None, methode=None):
    req = urllib.request.Request(f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}{pfad}",
                                 json.dumps(daten).encode() if daten else None,
                                 {'Authorization': 'Bearer ' + os.environ['GITHUB_TOKEN'], 'Accept': 'application/vnd.github+json'},
                                 method=methode)
    return json.load(urllib.request.urlopen(req, timeout=60))


def lesen(vid):
    f = gh(f'/contents/videos/{vid}/meta.json?ref=studio')
    return json.loads(base64.b64decode(f['content'])), f['sha']


def speichern(vid, **neu):
    m, sha = lesen(vid); m.update(neu)
    gh(f'/contents/videos/{vid}/meta.json', {'message': f"{vid}: {m['status']}", 'branch': 'studio', 'sha': sha,
       'content': base64.b64encode(json.dumps(m, ensure_ascii=False, indent=1).encode()).decode()}, 'PUT')
    return m


def push(titel, text):
    th = os.environ.get('NTFY_TOPIC')
    if not th: return
    try:
        req = urllib.request.Request('https://ntfy.sh/' + th, text.encode(),
                                     {'Title': titel.encode('ascii', 'ignore').decode()})
        urllib.request.urlopen(req, timeout=15)
    except Exception as e:
        print('Push fehlgeschlagen:', e)


def aufraeumen(vid):
    """Nach erfolgreichem Upload: große Dateien aus der Cloud löschen. Das Original bleibt auf dem Mac."""
    try:
        subprocess.run(['gh', 'release', 'delete', f'video-{vid}', '--cleanup-tag', '-y'], check=True)
        f = gh(f'/contents/videos/{vid}/preview.mp4?ref=studio')
        gh(f'/contents/videos/{vid}/preview.mp4', {'message': f'{vid}: Vorschau gelöscht', 'branch': 'studio', 'sha': f['sha']}, 'DELETE')
    except Exception as e:
        print('Aufräumen fehlgeschlagen:', e)


def main(vid):
    if not re.fullmatch(r'[\w\-]+', vid): sys.exit('Ungültige ID.')
    m, _ = lesen(vid)
    grund = pruefen(m)
    if grund: sys.exit('Nicht hochgeladen: ' + grund)
    if os.environ.get('TROCKEN'): print('Prüfung bestanden (Trockenlauf).'); return

    import youtube as YT
    client = {'installed': {'client_id': os.environ['YT_CLIENT_ID'], 'client_secret': os.environ['YT_CLIENT_SECRET']}}
    YT.save_client(json.dumps(client))
    YT._save({'refresh_token': os.environ['YT_REFRESH_TOKEN'], 'expires_at': 0, 'verbunden_am': time.time()})
    speichern(vid, status='hochladen', upload={'fehler': None})
    try:
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(['gh', 'release', 'download', f'video-{vid}', '-D', tmp], check=True)
            thumb = os.path.join(tmp, 'vorschaubild.jpg')
            meta = {'title': m['titel'], 'description': m.get('beschreibung', ''), 'tags': m.get('tags', []),
                    'madeForKids': m['fuerKinder'], 'synthetic': m.get('synthetisch', False),
                    'thumbnail': thumb if os.path.exists(thumb) else None}
            if m.get('termin'):
                meta['publishAt'] = dt.datetime.fromisoformat(m['termin'].replace('Z', '+00:00')).astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
            yid = YT.upload(os.path.join(tmp, 'video.mp4'), meta)
    except Exception as e:
        speichern(vid, status='fehler', upload={'fehler': str(e)[:500]})
        push('Upload fehlgeschlagen', f"{m['titel']}: {str(e)[:200]}")
        raise
    speichern(vid, status='hochgeladen', upload={'youtubeId': yid, 'fehler': None,
                                                 'zeit': dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')})
    aufraeumen(vid)
    push('Hochgeladen', f"{m['titel']} ist auf YouTube (privat{', mit Termin' if m.get('termin') else ''}).")


if __name__ == '__main__':
    main(sys.argv[1])
