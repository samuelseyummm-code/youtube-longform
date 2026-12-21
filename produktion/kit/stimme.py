"""Stimme für ein Langvideo fertig machen (Baukasten @SchwarzeEpochen).

Eingabe im Videoordner:  audio/stimme_roh.wav (ganzes Skript, eine Gemini-Anfrage), audio/saetze.txt (ein Satz pro Zeile),
                         optional audio/patch_<i>.wav (einzelner Satz i neu erzeugt, ersetzt die Stelle im Rohton),
                         optional audio/kapitel.json  {"start": [Satznummern, mit denen ein Kapitel beginnt]}
Ausgabe:                 audio/stimme.wav (24 kHz mono), audio/woerter.json (Wort- und Satzzeiten, Kapitelstarts)
Aufruf:  ~/Developer/whisperx-venv/bin/python produktion/kit/stimme.py produktion/01_pyramide [--tempo 0.93]
Wortzeiten per CTC-Zwangsausrichtung (torchaudio wav2vec2 ASR, lokal)."""
import json, os, re, subprocess, sys, wave
import numpy as np, torch, torchaudio

SR = 24000
PAUSE, KAPITEL_PAUSE, LEAD, TAIL = 0.45, 1.6, 0.8, 3.0
EINS = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
ZEHN = 'x x twenty thirty forty fifty sixty seventy eighty ninety'.split()


def zwei(n):
    return EINS[n] if n < 20 else ZEHN[n // 10] + ('' if n % 10 == 0 else ' ' + EINS[n % 10])


def zahl(m):
    n = int(m.group()); 
    if 1000 <= n <= 2999 and len(m.group()) == 4:            # Jahreszahl: 2560 -> twenty five sixty, 2013 -> twenty thirteen
        a, b = divmod(n, 100)
        return zwei(a) + ' ' + ('hundred' if b == 0 else ('oh ' + EINS[b] if b < 10 else zwei(b)))
    if n < 100: return zwei(n)
    if n < 1000:                                                # dreistellige Jahreszahl: 753 -> seven fifty three, 509 -> five oh nine
        a, b = divmod(n, 100)
        return EINS[a] + ' ' + ('hundred' if b == 0 else ('oh ' + EINS[b] if b < 10 else zwei(b)))
    raise ValueError(f'Zahl {n} bitte ausschreiben')


def norm(s):
    s = re.sub(r'\bBC\b', 'b c', s); s = re.sub(r'\bAD\b', 'a d', s)
    s = re.sub(r'\d+', zahl, s).replace('-', ' ')
    return [w for w in re.sub(r"[^a-z' ]", ' ', s.lower()).split() if w.strip("'")]


def lesen(p):
    with wave.open(p) as w:
        assert w.getframerate() == SR
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def schreiben(p, y):
    with wave.open(p, 'w') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())


B = torchaudio.pipelines.WAV2VEC2_ASR_BASE_960H
M = B.get_model().eval(); LAB = B.get_labels(); IDX = {c: i for i, c in enumerate(LAB)}


def ausrichten(a, woerter):
    """Gibt (start, ende) in Sekunden je Wort zurück."""
    x = torchaudio.functional.resample(torch.tensor(a)[None], SR, 16000)
    em = []
    with torch.inference_mode():
        for i in range(0, x.shape[1], 16000 * 20):
            e, _ = M(x[:, i:i + 16000 * 20]); em.append(torch.log_softmax(e, -1))
    em = torch.cat(em, 1)
    ziel = []; grenzen = []
    for w in woerter:
        s = len(ziel); ziel += [IDX[c.upper()] for c in w if c.upper() in IDX]; grenzen.append((s, len(ziel))); ziel.append(IDX['|'])
    ziel = ziel[:-1]
    ali, _ = torchaudio.functional.forced_align(em, torch.tensor([ziel], dtype=torch.int32), blank=0)
    ali = ali[0].tolist(); sek = x.shape[1] / 16000 / em.shape[1]
    # Frame je Zielzeichen: erstes und letztes Auftreten
    pos, k, prev = [[None, None] for _ in ziel], -1, 0
    for f, t in enumerate(ali):
        if t != 0 and (t != prev or k < 0 or ziel[k] != t):
            if k + 1 < len(ziel) and ziel[k + 1] == t: k += 1; pos[k][0] = f
        if t != 0 and k >= 0 and ziel[k] == t: pos[k][1] = f
        prev = t
    return [(pos[s][0] * sek, (pos[e - 1][1] + 1) * sek) for s, e in grenzen]


def main(ordner, tempo):
    A = os.path.join(ordner, 'audio')
    saetze = [l.strip() for l in open(os.path.join(A, 'saetze.txt')) if l.strip()]
    kap = set(json.load(open(os.path.join(A, 'kapitel.json')))['start']) if os.path.exists(os.path.join(A, 'kapitel.json')) else set()
    roh = lesen(os.path.join(A, 'stimme_roh.wav'))
    wl = [norm(s) for s in saetze]; flach = [w for s in wl for w in s]
    zeiten = ausrichten(roh, flach)
    # Satzgrenzen in der Mitte der Stille zwischen zwei Sätzen
    i, satz_rng = 0, []
    for s in wl: satz_rng.append((zeiten[i][0], zeiten[i + len(s) - 1][1])); i += len(s)
    schnitte = [0.0] + [(satz_rng[k][1] + satz_rng[k + 1][0]) / 2 for k in range(len(saetze) - 1)] + [len(roh) / SR]
    stuecke = []
    for k in range(len(saetze)):
        p = os.path.join(A, f'patch_{k}.wav')
        if os.path.exists(p):
            a = lesen(p); print('Satz', k, 'ersetzt durch', os.path.basename(p))
        else:
            a = roh[int(schnitte[k] * SR):int(schnitte[k + 1] * SR)]
        # Stille am Rand kürzen (Schwelle -45 dB), 60 ms Rand lassen
        lo = np.where(np.abs(a) > 10 ** (-45 / 20))[0]
        a = a[max(0, lo[0] - int(.06 * SR)):lo[-1] + int(.06 * SR)] if len(lo) else a
        f = np.minimum(1, np.minimum(np.arange(len(a)), np.arange(len(a))[::-1]) / (0.01 * SR)); stuecke.append(a * f)
    teile = [np.zeros(int(LEAD * SR), np.float32)]
    for k, a in enumerate(stuecke):
        if k: teile.append(np.zeros(int((KAPITEL_PAUSE if k in kap else PAUSE) * tempo * SR), np.float32))
        teile.append(a)
    teile.append(np.zeros(int(TAIL * tempo * SR), np.float32))
    y = np.concatenate(teile)
    tmp = os.path.join(A, '_zwischen.wav'); schreiben(tmp, y)
    aus = os.path.join(A, 'stimme.wav')
    if abs(tempo - 1) > 1e-3:
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-af', f'atempo={tempo}', '-ar', str(SR), '-ac', '1', aus], check=True); os.remove(tmp)
    else: os.replace(tmp, aus)
    # Endgültige Wortzeiten am fertigen Ton neu ausrichten
    y = lesen(aus); zeiten = ausrichten(y, flach)
    woerter, i = [], 0
    for k, s in enumerate(saetze):
        anzeige = s.split(); n = len(wl[k])
        # gesprochene Tokens den Anzeigewörtern zuordnen (Zahlen werden zu mehreren Tokens)
        tok = [len(norm(w)) for w in anzeige]; j = i
        for w, c in zip(anzeige, tok):
            if c == 0: continue
            woerter.append({'word': w, 'start': round(zeiten[j][0], 3), 'end': round(zeiten[j + c - 1][1], 3), 'satz': k}); j += c
        assert j - i == n, (k, s); i += n
    sz = [{'nr': k, 'text': s, 'start': min(w['start'] for w in woerter if w['satz'] == k), 'end': max(w['end'] for w in woerter if w['satz'] == k)} for k, s in enumerate(saetze)]
    dauer = round(len(y) / SR, 3)
    json.dump({'dauer': dauer, 'stimme': 'Gemini Algenib', 'tempo': tempo, 'kapitelStart': sorted(kap), 'saetze': sz, 'woerter': woerter},
              open(os.path.join(A, 'woerter.json'), 'w'), indent=1, ensure_ascii=False)
    print('Dauer', dauer, 's =', round(dauer / 60, 2), 'min | Wörter', len(woerter), '| Sätze', len(saetze))


if __name__ == '__main__':
    a = sys.argv[1:]
    main(a[0], float(a[a.index('--tempo') + 1]) if '--tempo' in a else 1.0)
