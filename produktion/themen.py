"""Themenplan von @SchwarzeEpochen (produktion/themenplan.json).

Wird von der Studio-App und vom Produktions-Bot (Claude) benutzt.
  python3 themen.py status      -> Überblick und ob ein neuer Plan nötig ist
  python3 themen.py naechstes   -> nächstes freigegebenes, noch nicht produziertes Thema (JSON)
  python3 themen.py setze NR STATUS [ORDNER]   -> Status ändern (in_arbeit, fertig, ...)

Status eines Themas: vorschlag -> freigegeben -> in_arbeit -> fertig   (oder: abgelehnt)
"""
import json, os, sys, datetime as dt

DATEI = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'themenplan.json')
NACHSCHUB_AB = 6      # weniger offene freigegebene Themen als das -> neuen Plan vorschlagen
BLOCK = 12            # so viele Themen pro neuem Plan (4 Wochen à 3 Videos)
BIBEL_JEDES = 4       # jedes 4. Video ist eine Bibelgeschichte


def laden():
    return json.load(open(DATEI, encoding='utf-8')) if os.path.exists(DATEI) else {'themen': []}


def speichern(d):
    with open(DATEI, 'w', encoding='utf-8') as f:
        json.dump(d, f, indent=1, ensure_ascii=False)
        f.write('\n')


def offen(d=None):
    d = d or laden()
    return [t for t in d['themen'] if t['status'] == 'freigegeben']


def status(d=None):
    d = d or laden(); th = d['themen']
    z = {s: sum(t['status'] == s for t in th) for s in ('vorschlag', 'freigegeben', 'in_arbeit', 'fertig', 'abgelehnt')}
    naechste_nr = max([t['nr'] for t in th if t['status'] != 'abgelehnt'], default=0) + 1
    return {'anzahl': z, 'nachschubNoetig': z['freigegeben'] < NACHSCHUB_AB and z['vorschlag'] == 0,
            'naechsteNr': naechste_nr, 'block': BLOCK, 'bibelJedes': BIBEL_JEDES,
            'bibelNr': [n for n in range(naechste_nr, naechste_nr + BLOCK) if n % BIBEL_JEDES == 0]}


def setze(nr, neu, ordner=None, wunsch=None):
    d = laden()
    for t in d['themen']:
        if t['nr'] == nr:
            t['status'] = neu
            if ordner: t['ordner'] = ordner
            if wunsch is not None: t['wunsch'] = wunsch
            t['geaendert'] = dt.datetime.now().isoformat(timespec='seconds')
            speichern(d); return t
    raise KeyError(f'Thema {nr} nicht gefunden')


if __name__ == '__main__':
    a = sys.argv[1:] or ['status']
    if a[0] == 'status': print(json.dumps(status(), ensure_ascii=False, indent=1))
    elif a[0] == 'naechstes':
        o = sorted(offen(), key=lambda t: t['nr']); print(json.dumps(o[0] if o else None, ensure_ascii=False, indent=1))
    elif a[0] == 'setze': print(json.dumps(setze(int(a[1]), a[2], a[3] if len(a) > 3 else None), ensure_ascii=False))
    else: sys.exit(__doc__)
