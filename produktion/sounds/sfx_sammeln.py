"""Soundeffekte-Sammlung für @SchwarzeEpochen: nur CC0 (gemeinfrei) von Freesound.
Aufruf: python3 produktion/sounds/sfx_sammeln.py [--pro 10] [--nur kategorie]
Braucht FREESOUND_API_KEY in .env (kostenlos: https://freesound.org/apiv2/apply, vom Nutzer selbst angelegt).
Ergebnis: produktion/sounds/sfx/<kategorie>/<id>_<name>.mp3 und produktion/sounds/sfx_katalog.json
(Quelle, Urheber, Lizenz, Link je Datei). Bereits geladene Dateien werden übersprungen."""
import json, os, re, sys, time, urllib.parse, urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(os.path.dirname(HIER))
ZIEL = os.path.join(HIER, 'sfx')
KATALOG = os.path.join(HIER, 'sfx_katalog.json')   # in Git (nur Angaben, keine Tondateien)
UA = {'User-Agent': 'SchwarzeEpochenStudio/1.0'}

# Kategorie -> englische Suchbegriffe (passend zu Geschichtsvideos, Klasse 5-13, keine drastische Gewalt)
SUCHE = {
    'krieg': ['sword clash', 'sword draw', 'shield hit', 'arrow whoosh', 'arrows volley', 'bow release',
              'marching army', 'war drums', 'battle horn', 'cannon shot', 'musket shot', 'distant battle',
              'armor movement', 'chainmail', 'catapult', 'battering ram', 'spear', 'cavalry charge'],
    'menschen': ['crowd murmur', 'crowd cheer', 'crowd angry', 'market crowd', 'tavern ambience',
                 'footsteps stone', 'footsteps gravel', 'footsteps wood', 'running footsteps', 'applause',
                 'crowd gasp', 'children playing distant', 'whisper crowd', 'riot crowd'],
    'stadt': ['medieval market', 'blacksmith anvil', 'horse cart', 'carriage wheels', 'cobblestone street',
              'town bell', 'church bell', 'monastery bell', 'door creak', 'wooden door knock', 'heavy door',
              'gate wooden', 'chains rattle', 'key lock', 'prison cell door'],
    'natur': ['wind howling', 'wind desert', 'rain', 'thunder', 'storm', 'forest birds', 'night crickets',
              'river stream', 'waterfall', 'fire crackling', 'campfire', 'big fire burning', 'snow footsteps',
              'blizzard', 'earthquake rumble', 'volcano rumble', 'cave drips', 'sandstorm'],
    'wasser': ['ocean waves', 'ship creaking', 'sail flapping', 'rowing oars', 'harbor ambience',
               'splash', 'underwater', 'ship bell', 'rope creak', 'seagulls'],
    'tiere': ['horse gallop', 'horse neigh', 'horse trot', 'camel', 'elephant', 'dog bark distant',
              'rooster', 'sheep', 'cattle', 'eagle', 'crow', 'owl', 'lion roar', 'goat'],
    'handwerk': ['hammer chisel stone', 'stone scrape', 'stone drop', 'wood saw', 'wood chopping',
                 'rope pull', 'pottery', 'sweeping', 'well bucket', 'grain mill', 'loom', 'brick'],
    'palast': ['fanfare trumpet', 'royal court ambience', 'throne room', 'scroll unroll', 'paper rustle',
               'quill writing', 'book pages', 'wax seal', 'coins', 'coin drop', 'goblet clink', 'banquet',
               'candle', 'clock ticking', 'old clock chime'],
    'kirche': ['church ambience', 'cathedral reverb', 'choir hum', 'organ drone', 'monks chant',
               'temple bell', 'gong', 'singing bowl'],
    'technik': ['steam train', 'steam engine', 'factory machine', 'printing press', 'telegraph',
                'old radio', 'gramophone crackle', 'typewriter', 'propeller plane', 'air raid siren'],
    'uebergang': ['whoosh', 'swoosh', 'riser cinematic', 'impact cinematic', 'boom low', 'hit deep',
                  'sub drop', 'reverse whoosh', 'tension drone', 'heartbeat', 'page turn', 'map paper'],
}
NEIN = re.compile(r'\b(music|song|melody|speech|voice|talking|vocal|beat|loop music|guitar|piano|synth|scream|gore|gun ?fire|explosion modern)\b', re.I)


def schluessel():
    for z in open(os.path.join(WURZEL, '.env'), encoding='utf-8'):
        if z.startswith('FREESOUND_API_KEY='):
            return z.split('=', 1)[1].strip().strip('"\'')
    sys.exit('FREESOUND_API_KEY fehlt in .env')


def holen(url, key=None):
    for versuch in range(4):
        try:
            req = urllib.request.Request(url, headers={**UA, **({'Authorization': f'Token {key}'} if key else {})})
            return urllib.request.urlopen(req, timeout=20).read()
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(65); continue
            raise
        except Exception:
            time.sleep(5)
    raise RuntimeError(url)


def suchen(begriff, key, n=40):
    q = urllib.parse.urlencode({
        'query': begriff, 'filter': 'license:"Creative Commons 0" duration:[0.8 TO 120]',
        'sort': 'rating_desc', 'page_size': n,
        'fields': 'id,name,tags,username,license,duration,previews,avg_rating,num_ratings,num_downloads,url,description'})
    return json.loads(holen('https://freesound.org/apiv2/search/text/?' + q, key))['results']


def main():
    pro = int(sys.argv[sys.argv.index('--pro') + 1]) if '--pro' in sys.argv else 10
    nur = sys.argv[sys.argv.index('--nur') + 1] if '--nur' in sys.argv else None
    key = schluessel()
    kat = json.load(open(KATALOG, encoding='utf-8')) if os.path.exists(KATALOG) else {}
    for kategorie, begriffe in SUCHE.items():
        if nur and kategorie != nur: continue
        os.makedirs(os.path.join(ZIEL, kategorie), exist_ok=True)
        for b in begriffe:
            treffer = [r for r in suchen(b, key)
                       if 'Creative Commons 0' in r['license'] or 'publicdomain/zero' in r['license']]
            treffer = [r for r in treffer if not NEIN.search(r['name'] + ' ' + ' '.join(r['tags']))]
            # Gute zuerst: viele Downloads und ordentliche Bewertung
            treffer.sort(key=lambda r: (r['avg_rating'] >= 3.5) * 1e6 + r['num_downloads'], reverse=True)
            wahl = []
            for r in treffer:
                if len(wahl) >= pro + 3: break          # ein paar Reserven, falls ein Download scheitert
                if str(r['id']) not in kat: wahl.append(r)
            from concurrent.futures import ThreadPoolExecutor
            def lade(r):
                try:
                    d = holen(r['previews']['preview-hq-mp3'])   # Vorschau-MP3 vom CDN, ohne Schlüssel
                    return r, d if len(d) > 2000 else None
                except Exception:
                    return r, None
            with ThreadPoolExecutor(8) as ex:
                geladen = list(ex.map(lade, wahl))
            neu = 0
            for r, daten in geladen:
                if neu >= pro or daten is None: continue
                sid = str(r['id'])
                name = re.sub(r'[^a-z0-9]+', '_', r['name'].lower().rsplit('.', 1)[0])[:40].strip('_')
                datei = os.path.join(kategorie, f'{sid}_{name}.mp3')
                with open(os.path.join(ZIEL, datei), 'wb') as f:
                    f.write(daten)
                kat[sid] = {'datei': datei, 'kategorie': kategorie, 'suche': b, 'titel': r['name'],
                            'tags': r['tags'][:15], 'dauer': round(r['duration'], 2), 'urheber': r['username'],
                            'lizenz': 'CC0 1.0', 'quelle': r['url'], 'bewertung': round(r['avg_rating'], 2),
                            'downloads': r['num_downloads'], 'geladen': time.strftime('%Y-%m-%d')}
                neu += 1
            print(f'{kategorie:10s} {b:28s} +{neu}  (gesamt {len(kat)})', flush=True)
            json.dump(kat, open(KATALOG, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
            time.sleep(1.1)
    print('Gesamt im Katalog:', len(kat))


if __name__ == '__main__':
    main()
