"""Prüft die Soundeffekte eines Videos, bevor gebaut wird.
Aufruf: python3 produktion/sounds/sfx_pruefen.py produktion/<ordner>
Liest audio/effekte.json (geschrieben von kit.ton.effekte_speichern) und audio/woerter.json.
FEHLER (Exit 1):
- Effekt nicht in der Sammlung oder nicht als 'ok' geprüft
- Anlass-Wort steht nicht im Satz, der um diese Zeit gesprochen wird (±1 Satz), außer bei Übergängen
- derselbe Effekt mehr als zweimal im Video
HINWEIS: Effekt schon in einem anderen Video benutzt, wenig Abwechslung, viele Effekte dicht hintereinander."""
import json, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))


def stamm(w):
    w = w.lower()
    for end in ('ing', 'es', 's', 'ed'):
        if len(w) > 4 and w.endswith(end): return w[:-len(end)]
    return w


def main(ordner):
    name = os.path.basename(os.path.normpath(ordner))
    eff = json.load(open(os.path.join(ordner, 'audio', 'effekte.json'), encoding='utf-8'))
    saetze = json.load(open(os.path.join(ordner, 'audio', 'woerter.json'), encoding='utf-8'))['saetze']
    kat = json.load(open(os.path.join(HIER, 'sfx_katalog.json'), encoding='utf-8'))
    import glob
    nutz = {}
    for p in glob.glob(os.path.join(HIER, '..', '*', 'audio', 'effekte.json')):
        v = os.path.basename(os.path.dirname(os.path.dirname(p)))
        for x in json.load(open(p, encoding='utf-8')): nutz.setdefault(x['id'], set()).add(v)
    fehler, hinweise = [], []
    for e in eff:
        k = kat.get(e['id'])
        if not k or k.get('pruefung') != 'ok':
            fehler.append(f"{e['t']:7.2f}s {e['suche']}: Effekt {e['id']} ist nicht als 'ok' geprüft")
            continue
        if e['kategorie'] != 'uebergang' and e['anlass'] != '-':
            i = next((j for j, s in enumerate(saetze) if s['start'] - .3 <= e['t'] <= s['end'] + .8), None)
            if i is None:
                i = min(range(len(saetze)), key=lambda j: abs(saetze[j]['start'] - e['t']))
            text = ' '.join(s['text'] for s in saetze[max(0, i - 1):i + 2])
            woerter = {stamm(w) for w in re.findall(r"[A-Za-z']+", text)}
            # passt, wenn der Wortstamm vorkommt, auch als Teil eines Worts (ships -> warships)
            if not any(any(stamm(a) in w for w in woerter) for a in re.findall(r"[A-Za-z']+", e['anlass']) if len(a) >= 3):
                fehler.append(f"{e['t']:7.2f}s {e['suche']}: Anlass „{e['anlass']}“ kommt hier nicht vor. Gesprochen: „{saetze[i]['text']}“")
        andere = sorted(v for v in nutz.get(e['id'], ()) if v != name)
        if andere:
            hinweise.append(f"{e['t']:7.2f}s {e['suche']}: schon benutzt in {', '.join(andere)}")
    ids = [e['id'] for e in eff]
    for sid in sorted(set(ids)):
        if ids.count(sid) > 2:
            fehler.append(f"Effekt {sid} ({kat.get(sid, {}).get('titel')}) kommt {ids.count(sid)}x vor (höchstens 2)")
    if len(set(ids)) < 12:
        hinweise.append(f"Nur {len(set(ids))} verschiedene Effekte. Ziel: mindestens 12 pro Video")
    zeiten = sorted(e['t'] for e in eff if e['kategorie'] != 'uebergang')
    dicht = sum(1 for a, b in zip(zeiten, zeiten[2:]) if b - a < 3)
    if dicht:
        hinweise.append(f"{dicht}x drei Effekte innerhalb von 3 s, das wirkt unruhig")
    print(f"{name}: {len(eff)} Effekte, {len(set(ids))} verschiedene")
    for f in fehler: print('FEHLER  ', f)
    for h in hinweise: print('HINWEIS ', h)
    json.dump({'fehler': fehler, 'hinweise': hinweise, 'anzahl': len(eff), 'verschiedene': len(set(ids))},
              open(os.path.join(ordner, 'audio', 'effekte_pruefung.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    sys.exit(1 if fehler else 0)


if __name__ == '__main__':
    main(sys.argv[1])
