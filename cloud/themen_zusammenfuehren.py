"""Themenplan von main und aus einem claude/-Zweig zusammenführen (läuft im Workflow "Video bauen" auf main).
Aufruf: python cloud/themen_zusammenfuehren.py <datei_aus_zweig>
- main bleibt maßgeblich (Freigaben und Ablehnungen aus der Studio-App gehen nicht verloren).
- Themen, die es nur im Zweig gibt (neue Vorschläge des Durchlaufs), kommen dazu.
- Ein Thema, das im Zweig in Arbeit ist und auf main noch freigegeben, übernimmt Status und Ordner."""
import json, os, sys

MAIN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'produktion', 'themenplan.json')


def main(zweig_datei):
    m = json.load(open(MAIN, encoding='utf-8')); z = json.load(open(zweig_datei, encoding='utf-8'))
    nach_nr = {t['nr']: t for t in m['themen']}
    neu = 0
    for t in z['themen']:
        alt = nach_nr.get(t['nr'])
        if alt is None:
            m['themen'].append(t); neu += t['status'] == 'vorschlag'
        elif alt['status'] == 'freigegeben' and t['status'] in ('in_arbeit', 'fertig'):
            alt.update(status=t['status'], ordner=t.get('ordner'), geaendert=t.get('geaendert'))
    m['themen'].sort(key=lambda t: t['nr'])
    with open(MAIN, 'w', encoding='utf-8') as f:
        json.dump(m, f, indent=1, ensure_ascii=False); f.write('\n')
    print(neu)   # Anzahl neuer Vorschläge (für die Push-Nachricht)


if __name__ == '__main__':
    main(sys.argv[1])
