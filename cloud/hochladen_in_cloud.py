"""Am Mac: ein fertiges Video in die Cloud legen. Danach kann der Laptop aus sein.
Aufruf: python3 cloud/hochladen_in_cloud.py 01_pyramide
- volle Videodatei und Vorschaubild -> privates Release "video-<id>"
- kleine Vorschau (720p), Texte und Skript -> Zweig "studio"
Lädt nichts zu YouTube."""
import json, os, shutil, subprocess, sys, tempfile

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(*a, **k):
    return subprocess.run(a, check=True, **k)


def main(vid):
    quelle = os.path.join(WURZEL, 'produktion', vid)
    pfad = os.path.join(quelle, 'video.json')
    v = json.load(open(pfad))
    if v.get('status') in ('hochladen', 'hochgeladen'): sys.exit('Ist schon auf YouTube.')
    video = os.path.join(quelle, v.get('datei', 'video.mp4'))
    url = run('git', '-C', WURZEL, 'remote', 'get-url', 'origin', capture_output=True, text=True).stdout.strip()
    repo = url.split('github.com')[1].strip(':/').removesuffix('.git')
    with tempfile.TemporaryDirectory() as tmp:
        rel = os.path.join(tmp, 'rel'); os.makedirs(rel)
        shutil.copy(video, os.path.join(rel, 'video.mp4'))
        if v.get('vorschaubild'): shutil.copy(os.path.join(quelle, v['vorschaubild']), os.path.join(rel, 'vorschaubild.jpg'))
        vorschau = os.path.join(tmp, 'preview.mp4')
        run('ffmpeg', '-v', 'error', '-i', video, '-vf', 'scale=1280:-2', '-c:v', 'libx264', '-crf', '28', '-maxrate', '1400k',
            '-bufsize', '2800k', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', vorschau)
        if os.path.getsize(vorschau) > 95e6: sys.exit('Vorschau ist größer als 95 MB.')
        dauer = float(run('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', video,
                          capture_output=True, text=True).stdout)

        dateien = [os.path.join(rel, f) for f in os.listdir(rel)]
        tag = f'video-{vid}'
        if subprocess.run(['gh', 'release', 'view', tag, '-R', repo], capture_output=True).returncode:
            run('gh', 'release', 'create', tag, *dateien, '-R', repo, '--title', v['titel'], '--notes', 'Videodatei für den Upload')
        else:
            run('gh', 'release', 'upload', tag, *dateien, '-R', repo, '--clobber')

        daten = os.path.join(tmp, 'studio')
        da = subprocess.run(['git', 'clone', '-q', '--depth', '1', '--branch', 'studio', url, daten], capture_output=True).returncode == 0
        if da:
            alt = run('git', '-C', daten, 'rev-parse', 'HEAD', capture_output=True, text=True).stdout.strip()
        else:
            os.makedirs(daten); run('git', '-C', daten, 'init', '-q'); run('git', '-C', daten, 'remote', 'add', 'origin', url); alt = ''
        for name in os.listdir(os.path.join(daten, 'videos')) if os.path.isdir(os.path.join(daten, 'videos')) else []:
            alt_meta = os.path.join(daten, 'videos', name, 'meta.json')
            alte_vorschau = os.path.join(daten, 'videos', name, 'preview.mp4')
            if os.path.exists(alte_vorschau) and json.load(open(alt_meta)).get('status') == 'hochgeladen': os.remove(alte_vorschau)
        ziel = os.path.join(daten, 'videos', vid); os.makedirs(ziel, exist_ok=True)
        shutil.copy(vorschau, os.path.join(ziel, 'preview.mp4'))
        if v.get('vorschaubild'): shutil.copy(os.path.join(quelle, v['vorschaubild']), os.path.join(ziel, 'thumb.jpg'))
        skript = os.path.join(quelle, 'skript.md')
        if os.path.exists(skript): shutil.copy(skript, os.path.join(ziel, 'skript.md'))
        meta = {k: v.get(k) for k in ('titel', 'beschreibung', 'tags', 'termin', 'fuerKinder', 'synthetisch')}
        meta.update(fuerKinder=False, status='pruefen', checkliste={}, upload={}, dauer=round(dauer), vorschauMB=round(os.path.getsize(vorschau) / 1e6))
        json.dump(meta, open(os.path.join(ziel, 'meta.json'), 'w'), ensure_ascii=False, indent=1)
        # Ein einziger Commit, damit alte Vorschauen den Speicher nicht füllen.
        run('git', '-C', daten, 'checkout', '-q', '--orphan', 'neu')
        run('git', '-C', daten, 'add', '-A')
        run('git', '-C', daten, 'commit', '-qm', f'Studio-Daten ({vid})')
        run('git', '-C', daten, 'push', '-q', f'--force-with-lease=studio:{alt}', 'origin', 'HEAD:studio')

    v['status'] = 'cloud'
    json.dump(v, open(pfad, 'w'), ensure_ascii=False, indent=1)
    print(f'{vid} liegt in der Cloud. Freigeben jetzt nur noch in der Cloud-App.')


if __name__ == '__main__':
    main(sys.argv[1])
