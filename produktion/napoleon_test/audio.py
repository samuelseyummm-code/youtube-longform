"""Tonspur: eigene Musik und Geräusche (vollständig synthetisiert, keine fremden Samples
-> Lizenz geklärt: eigenes Werk des Kanals). Mischung nach STIL.md:
Stimme -6 dB (Spitze), Musik unter der Stimme ca. -23 dB (RMS), Geräusche -10 dB (Spitze).
Ausgabe: audio/mix.wav (48 kHz, Stereo)"""
import math, subprocess
import numpy as np
from scipy.signal import fftconvolve, resample_poly, butter, sosfilt
import render as R

SR = 48000
N = int(R.DUR * SR) + SR
rng = np.random.default_rng(7)
T = lambda s: int(s * SR)
db = lambda x: 10 ** (x / 20)


def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)


def env(n, a, r):
    e = np.ones(n); a, r = min(T(a), n // 2), min(T(r), n // 2)
    if a: e[:a] = np.linspace(0, 1, a) ** 2
    if r: e[-r:] = np.linspace(1, 0, r) ** 2
    return e


def note(m): return 440 * 2 ** ((m - 69) / 12)


NOTE = {'C': 0, 'Db': 1, 'D': 2, 'Eb': 3, 'E': 4, 'F': 5, 'Gb': 6, 'G': 7, 'Ab': 8, 'A': 9, 'Bb': 10, 'B': 11}


def m(name):  # 'D2' -> midi
    return 12 * (int(name[-1]) + 1) + NOTE[name[:-1]]


def add(buf, sig, at, pan=0.):
    i = T(at); j = min(len(buf), i + len(sig))
    if j <= i: return
    if sig.ndim == 2: buf[i:j] += sig[:j - i]; return
    l, r = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
    buf[i:j, 0] += sig[:j - i] * l * 1.414; buf[i:j, 1] += sig[:j - i] * r * 1.414


def reverb(x, sec=2.6, mix=.35, seed=1):
    r = np.random.default_rng(seed); n = T(sec)
    ir = r.normal(0, 1, (n, 2)) * np.exp(-np.linspace(0, 7, n))[:, None]
    ir = lp(ir.T, 5000).T
    wet = np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in range(2)], 1)
    wet *= np.sqrt((x ** 2).mean() / max((wet ** 2).mean(), 1e-12))
    return x * (1 - mix) + wet * mix


# ======================= Musik =======================
def pad(chord, at, dur, amp=1., bright=6., trem=0., det=.12):
    n = T(dur); t = np.arange(n) / SR; out = np.zeros((n, 2))
    for k, nm in enumerate(chord):
        f0 = note(m(nm))
        for ch, d in ((0, -det), (1, det)):
            f = f0 * 2 ** (d / 12 * .1)
            s = sum(np.sin(2 * np.pi * f * h * t + rng.uniform(0, 6)) / h * math.exp(-h / bright) for h in range(1, 14) if f * h < 9000)
            out[:, ch] += s
    out *= env(n, min(2.2, dur / 3), min(2.5, dur / 3))[:, None] * amp / len(chord)
    if trem: out *= (1 - .35 * (.5 + .5 * np.sin(2 * np.pi * trem * t)))[:, None]
    return out


def piano(nm, at, buf, amp=.5, pan=0.):
    f = note(m(nm)); n = T(4); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * h * t) * math.exp(-h * .7) * np.exp(-t * (1.2 + h * .6)) for h in range(1, 8))
    s *= np.minimum(1, t / .004)
    add(buf, s * amp, at, pan)


def timpani(at, buf, amp=1., f=58):
    n = T(2.5); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * (f * t + 8 * (1 - np.exp(-t * 20)) / 20)) * np.exp(-t * 2.2)
    s += lp(rng.normal(0, 1, n), 400) * np.exp(-t * 25) * .5
    add(buf, s * amp, at)


def shimmer(at, dur, buf, amp=.25):
    n = T(dur); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * note(m('A5')) * t * (1 + .003 * np.sin(2 * np.pi * 5 * t))) + .5 * np.sin(2 * np.pi * note(m('E6')) * t)
    add(buf, s * env(n, .4, 1.2) * amp, at, .2)


def musik():
    C = R.CUT; buf = np.zeros((N, 2))
    sc = [(C[i], C[i + 1]) for i in range(8)]
    # Szene 1: Dm dunkel
    add(buf, pad(['D2', 'A2', 'D3', 'F3'], 0, sc[0][1] + 1.5, 1.0, 4), 0)
    # Szene 2: Bb, Klavier-Motiv (Warten)
    add(buf, pad(['Bb1', 'F2', 'D3'], sc[1][0] - .5, sc[1][1] - sc[1][0] + 1.5, .9, 4), sc[1][0] - .5)
    for k, nm in enumerate(['A4', 'F4', 'D4', 'E4', 'F4']):
        piano(nm, sc[1][0] + .3 + k * .9, buf, .32, -.2)
    # Szene 3: Gm -> A, Marschpuls
    d3 = sc[2][1] - sc[2][0]
    add(buf, pad(['G2', 'D3', 'Bb3'], sc[2][0] - .3, d3 / 2 + 1, .9, 5), sc[2][0] - .3)
    add(buf, pad(['A2', 'E3', 'Db4'], sc[2][0] + d3 / 2 - .5, d3 / 2 + 1.5, .9, 5), sc[2][0] + d3 / 2 - .5)
    beat = 60 / 72
    x = sc[2][0] + .2
    while x < sc[3][0] - .2: timpani(x, buf, .35, 52); x += beat
    # Szene 4: Sturm, Tremolo
    add(buf, pad(['D2', 'A2', 'F3', 'A3', 'D4'], sc[3][0] - .3, sc[3][1] - sc[3][0] + .6, 1.15, 7, trem=7), sc[3][0] - .3)
    # Szene 5: Einfrieren - fast Stille, hoher Ton
    timpani(R.wort('hard', 4)['start'] - .05, buf, .9, 46)
    shimmer(sc[4][0], sc[4][1] - sc[4][0] + .5, buf)
    add(buf, pad(['D1', 'D2'], sc[4][0], sc[4][1] - sc[4][0] + .6, .7, 2), sc[4][0])
    # Szene 6: dünn
    add(buf, pad(['D3', 'F3'], sc[5][0] - .2, sc[5][1] - sc[5][0] + 1, .6, 4), sc[5][0] - .2)
    for k, nm in enumerate(['D4', 'C4', 'A3']): piano(nm, sc[5][0] + .4 + k * 1.0, buf, .25, .2)
    # Szene 7: Aufbau
    seq = [['D2', 'A2', 'D3', 'F3'], ['Bb1', 'F2', 'D3', 'F3'], ['F2', 'C3', 'F3', 'A3'], ['A1', 'E2', 'Db3', 'E3', 'A3']]
    d7 = (sc[6][1] - sc[6][0]) / 4
    for k, ch in enumerate(seq):
        add(buf, pad(ch, sc[6][0] + k * d7 - .4, d7 + 1.2, .9 + .1 * k, 5 + k), sc[6][0] + k * d7 - .4)
    x = sc[6][0] + .2; k = 0
    while x < sc[7][0] - .2: timpani(x, buf, .2 + .25 * (x - sc[6][0]) / (sc[7][0] - sc[6][0]), 50); x += 60 / 80
    # Szene 8: Finale bis Kapitelende
    seq = [['D2', 'A2', 'D3', 'F3', 'A3'], ['Bb1', 'F2', 'D3', 'F3', 'Bb3'], ['G1', 'D2', 'G2', 'Bb3', 'D4'], ['A1', 'E2', 'A2', 'Db4', 'E4']]
    d8 = (R.wort('Berezina', 9)['start'] - sc[7][0]) / 4
    for k, ch in enumerate(seq):
        add(buf, pad(ch, sc[7][0] + k * d8 - .4, d8 + 1.2, 1 + .12 * k, 6 + k, trem=6 if k == 3 else 0), sc[7][0] + k * d8 - .4)
    tb = R.wort('Berezina', 9)['start']
    timpani(tb - .02, buf, 1.0, 44)
    add(buf, pad(['D1', 'D2', 'A2', 'D3', 'F3', 'A3', 'D4'], tb - .1, R.DUR - tb + .8, 1.4, 8), tb - .1)
    buf = reverb(buf, 3.2, .4)
    return buf


# ======================= Geräusche =======================
def wind(at, dur, amp, buf, gust=.25):
    n = T(dur); x = rng.normal(0, 1, n)
    t = np.arange(n) / SR
    lfo = .6 + .4 * np.sin(2 * np.pi * gust * t + 1) * np.sin(2 * np.pi * gust * .37 * t)
    s = bp(x, 250, 900) * lfo + .5 * lp(x, 180) * lfo
    s *= env(n, 1.0, 1.0) * amp
    add(buf, s, at, -.3); add(buf, np.roll(s, 3000) * .8, at, .4)


def crackle(at, dur, amp, buf, rate=30, pan=0.):
    n = T(dur); s = lp(rng.normal(0, 1, n), 300) * .3
    for _ in range(int(rate * dur)):
        i = rng.integers(0, n - 400); L = rng.integers(40, 300)
        s[i:i + L] += hp(rng.normal(0, 1, L), 1500) * np.exp(-np.linspace(0, 6, L)) * rng.uniform(.4, 1.5)
    add(buf, s * env(n, .5, .6) * amp, at, pan)


def steps(at, dur, rate, amp, buf, crunch=False, crowd=8, pan=0.):
    n = T(dur); s = np.zeros(n)
    for c in range(crowd):
        x = rng.uniform(0, 1 / rate)
        while x < dur - .3:
            i = T(x); L = T(.12 if crunch else .07)
            if i + L < n:
                hit = rng.normal(0, 1, L)
                hit = (bp(hit, 600, 4000) * 1.2 if crunch else lp(hit, 900) + .3 * bp(hit, 1500, 3000)) * np.exp(-np.linspace(0, 7, L))
                s[i:i + L] += hit * rng.uniform(.5, 1)
            x += 1 / rate * rng.uniform(.94, 1.06)
    add(buf, s * env(n, .4, .5) * amp / math.sqrt(crowd), at, pan)


def whoosh(at, dur, amp, buf):
    n = T(dur); t = np.linspace(0, 1, n); x = rng.normal(0, 1, n)
    s = bp(x, 300, 2500) * np.sin(np.pi * t) ** 2
    add(buf, s * amp, at - dur * .4, 0)


def tick(at, amp, buf, f=2400):
    L = T(.03); t = np.arange(L) / SR
    add(buf, np.sin(2 * np.pi * f * t) * np.exp(-t * 300) * amp, at, .3)


def creak(at, amp, buf):
    n = T(1.2); t = np.arange(n) / SR
    f = 90 + 40 * np.sin(2 * np.pi * .8 * t)
    imp = (np.sin(2 * np.pi * np.cumsum(f) / SR) > .97).astype(float)
    s = bp(imp, 200, 1400) * env(n, .2, .5)
    add(buf, s * amp, at, -.4)


def geraeusche():
    C = R.CUT; buf = np.zeros((N, 2))
    crackle(0, C[1] + .5, .6, buf, 35, .4); wind(0, C[1] + .5, .25, buf)
    steps(0, C[1], 1.65, .25, buf, crowd=10, pan=-.3)
    crackle(C[1], C[2] - C[1] + .3, .25, buf, 18, .1)
    x = C[1] + .5
    while x < C[2] - .2: tick(x, .35, buf); x += 1.0
    steps(C[2], C[3] - C[2] + .2, 1.65, .5, buf, crowd=14)
    wind(C[3] - .2, C[5] - C[3] + .2, .9, buf, .4)
    steps(C[3], C[4] - C[3] + .3, 1.15, .45, buf, crunch=True, crowd=10)
    steps(C[5], C[6] - C[5], 1.4, .35, buf, crowd=3, pan=.2)
    wind(C[5], C[6] - C[5], .15, buf)
    # Zähler und Ursachen in Szene 7
    a0 = R.S[6][0]; a1 = R.wort('Moscow', 6)['end']; x = a0 + .2
    while x < a1: tick(x, .25, buf, 3200); x += .09
    for tok in ('Hunger', 'disease', 'desertion'):
        tick(R.wort(tok, 7)['start'], .6, buf, 900)
    wind(C[7] - .2, R.DUR - C[7] + .2, .45, buf, .2)
    crackle(C[7], R.DUR - C[7], .3, buf, 25, .5)
    steps(C[7], R.DUR - C[7] - .5, 1.2, .35, buf, crunch=True, crowd=10, pan=-.2)
    for x in (C[7] + 1.2, C[7] + 4.6, C[7] + 7.4): creak(x, .5, buf)
    for i in (2, 3, 4, 6, 7, 8):
        if R.TRANS.get(i, (None,))[0]: whoosh(C[i - 1], .9, .5, buf)
    whoosh(R.CUT[4], 1.0, .45, buf)
    return buf


def kompressor(x, thr=-26, ratio=3.5, att=.005, rel=.12):
    """Gleicht laute und leise Silben an, damit die Stimme insgesamt lauter werden kann."""
    lvl = np.abs(x); env_ = np.zeros_like(x); e = 0.
    ka, kr = math.exp(-1 / (att * SR)), math.exp(-1 / (rel * SR))
    for i in range(0, len(x), 64):                      # blockweise Hüllkurve (schnell genug)
        m = lvl[i:i + 64].max()
        e = ka * e + (1 - ka) * m if m > e else kr * e + (1 - kr) * m
        env_[i:i + 64] = e
    ldb = 20 * np.log10(env_ + 1e-9)
    gain = np.where(ldb > thr, (thr - ldb) * (1 - 1 / ratio), 0)
    return x * 10 ** (gain / 20)


def stimme():
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'audio/stimme.wav', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    v = np.frombuffer(b, np.float32).astype(np.float64)
    v = hp(v, 80)
    v = v + .35 * bp(v, 2000, 5000)           # Präsenz: Konsonanten verständlicher
    v = kompressor(v)
    out = np.zeros((N, 2)); out[:len(v), 0] = v; out[:len(v), 1] = v
    out = reverb(out, .6, .05, 3)
    return out


def rms_db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)


if __name__ == '__main__':
    v = stimme(); mu = musik(); fx = geraeusche()
    act = lp(np.abs(v[:, 0]), 3, 1); act = np.clip(act / (act.max() * .25), 0, 1); on = act > .5
    # Pegel (STIL.md, angepasst 14.12.: Stimme klar vorn)
    v *= db(-16) / 10 ** (rms_db(v[on]) / 20)            # Stimme: -16 dB RMS beim Sprechen
    mu *= db(-22) / 10 ** (rms_db(mu) / 20)              # Musik in Pausen ca. -22 dB
    mu *= db(-9 * act)[:, None]                           # unter der Stimme 9 dB leiser
    fx *= db(-12) / np.abs(fx).max()
    fx *= db(-5 * act)[:, None]                           # Geräusche unter der Stimme 5 dB leiser
    print('Stimme RMS:', round(rms_db(v[on]), 1), '| Musik unter Stimme:', round(rms_db(mu[on]), 1),
          '| FX unter Stimme:', round(rms_db(fx[on]), 1), '| Abstand Stimme-Musik:', round(rms_db(v[on]) - rms_db(mu[on]), 1), 'dB')
    mix = v + mu + fx
    fo = np.ones(len(mix)); e = T(R.DUR); fo[e - T(1.5):e] = np.linspace(1, 0, T(1.5)); fo[e:] = 0
    mix *= fo[:, None]
    import wave
    with wave.open('audio/mix_roh.wav', 'w') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(mix[:e] * .5, -1, 1) * 32767).astype(np.int16).tobytes())
    # Lautheit für YouTube: -14 LUFS, Spitze -1 dBTP (zwei Durchgänge)
    import json as _j
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', 'audio/mix_roh.wav', '-af', 'loudnorm=I=-14:TP=-1:LRA=9:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    j = _j.loads(m[m.rindex('{'):m.rindex('}') + 1])
    f = (f"loudnorm=I=-14:TP=-1:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
         f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'audio/mix_roh.wav', '-af', f, '-ar', str(SR), 'audio/mix.wav'], check=True)
    print('mix.wav fertig', round(e / SR, 2), 's')
