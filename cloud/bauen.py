"""Baut ein Video komplett (Stimme, Bild, Ton) ohne den Mac. Läuft in GitHub Actions.
Aufruf: python cloud/bauen.py <ordner> [--test]
Braucht im Ordner produktion/<ordner>/: audio/saetze.txt, render.py, ton.py, video.json.
Mit --test wird nichts in die Studio-App gelegt, das Ergebnis bleibt nur als Workflow-Datei."""
import json, os, subprocess, sys, time

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROD = os.path.join(WURZEL, 'produktion')


def run(*a, **k):
    start = time.time()
    subprocess.run(a, check=True, **k)
    print(f'>> {" ".join(os.path.basename(x) for x in a[1:3])}: {time.time() - start:.0f} s', flush=True)


def laden(release, ziel):
    """Dateien aus einem privaten Release holen; False, wenn es ihn nicht gibt."""
    os.makedirs(ziel, exist_ok=True)
    return subprocess.run(['gh', 'release', 'download', release, '-D', ziel, '--clobber']).returncode == 0


def musik_laden():
    """Pixabay-Musik liegt verschlüsselt im Release "musik-verschluesselt" (das Repo ist öffentlich,
    die Lizenz erlaubt keine Weitergabe der Dateien). Schlüssel: Secret MUSIK_SCHLUESSEL."""
    ziel = os.path.join(PROD, 'sounds', 'pixabay'); tmp = os.path.join(WURZEL, '_musik')
    if not laden('musik-verschluesselt', tmp): sys.exit('Release "musik-verschluesselt" fehlt.')
    if not os.environ.get('MUSIK_SCHLUESSEL'): sys.exit('Secret MUSIK_SCHLUESSEL fehlt.')
    os.makedirs(ziel, exist_ok=True)
    roh = subprocess.run(['openssl', 'enc', '-d', '-aes-256-cbc', '-pbkdf2', '-in', os.path.join(tmp, 'musik.tar.enc'),
                          '-pass', 'env:MUSIK_SCHLUESSEL'], check=True, capture_output=True).stdout
    subprocess.run(['tar', '-x', '-C', ziel], input=roh, check=True)


def sfx_laden():
    """Soundeffekte-Sammlung (CC0 von Freesound, geprüft) aus dem Release "sfx-cc0"."""
    tmp = os.path.join(WURZEL, '_musik')
    if not laden('sfx-cc0', tmp): sys.exit('Release "sfx-cc0" fehlt.')
    subprocess.run(['tar', '-xzf', os.path.join(tmp, 'sfx.tar.gz'), '-C', os.path.join(PROD, 'sounds')], check=True)


def main(vid, test):
    d = os.path.join(PROD, vid)
    audio = os.path.join(d, 'audio')
    v = json.load(open(os.path.join(d, 'video.json')))
    if not test and v.get('status') in ('hochladen', 'hochgeladen'): sys.exit('Dieses Video ist schon auf YouTube.')
    musik_laden()
    sfx_laden()

    # Stimme: vorhandene Rohaufnahme (Release "roh-<ordner>") oder eine neue Gemini-Anfrage
    roh = os.path.join(audio, 'stimme_roh.wav')
    if not os.path.exists(roh) and not laden(f'roh-{vid}', audio):
        sys.path.insert(0, PROD)
        import gemini_tts as G
        G.tts(open(os.path.join(audio, 'saetze.txt')).read(), 'Algenib', roh, 'gemini-2.5-flash-preview-tts')

    py = sys.executable
    run(py, os.path.join(PROD, 'kit', 'stimme.py'), d, '--tempo', '0.93')
    run(py, os.path.join(d, 'render.py'), '--jobs', str(os.cpu_count()))
    run(py, os.path.join(d, 'ton.py'))
    if os.path.exists(os.path.join(audio, 'effekte.json')):   # Effekte passend zum Satz, Abwechslung (ab Video 3)
        run(py, os.path.join(PROD, 'sounds', 'sfx_pruefen.py'), d)
    video = os.path.join(d, 'video.mp4')
    run('ffmpeg', '-v', 'error', '-y', '-i', os.path.join(d, 'bild.mp4'), '-i', os.path.join(audio, 'mix.wav'),
        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', video)
    if os.path.exists(os.path.join(d, 'vorschaubild.py')): run(py, os.path.join(d, 'vorschaubild.py'))
    if test: return print('Test fertig:', video)
    v.update(status='pruefen', datei='video.mp4', fuerKinder=False)
    json.dump(v, open(os.path.join(d, 'video.json'), 'w'), ensure_ascii=False, indent=1)
    run(py, os.path.join(WURZEL, 'cloud', 'hochladen_in_cloud.py'), vid)


if __name__ == '__main__':
    main(sys.argv[1], '--test' in sys.argv)
