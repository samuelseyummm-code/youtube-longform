"""Gemini TTS: erzeugt WAV (24 kHz, mono) aus Text. Schlüssel aus .env (GEMINI_API_KEY), wird nie ausgegeben.
Aufruf: python gemini_tts.py STIMME ausgabe.wav "Text" [--modell NAME] [--stil "Anweisung"]"""
import base64, json, os, sys, time, urllib.request, wave

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
STIL = 'Say in a calm, deep, warm documentary narrator voice, unhurried'


def key():
    if os.environ.get('GEMINI_API_KEY'): return os.environ['GEMINI_API_KEY']
    for l in open(os.path.join(ROOT, '.env')):
        if l.startswith('GEMINI_API_KEY='): return l.split('=', 1)[1].strip().strip('"\'')
    raise SystemExit('GEMINI_API_KEY fehlt in .env')


def tts(text, voice='Charon', out='out.wav', model='gemini-3.8-flash-tts', stil=STIL):
    body = {'contents': [{'parts': [{'text': f'{stil}: {text}'}]}],
            'generationConfig': {'responseModalities': ['AUDIO'],
                                 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': voice}}}}}
    url = f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent'
    for versuch in range(4):
        req = urllib.request.Request(url, json.dumps(body).encode(), {'Content-Type': 'application/json', 'x-goog-api-key': key()})
        try:
            d = json.load(urllib.request.urlopen(req, timeout=900)); break
        except urllib.error.HTTPError as e:
            msg = e.read()[:300]
            if e.code in (429, 500, 503) and versuch < 3: time.sleep(25 * (versuch + 1)); continue
            raise SystemExit(f'HTTP {e.code}: {msg}')
    part = d['candidates'][0]['content']['parts'][0]['inlineData']
    pcm = base64.b64decode(part['data'])
    rate = int(part.get('mimeType', 'rate=24000').split('rate=')[-1].split(';')[0]) if 'rate=' in part.get('mimeType', '') else 24000
    with wave.open(out, 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(pcm)
    return out


if __name__ == '__main__':
    a = sys.argv[1:]
    model = a[a.index('--modell') + 1] if '--modell' in a else 'gemini-3.8-flash-tts'
    stil = a[a.index('--stil') + 1] if '--stil' in a else STIL
    print(tts(a[2], a[0], a[1], model, stil))
