"""Wortzeiten für die Gemini-Stimme (Algenib) mit whisperx-Alignment (wav2vec2, Englisch).
Eingabe: audio/gemini/satz_i.wav, audio/saetze.txt
Ausgabe: audio/stimme.wav (24 kHz) und audio/woerter.json (gleiches Format wie align.py)."""
import json, wave
import numpy as np
import whisperx

SR = 24000
LEAD, TAIL = 1.0, 2.8
PAUSE = [0, .45, .45, .55, .75, .9, .45, .45, .8, .55]
# Zahlen so schreiben, wie sie gesprochen werden (wav2vec2 kennt nur Buchstaben)
GESPROCHEN = {'1812.': 'eighteen twelve.'}


def read(p):
    with wave.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


model, meta = whisperx.load_align_model(language_code='en', device='cpu')
saetze = [l for l in open('audio/saetze.txt').read().split('\n') if l]
out, track, t = [], [np.zeros(int(LEAD * SR), np.float32)], LEAD
for si, s in enumerate(saetze):
    if si: track.append(np.zeros(int(PAUSE[si] * SR), np.float32)); t += PAUSE[si]
    a = read(f'audio/gemini/satz_{si}.wav')
    disp = s.split()
    spoken, owner = [], []
    for k, w in enumerate(disp):
        for tok in GESPROCHEN.get(w, w).split(): spoken.append(tok); owner.append(k)
    a16 = np.interp(np.arange(0, len(a), SR / 16000), np.arange(len(a)), a).astype(np.float32)
    res = whisperx.align([{'start': 0.0, 'end': len(a) / SR, 'text': ' '.join(spoken)}], model, meta, a16, 'cpu', return_char_alignments=False)
    ws = res['word_segments']
    assert len(ws) == len(spoken), (si, len(ws), len(spoken))
    st = [w.get('start') for w in ws]; en = [w.get('end') for w in ws]
    for k, word in enumerate(disp):
        idx = [i for i, o in enumerate(owner) if o == k]
        s0 = next((st[i] for i in idx if st[i] is not None), None); s1 = next((en[i] for i in reversed(idx) if en[i] is not None), None)
        out.append({'word': word, 'start': None if s0 is None else round(t + s0, 3), 'end': None if s1 is None else round(t + s1, 3), 'satz': si})
    track.append(a); t += len(a) / SR
track.append(np.zeros(int(TAIL * SR), np.float32)); t += TAIL
# Lücken (falls ein Wort keine Zeit bekam) zwischen den Nachbarn auffüllen
for i, w in enumerate(out):
    if w['start'] is None: w['start'] = out[i - 1]['end'] if i else LEAD
    if w['end'] is None: w['end'] = next((x['start'] for x in out[i + 1:] if x['start'] is not None), w['start'] + .3)
y = np.concatenate(track)
with wave.open('audio/stimme.wav', 'w') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
json.dump({'dauer': round(t, 3), 'stimme': 'Gemini Algenib', 'woerter': out}, open('audio/woerter.json', 'w'), indent=1)
print('Dauer', round(t, 2), 'Wörter', len(out))
