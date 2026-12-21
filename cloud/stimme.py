"""Stimme in der Cloud erzeugen und prüfen. Läuft in GitHub Actions (Workflow "Stimme").
Aufruf: python cloud/stimme.py <ordner>
1. Rohstimme aus dem privaten Release "roh-<ordner>" holen, sonst EINE Gemini-Anfrage (ganzes Skript) und ins Release legen.
2. kit/stimme.py (Schnitt, Tempo 0.93, Wortzeiten).
3. Jeden Satz per Spracherkennung mit dem Text vergleichen. Schlechte Sätze (höchstens 3) einzeln neu erzeugen
   (patch_<i>.wav, ebenfalls ins Release), dann noch einmal schneiden.
Ergebnis im Ordner: audio/woerter.json und audio/stimme_pruefung.json (werden committet)."""
import difflib, json, os, subprocess, sys, wave
import numpy as np, torch, torchaudio

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROD = os.path.join(WURZEL, 'produktion')
sys.path.insert(0, PROD)
import gemini_tts as G
import importlib.util as _iu
_sp = _iu.spec_from_file_location('kit_stimme', os.path.join(PROD, 'kit', 'stimme.py')); S = _iu.module_from_spec(_sp); _sp.loader.exec_module(S)

STIMME, MODELL, TEMPO = 'Algenib', 'gemini-2.5-flash-preview-tts', '0.93'
GRENZE, MAX_PATCHES = 0.72, 3


def release_laden(tag, ziel):
    return subprocess.run(['gh', 'release', 'download', tag, '-D', ziel, '--clobber'], capture_output=True).returncode == 0


def release_ablegen(tag, *dateien):
    if subprocess.run(['gh', 'release', 'view', tag], capture_output=True).returncode:
        subprocess.run(['gh', 'release', 'create', tag, *dateien, '--title', f'Rohstimme {tag[4:]}', '--notes', 'Gemini-Rohton (privat)'], check=True)
    else:
        subprocess.run(['gh', 'release', 'upload', tag, *dateien, '--clobber'], check=True)


def schneiden(d):
    subprocess.run([sys.executable, os.path.join(PROD, 'kit', 'stimme.py'), d, '--tempo', TEMPO], check=True)


def pruefen(d):
    """Ähnlichkeit (0..1) zwischen erkanntem und geschriebenem Text, je Satz."""
    A = os.path.join(d, 'audio')
    sz = json.load(open(os.path.join(A, 'woerter.json')))['saetze']
    with wave.open(os.path.join(A, 'stimme.wav')) as w:
        sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    B = torchaudio.pipelines.WAV2VEC2_ASR_BASE_960H; m = B.get_model(); lab = B.get_labels()
    erg = []
    for s in sz:
        seg = x[max(0, int((s['start'] - .25) * sr)):int((s['end'] + .25) * sr)]
        t = torchaudio.functional.resample(torch.from_numpy(seg.copy())[None], sr, 16000)
        with torch.inference_mode(): em, _ = m(t)
        ids = em[0].argmax(-1).tolist(); prev, o = None, ''
        for k in ids:
            if k != prev and k != 0: o += lab[k]
            prev = k
        gehoert = o.replace('|', ' ').lower().split()
        soll = S.norm(s['text'])
        erg.append({'nr': s['nr'], 'aehnlich': round(difflib.SequenceMatcher(None, ' '.join(soll), ' '.join(gehoert)).ratio(), 2),
                    'text': s['text'], 'gehoert': ' '.join(gehoert)})
    return erg


def main(vid):
    d = os.path.join(PROD, vid); A = os.path.join(d, 'audio'); tag = f'roh-{vid}'
    roh = os.path.join(A, 'stimme_roh.wav')
    anfragen = 0
    if not release_laden(tag, A) or not os.path.exists(roh):
        G.tts(open(os.path.join(A, 'saetze.txt')).read(), STIMME, roh, MODELL); anfragen += 1
        release_ablegen(tag, roh)
    schneiden(d)
    erg = pruefen(d)
    schlecht = sorted((e for e in erg if e['aehnlich'] < GRENZE), key=lambda e: e['aehnlich'])[:MAX_PATCHES]
    if schlecht:
        saetze = [l.strip() for l in open(os.path.join(A, 'saetze.txt')) if l.strip()]
        neu = []
        for e in schlecht:
            p = os.path.join(A, f"patch_{e['nr']}.wav")
            G.tts(saetze[e['nr']], STIMME, p, MODELL); anfragen += 1; neu.append(p)
        release_ablegen(tag, *neu)
        schneiden(d); erg = pruefen(d)
    offen = [e for e in erg if e['aehnlich'] < GRENZE]
    dauer = json.load(open(os.path.join(A, 'woerter.json')))['dauer']
    json.dump({'dauer': dauer, 'geminiAnfragen': anfragen, 'grenze': GRENZE, 'neuErzeugt': [e['nr'] for e in schlecht],
               'nochAuffaellig': offen, 'alle': [{k: e[k] for k in ('nr', 'aehnlich')} for e in erg]},
              open(os.path.join(A, 'stimme_pruefung.json'), 'w'), indent=1, ensure_ascii=False)
    print(f'Dauer {dauer:.1f} s, Gemini-Anfragen {anfragen}, neu erzeugt {len(schlecht)}, noch auffällig {len(offen)}')


if __name__ == '__main__':
    main(sys.argv[1])
