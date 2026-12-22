"""Baukasten Ton für Langvideos @SchwarzeEpochen.
Musik: freigegebene Pixabay-Titel (sounds/LIZENZEN.md, Status vor jeder Nutzung prüfen) als Betten mit Überblendung.
Geräusche: selbst synthetisiert (eigenes Werk). Stimme: Hochpass, Präsenz, Kompressor.
Pegel (STIL.md + Vorgabe Nutzer): Stimme -16 dB RMS beim Sprechen, Musik unter der Stimme ca. 17 dB leiser,
in Pausen ca. -22 dB; Geräusche Spitze -12 dB, unter der Stimme 5 dB leiser. Ende: -14 LUFS, -1 dBTP."""
import json, math, os, subprocess, wave
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt

SR = 48000
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PIXA = os.path.join(ROOT, 'sounds', 'pixabay')
TITEL = {'hook': 'andreas-woll-music-carls-valley-10414.mp3', 'spannung': 'elias_weber-mists-in-the-elven-lands-127808.mp3',
         'antike': 'fayette35-gothic-melody-1-468822.mp3', 'ruhig': 'smccleery-the-ancient-forest-314814.mp3',
         'traurig': 'ribhavagrawal-old-story-remains-ambient-piano-230863.mp3'}
rng = np.random.default_rng(7)
T = lambda s: int(s * SR)
db = lambda x: 10 ** (np.asarray(x) / 20)


def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def rms_db(x): return 20 * np.log10(np.sqrt((np.asarray(x) ** 2).mean()) + 1e-12)


def env(n, a, r):
    e = np.ones(n); a, r = min(T(a), n // 2), min(T(r), n // 2)
    if a: e[:a] = np.linspace(0, 1, a) ** 2
    if r: e[-r:] = np.linspace(1, 0, r) ** 2
    return e


def add(buf, sig, at, pan=0.):
    i = T(at); j = min(len(buf), i + len(sig))
    if j <= i or i < 0: return
    if sig.ndim == 2: buf[i:j] += sig[:j - i]; return
    l, r = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
    buf[i:j, 0] += sig[:j - i] * l * 1.414; buf[i:j, 1] += sig[:j - i] * r * 1.414


def reverb(x, sec=2.0, mix=.3, seed=1):
    r = np.random.default_rng(seed); n = T(sec)
    ir = r.normal(0, 1, (n, 2)) * np.exp(-np.linspace(0, 7, n))[:, None]; ir = lp(ir.T, 5000).T
    wet = np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in range(2)], 1)
    wet *= np.sqrt((x ** 2).mean() / max((wet ** 2).mean(), 1e-12))
    return x * (1 - mix) + wet * mix


# ======================= Soundeffekte aus der Sammlung (sounds/sfx, CC0, geprüft) =======================
SFX = os.path.join(ROOT, 'sounds', 'sfx')
VIDEO = None          # Ordnername des Videos (im ton.py setzen: S.VIDEO = '03_revolution')
EFFEKTE = []          # Protokoll dieses Videos -> audio/effekte.json, geprüft von sounds/sfx_pruefen.py
_KAT = None


def _katalog():
    global _KAT
    if _KAT is None:
        _KAT = json.load(open(os.path.join(ROOT, 'sounds', 'sfx_katalog.json'), encoding='utf-8'))
    return _KAT


def _nutzung():
    """Welche Effekte welche Videos schon benutzen: aus allen produktion/*/audio/effekte.json (das eigene Video zählt nicht)."""
    import glob
    n = {}
    for p in glob.glob(os.path.join(ROOT, '*', 'audio', 'effekte.json')):
        v = os.path.basename(os.path.dirname(os.path.dirname(p)))
        if v == VIDEO: continue
        for e in json.load(open(p, encoding='utf-8')):
            n.setdefault(e['id'], [])
            if v not in n[e['id']]: n[e['id']].append(v)
    return n


def effekt(buf, at, suche, anlass, amp=.5, pan=0., laenge=None, ein=.05, aus=.4, nr=0):
    """Legt einen geprüften Effekt aus der Sammlung an Zeitpunkt at (s).
    suche: Suchbegriff aus sounds/sfx_sammeln.py (z. B. 'horse gallop'); anlass: Wort(e) aus dem gesprochenen Satz,
    zu dem der Effekt gehört ('-' nur für Übergänge). Wählt den am wenigsten benutzten passenden Effekt
    (über alle Videos), nie denselben mehr als zweimal pro Video. nr: weiter hinten in der Liste wählen."""
    kat = _katalog(); nutz = _nutzung()
    hier = [e['id'] for e in EFFEKTE]
    kand = [(sid, e) for sid, e in kat.items() if e.get('pruefung') == 'ok' and (e['suche'] == suche or suche in e.get('clap_top', [])[:1])]
    kand = [k for k in kand if hier.count(k[0]) < 2]
    if not kand:
        raise ValueError(f'Kein geprüfter Effekt für "{suche}"')
    kand.sort(key=lambda k: (hier.count(k[0]), len(nutz.get(k[0], [])), k[1]['suche'] != suche, -k[1]['downloads']))
    sid, e = kand[min(nr, len(kand) - 1)]
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(SFX, e['datei']), *(['-t', str(laenge)] if laenge else []),
                        '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(b, np.float32).reshape(-1, 2).astype(np.float64)
    n = len(x); f = np.ones(n)
    a1 = min(T(ein), n // 2); a2 = min(T(aus), n // 2)
    if a1: f[:a1] = np.linspace(0, 1, a1)
    if a2: f[n - a2:] = np.linspace(1, 0, a2)
    x = x * f[:, None] / max(np.abs(x).max(), 1e-9) * amp
    if pan:
        l, r = math.cos((pan + 1) * math.pi / 4) * 1.414, math.sin((pan + 1) * math.pi / 4) * 1.414
        x = x * np.array([l, r])
    add(buf, x, at)
    EFFEKTE.append({'t': round(at, 2), 'dauer': round(n / SR, 2), 'id': sid, 'suche': suche, 'anlass': anlass,
                    'kategorie': e['kategorie'], 'titel': e['titel']})
    return sid


def effekte_speichern(ordner):
    """Schreibt audio/effekte.json (Grundlage für sounds/sfx_pruefen.py und für Abwechslung zwischen Videos)."""
    json.dump(EFFEKTE, open(os.path.join(ordner, 'audio', 'effekte.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)


# ======================= Musik =======================
def lade(datei, ab, dauer):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ab), '-t', str(dauer), '-i', os.path.join(PIXA, datei), '-f', 'f32le', '-ac', '2',
                        '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, 2).astype(np.float64)


def musik(N, cues, xfade=2.5):
    """cues: [(start, ende, rolle, ab_sekunde, pegel_db_rel)] -> Bett mit Überblendungen, je Abschnitt auf gleiche Lautheit."""
    buf = np.zeros((N, 2))
    for a, b, rolle, ab, rel in cues:
        a0 = max(0, a - xfade / 2); dur = b - a0 + xfade / 2
        x = lade(TITEL[rolle], ab, dur)
        if len(x) == 0: continue
        x = x * db(-20 - rms_db(x) + rel)
        x *= env(len(x), xfade if a0 > 0 else .05, xfade)[:, None]
        add(buf, x, a0)
    return buf


# ======================= Geräusche (synthetisiert) =======================
def wind(buf, at, dur, amp, gust=.25):
    n = T(dur); x = rng.normal(0, 1, n); t = np.arange(n) / SR
    lfo = .6 + .4 * np.sin(2 * np.pi * gust * t + 1) * np.sin(2 * np.pi * gust * .37 * t)
    s = (bp(x, 250, 900) + .5 * lp(x, 180)) * lfo * env(n, 1.0, 1.0) * amp
    add(buf, s, at, -.3); add(buf, np.roll(s, 3000) * .8, at, .4)


def knistern(buf, at, dur, amp, rate=30, pan=0.):
    n = T(dur); s = lp(rng.normal(0, 1, n), 300) * .3
    for _ in range(int(rate * dur)):
        i = rng.integers(0, max(1, n - 400)); L = rng.integers(40, 300)
        s[i:i + L] += hp(rng.normal(0, 1, L), 1500) * np.exp(-np.linspace(0, 6, L)) * rng.uniform(.4, 1.5)
    add(buf, s * env(n, .5, .6) * amp, at, pan)


def schritte(buf, at, dur, rate, amp, sand=False, menge=8, pan=0.):
    n = T(dur); s = np.zeros(n)
    for _ in range(menge):
        x = rng.uniform(0, 1 / rate)
        while x < dur - .3:
            i = T(x); L = T(.12 if sand else .07)
            if i + L < n:
                h = rng.normal(0, 1, L)
                h = (bp(h, 500, 3500) * 1.1 if sand else lp(h, 900) + .3 * bp(h, 1500, 3000)) * np.exp(-np.linspace(0, 7, L))
                s[i:i + L] += h * rng.uniform(.5, 1)
            x += 1 / rate * rng.uniform(.94, 1.06)
    add(buf, s * env(n, .4, .5) * amp / math.sqrt(menge), at, pan)


def schleifen(buf, at, dur, amp, pan=0.):
    """Steinblock auf Holzschlitten über Sand: tiefes Rumpeln + Reibung, ruckend im Zugrhythmus."""
    n = T(dur); t = np.arange(n) / SR; x = rng.normal(0, 1, n)
    puls = .55 + .45 * np.clip(np.sin(2 * np.pi * .7 * t), 0, 1) ** .5
    s = (lp(x, 140, 3) * 2.5 + bp(x, 600, 1800) * .35) * puls * env(n, .8, .8) * amp
    add(buf, s, at, pan)


def meissel(buf, at, dur, rate, amp, menge=4, pan=0.):
    """Kupfermeißel/Schlegel auf Kalkstein: kurze helle Schläge mit Steinresonanz."""
    for k in range(menge):
        x = rng.uniform(0, 1 / rate); p = pan + rng.uniform(-.5, .5)
        while x < dur:
            L = T(.09); h = rng.normal(0, 1, L) * np.exp(-np.linspace(0, 9, L))
            tt = np.arange(L) / SR; ring = np.sin(2 * np.pi * rng.uniform(1800, 2600) * tt) * np.exp(-tt * 60) * .5
            add(buf, (bp(h, 1200, 6000) + ring + lp(h, 300) * .8) * amp * rng.uniform(.5, 1), at + x, p)
            x += 1 / rate * rng.uniform(.85, 1.15)


def wasser(buf, at, dur, amp, pan=0.):
    n = T(dur); t = np.arange(n) / SR; x = rng.normal(0, 1, n)
    mod = .5 + .5 * np.sin(2 * np.pi * .35 * t) * np.sin(2 * np.pi * .13 * t + 2)
    s = (bp(x, 300, 1400) * mod + lp(x, 120) * .6) * env(n, 1.0, 1.0) * amp
    add(buf, s, at, pan); add(buf, np.roll(s, 5000) * .7, at, -pan)


def ruder(buf, at, dur, rate, amp, pan=.2):
    x = .3
    while x < dur - .5:
        L = T(.5); h = bp(rng.normal(0, 1, L), 400, 1600) * np.sin(np.linspace(0, np.pi, L)) ** 2
        add(buf, h * amp, at + x, pan); x += 1 / rate


def papier(buf, at, dur, amp, pan=0.):
    n = T(dur); x = rng.normal(0, 1, n); t = np.arange(n) / SR
    m = np.clip(np.sin(2 * np.pi * 2.3 * t) * np.sin(2 * np.pi * .9 * t + 1), 0, 1) ** 2
    add(buf, hp(x, 2500) * m * env(n, .1, .3) * amp, at, pan)


def tropfen(buf, at, dur, amp, rate=.8):
    x = rng.uniform(0, 1)
    while x < dur:
        L = T(.15); tt = np.arange(L) / SR; f = rng.uniform(900, 1600)
        s = np.sin(2 * np.pi * (f + 2000 * tt) * tt) * np.exp(-tt * 40)
        add(buf, s * amp, at + x, rng.uniform(-.6, .6)); x += rng.exponential(1 / rate)


def murmeln(buf, at, dur, amp, pan=0.):
    """Menschenmenge in der Ferne: geformtes Rauschen mit silbenhaften Hüllkurven."""
    n = T(dur); s = np.zeros(n); t = np.arange(n) / SR
    for k in range(10):
        f = rng.uniform(300, 700); m = np.clip(np.sin(2 * np.pi * rng.uniform(2.5, 5) * t + rng.uniform(0, 6)), 0, 1)
        m *= .5 + .5 * np.sin(2 * np.pi * rng.uniform(.1, .3) * t + rng.uniform(0, 6))
        s += bp(rng.normal(0, 1, n), f, f * 2.2) * m
    add(buf, lp(s, 2500) * env(n, 1.0, 1.0) * amp / 3, at, pan)


def whoosh(buf, at, dur, amp):
    n = T(dur); t = np.linspace(0, 1, n)
    add(buf, bp(rng.normal(0, 1, n), 300, 2500) * np.sin(np.pi * t) ** 2 * amp, at - dur * .4, 0)


def tick(buf, at, amp, f=2400, pan=.3):
    L = T(.03); t = np.arange(L) / SR; add(buf, np.sin(2 * np.pi * f * t) * np.exp(-t * 300) * amp, at, pan)


def zaehler_ticks(buf, a, b, amp=.22, schritt=.08):
    x = a
    while x < b: tick(buf, x, amp, 3200); x += schritt


def stempel(buf, at, amp):
    L = T(.35); tt = np.arange(L) / SR
    s = lp(rng.normal(0, 1, L), 400) * np.exp(-tt * 25) * 2 + np.sin(2 * np.pi * 70 * tt) * np.exp(-tt * 18)
    add(buf, s * amp, at, 0)


def ping(buf, at, amp, f=880, pan=0.):
    L = T(1.4); tt = np.arange(L) / SR
    s = (np.sin(2 * np.pi * f * tt) + .3 * np.sin(2 * np.pi * f * 2.01 * tt)) * np.exp(-tt * 3.5)
    add(buf, s * amp, at, pan)


def knarren(buf, at, amp, pan=-.4):
    n = T(1.2); t = np.arange(n) / SR; f = 90 + 40 * np.sin(2 * np.pi * .8 * t)
    imp = (np.sin(2 * np.pi * np.cumsum(f) / SR) > .97).astype(float)
    add(buf, bp(imp, 200, 1400) * env(n, .2, .5) * amp, at, pan)


def dumpf(buf, at, amp):
    """Tiefer Schlag für Kapitelkarten."""
    L = T(2.2); tt = np.arange(L) / SR
    s = np.sin(2 * np.pi * (48 + 20 * np.exp(-tt * 6)) * tt) * np.exp(-tt * 2.2) + lp(rng.normal(0, 1, L), 200) * np.exp(-tt * 8) * .4
    add(buf, s * amp, at, 0)


# ======================= Stimme =======================
def kompressor(x, thr=-26, ratio=3.5, att=.005, rel=.12):
    lvl = np.abs(x); env_ = np.zeros_like(x); e = 0.
    ka, kr = math.exp(-1 / (att * SR)), math.exp(-1 / (rel * SR))
    for i in range(0, len(x), 64):
        m = lvl[i:i + 64].max(); e = ka * e + (1 - ka) * m if m > e else kr * e + (1 - kr) * m; env_[i:i + 64] = e
    ldb = 20 * np.log10(env_ + 1e-9)
    return x * 10 ** (np.where(ldb > thr, (thr - ldb) * (1 - 1 / ratio), 0) / 20)


def stimme(pfad, N):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', pfad, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    v = np.frombuffer(b, np.float32).astype(np.float64)
    v = hp(v, 80); v = v + .35 * bp(v, 2000, 5000); v = kompressor(v)
    out = np.zeros((N, 2)); n = min(N, len(v)); out[:n, 0] = v[:n]; out[:n, 1] = v[:n]
    return reverb(out, .6, .05, 3)


# ======================= Mischung =======================
def mischen(ordner, dauer, musik_cues, geraeusche_fn, abstand_db=17, musik_pause_db=-22):
    A = os.path.join(ordner, 'audio'); N = T(dauer) + SR
    v = stimme(os.path.join(A, 'stimme.wav'), N)
    mu = musik(N, musik_cues)
    fx = np.zeros((N, 2)); geraeusche_fn(fx)
    act = lp(np.abs(v[:, 0]), 3, 1); act = np.clip(act / (np.percentile(act, 99) * .3), 0, 1); on = act > .5
    v *= db(-16) / 10 ** (rms_db(v[on]) / 20)
    mu *= db(musik_pause_db) / 10 ** (rms_db(mu[~on]) / 20)
    duck = musik_pause_db - (-16 - abstand_db)            # so viel leiser unter der Stimme (Ziel: Stimme - abstand)
    mu *= db(-duck * act)[:, None]
    fx *= db(-12) / max(np.percentile(np.abs(fx), 99.95), 1e-9); fx = np.tanh(fx / db(-6)) * db(-6)   # seltene Spitzen weich begrenzen
    fx *= db(-5 * act)[:, None]
    info = {'stimme_rms': round(rms_db(v[on]), 1), 'musik_unter_stimme': round(rms_db(mu[on]), 1), 'musik_pausen': round(rms_db(mu[~on]), 1),
            'fx_unter_stimme': round(rms_db(fx[on]), 1), 'abstand_stimme_musik': round(rms_db(v[on]) - rms_db(mu[on]), 1)}
    mix = v + mu + fx; e = T(dauer)
    fo = np.ones(len(mix)); fo[e - T(2.0):e] = np.linspace(1, 0, T(2.0)); fo[e:] = 0; mix *= fo[:, None]
    roh = os.path.join(A, 'mix_roh.wav')
    with wave.open(roh, 'w') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix[:e] * .5, -1, 1) * 32767).astype(np.int16).tobytes())
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', roh, '-af', 'loudnorm=I=-14:TP=-1:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
    f = (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
         f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', roh, '-af', f, '-ar', str(SR), os.path.join(A, 'mix.wav')], check=True)
    return info
