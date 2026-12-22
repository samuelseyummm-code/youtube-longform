"""Klangprüfung der Soundeffekte-Sammlung: hört jede Datei mit CLAP (laion/larger_clap_general) an und prüft,
ob sie wirklich nach ihrem Suchbegriff klingt. Dazu Technik-Prüfung (Stille, Übersteuerung, Länge).
Nur Erkennung (keine Trainingsdaten, nichts wird gelernt).
Aufruf: ~/Developer/whisperx-venv/bin/python produktion/sounds/sfx_klangpruefung.py
Schreibt in katalog.json je Datei: pruefung ('ok' | 'fraglich' | 'raus'), clap_rang, clap_top (3 beste Begriffe), technik.
Dateien mit 'raus' wandern nach sfx/_raus/ und werden nie benutzt."""
import json, os, re, shutil, subprocess, sys
import numpy as np
import torch
from transformers import ClapModel, ClapProcessor

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from sfx_sammeln import SUCHE, ZIEL, KATALOG

SR = 48000
# Nichts Drastisches (Zielgruppe Klasse 5-13): solche Titel/Tags fliegen raus
DRASTISCH = re.compile(r'\b(flesh|blood\w*|gore|gory|stab(bing|bed)?|kill(ing|ed|s)?|death|dying|dead body|corpse|scream\w*|tortur\w*|guts|bone ?break\w*|decapitat\w*|gun ?shots?|machine ?guns?|bombs?|nsfw|sex\w*|moan\w*|vomit\w*|puke|farts?)\b', re.I)
MODELL = 'laion/larger_clap_general'


def lade(pfad, max_s=10.0):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', pfad, '-t', str(max_s), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32)


def technik(x):
    if len(x) < SR * .3: return 'zu kurz'
    rms = 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)
    if rms < -55: return 'fast still'
    if (np.abs(x) > .999).mean() > .002: return 'übersteuert'
    return 'ok'


def main():
    kat = json.load(open(KATALOG, encoding='utf-8'))
    begriffe = [b for bs in SUCHE.values() for b in bs]
    gerät = 'mps' if torch.backends.mps.is_available() else 'cpu'
    proc = ClapProcessor.from_pretrained(MODELL); mod = ClapModel.from_pretrained(MODELL).to(gerät).eval()
    with torch.no_grad():
        t = proc(text=[f'the sound of {b}' for b in begriffe], return_tensors='pt', padding=True).to(gerät)
        te = torch.nn.functional.normalize(mod.get_text_features(**t), dim=-1)
    zahl = {'ok': 0, 'fraglich': 0, 'raus': 0}
    for sid, e in kat.items():
        pfad = os.path.join(ZIEL, e['datei'])
        if not os.path.exists(pfad): continue
        try:
            x = lade(pfad)
        except subprocess.CalledProcessError:
            x = np.zeros(10, np.float32)
        tech = technik(x)
        if DRASTISCH.search(e['titel'] + ' ' + ' '.join(e.get('tags', []))):
            tech = 'drastisch'
        if tech != 'ok':
            urteil, rang, top = 'raus', None, []
        else:
            with torch.no_grad():
                a = proc(audios=[x], sampling_rate=SR, return_tensors='pt').to(gerät)
                ae = torch.nn.functional.normalize(mod.get_audio_features(**a), dim=-1)
                sim = (ae @ te.T)[0].cpu().numpy()
            ordnung = np.argsort(-sim); rang = int(np.where(ordnung == begriffe.index(e['suche']))[0][0]) + 1
            top = [begriffe[i] for i in ordnung[:3]]
            # Passt, wenn der eigene Begriff weit vorn liegt oder fast so gut wie der beste ist
            nah = sim[begriffe.index(e['suche'])] >= sim[ordnung[0]] - .04
            urteil = 'ok' if rang <= 10 or nah else ('fraglich' if rang <= 30 else 'raus')
        e.update(pruefung=urteil, clap_rang=rang, clap_top=top, technik=tech)
        zahl[urteil] += 1
        if urteil == 'raus' and not e['datei'].startswith('_raus/'):
            neu = os.path.join('_raus', e['datei']); os.makedirs(os.path.dirname(os.path.join(ZIEL, neu)), exist_ok=True)
            shutil.move(pfad, os.path.join(ZIEL, neu)); e['datei'] = neu
    json.dump(kat, open(KATALOG, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print(zahl)


if __name__ == '__main__':
    main()
