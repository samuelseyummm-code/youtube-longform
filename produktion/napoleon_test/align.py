"""Wortgenaue Zeiten: jedes Wort wird einzeln mit derselben Stimme synthetisiert,
aneinandergehängt und per DTW (Log-Mel) auf den ganzen Satz gelegt (Prinzip wie aeneas).
Danach werden die Sätze mit Pausen zur Sprachspur zusammengesetzt.
Ausgabe: audio/stimme.wav, audio/woerter.json"""
import json, re, wave
import numpy as np

SR = 22050
HOP = int(SR * 0.01)
WIN = int(SR * 0.025)
# Pause VOR dem jeweiligen Satz (s). Längere Pausen vor Schlüsselsätzen.
LEAD = 1.0
PAUSE = [0, .45, .45, .55, .75, .9, .45, .45, .8, .55]
TAIL = 2.8


def read(p):
    import subprocess
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).astype(np.float64)


def trim(x, thr=0.01):
    e = np.convolve(np.abs(x), np.ones(220) / 220, 'same')
    idx = np.where(e > thr)[0]
    return (idx[0], idx[-1] + 1) if len(idx) else (0, len(x))


def mel_fb(n=40, nfft=1024):
    f = np.linspace(0, SR / 2, nfft // 2 + 1)
    mel = lambda h: 2595 * np.log10(1 + h / 700)
    imel = lambda m: 700 * (10 ** (m / 2595) - 1)
    pts = imel(np.linspace(mel(60), mel(8000), n + 2))
    fb = np.zeros((n, len(f)))
    for i in range(n):
        l, c, r = pts[i:i + 3]
        fb[i] = np.clip(np.minimum((f - l) / (c - l), (r - f) / (r - c)), 0, None)
    return fb


FB = mel_fb()


def feats(x):
    x = np.pad(x, (WIN, WIN))
    n = 1 + (len(x) - WIN) // HOP
    fr = np.stack([x[i * HOP:i * HOP + WIN] for i in range(n)]) * np.hanning(WIN)
    sp = np.abs(np.fft.rfft(fr, 1024)) ** 2
    m = np.log(sp @ FB.T + 1e-8)
    m -= m.mean(0); m /= m.std(0) + 1e-6
    return m


def dtw(a, b):
    an = a / np.linalg.norm(a, axis=1, keepdims=True)
    bn = b / np.linalg.norm(b, axis=1, keepdims=True)
    C = 1 - an @ bn.T
    N, M = C.shape
    D = np.full((N + 1, M + 1), np.inf); D[0, 0] = 0
    for i in range(1, N + 1):
        ci = C[i - 1]
        for j in range(1, M + 1):
            D[i, j] = ci[j - 1] + min(D[i - 1, j - 1], D[i - 1, j], D[i, j - 1])
    i, j = N, M; path = []
    while i > 0 and j > 0:
        path.append((i - 1, j - 1))
        k = np.argmin([D[i - 1, j - 1], D[i - 1, j], D[i, j - 1]])
        if k == 0: i, j = i - 1, j - 1
        elif k == 1: i -= 1
        else: j -= 1
    return path[::-1]


def main():
    saetze = [l for l in open('audio/saetze.txt').read().split('\n') if l]
    wlist = [l for l in open('audio/woerter/liste.txt').read().split('\n') if l]
    out, track, t, wi = [], [np.zeros(int(LEAD * SR))], LEAD, 0
    for si, s in enumerate(saetze):
        if si: track.append(np.zeros(int(PAUSE[si] * SR))); t += PAUSE[si]
        full = read(f'audio/satz_{si}.wav')
        a0, a1 = trim(full); full = full[a0:a1]
        disp = s.split()
        ref, bounds = [], []
        pos = 0
        for _ in disp:
            w = read(f'audio/woerter/satz_{wi}.wav'); b0, b1 = trim(w); w = w[b0:b1]
            bounds.append((pos, pos + len(w))); ref.append(w); pos += len(w); wi += 1
        F1, F2 = feats(np.concatenate(ref)), feats(full)
        path = dtw(F1, F2)
        m = {}
        for i, j in path: m.setdefault(i, []).append(j)
        for (b0, b1), word in zip(bounds, disp):
            i0, i1 = b0 // HOP, min(b1 // HOP, len(F1) - 1)
            s0 = min(m.get(i0, [0])) * HOP / SR
            s1 = max(m.get(i1, [len(F2) - 1])) * HOP / SR
            out.append({'word': word, 'start': round(t + s0, 3), 'end': round(t + s1, 3), 'satz': si})
        track.append(full); t += len(full) / SR
    track.append(np.zeros(int(TAIL * SR))); t += TAIL
    y = np.concatenate(track)
    with wave.open('audio/stimme.wav', 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    json.dump({'dauer': round(t, 3), 'woerter': out}, open('audio/woerter.json', 'w'), indent=1)
    print('Dauer', round(t, 2), 'Wörter', len(out))


if __name__ == '__main__':
    main()
