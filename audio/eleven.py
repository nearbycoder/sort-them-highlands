"""Records the game's sound with ElevenLabs: sound effects, Hamish's voice and the soundtrack.

  ELEVENLABS_API_KEY=$(cat ~/.config/highlands/elevenlabs) uv run --with numpy --with librosa --with soundfile \
      python audio/eleven.py sfx [names...]     # effects into game/Assets/Resources/Audio
      python audio/eleven.py voice              # every line Hamish says, into game/Assets/Resources/Voice
      python audio/eleven.py music [names...]   # the record player's tunes, into game/Assets/Score (not in the repository)

Raw takes are kept in build/audio-source, so running it again only records what's missing (FORCE=1 records afresh).
The effects and voice are allowed in this game and versions of it. ElevenLabs music is allowed in the game but not as
separate files, so the soundtrack stays out of the repository; without it the game plays the tunes from music.py."""
import glob, json, os, re, sys, tempfile, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
import librosa, numpy as np, soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'build', 'audio-source')
FX = os.path.join(ROOT, 'game', 'Assets', 'Resources', 'Audio')
VOICE = os.path.join(ROOT, 'game', 'Assets', 'Resources', 'Voice')
SCORE = os.path.join(ROOT, 'game', 'Assets', 'Score', 'Resources', 'Score')
SCRIPTS = os.path.join(ROOT, 'game', 'Assets', 'Scripts')
SR = 44100
FORCE = os.environ.get('FORCE') == '1'
API = 'https://api.elevenlabs.io/v1/'


def post(path, body, out):
    """Calls the API once and keeps the answer in out; a take already on disk is reused."""
    if os.path.exists(out) and not FORCE: return out
    os.makedirs(os.path.dirname(out), exist_ok=True)
    q = urllib.request.Request(API + path, json.dumps(body).encode(),
                               {'xi-api-key': os.environ['ELEVENLABS_API_KEY'], 'Content-Type': 'application/json'})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(q, timeout=900) as r: data = r.read()
            open(out, 'wb').write(data)
            return out
        except urllib.error.HTTPError as e:
            msg = e.read()[:400]
            if e.code != 429 and e.code < 500: raise RuntimeError(f'{path}: {e.code} {msg}')
        except Exception as e:
            msg = str(e)
    raise RuntimeError(f'{path}: gave up ({msg})')


def trim(y, top=.05, tailq=.004, pre=.012, fade=.06):
    """Cut the silence either side and fade the very end."""
    env = np.abs(y)
    if env.max() <= 0: return y
    a = max(0, int(np.argmax(env > env.max() * top)) - int(SR * pre))
    b = len(y) - int(np.argmax(env[::-1] > env.max() * tailq))
    y = y[a:b].copy()
    n = min(len(y) // 3, int(SR * fade))
    if n > 0: y[-n:] *= np.linspace(1, 0, n) ** 1.5
    return y


def loud(y):
    """The loudest 60 ms, which is what the ear judges a short effect by."""
    n = int(SR * .06)
    return np.sqrt(np.convolve(y ** 2, np.ones(n) / n, 'same').max()) + 1e-9


# ---- sound effects -----------------------------------------------------------------------------------------------
DRY = ', close-up, clean studio recording, no music, no background noise'
CALF = [   # real calves: the game pitches them up to make them wee
    'a young calf moos, farm animal field recording',
    'a highland cow calf calls out with a short moo, farm recording',
    'a young cow gives a short friendly moo in a barn',
    'a calf moos softly, close microphone, barn recording',
    'a young heifer moos once, curious, farm animal sound',
    'a baby cow moos for its mother, short, field recording',
]
# name: (prompt or prompts for each take, seconds, takes, loop)
SFX = {
    'moo': (CALF, 1.6, 8, False, dict(cands=24, like='a cow mooing')),
    'bull': ('a big old highland bull gives a long deep moo, farm field recording', 2.4, 3, False, dict(cands=8, like='a cow mooing')),
    'pick': ('a soft cute pop, like scooping up a fluffy toy, gentle and satisfying game pickup sound', .6, 3, False,
             dict(cands=8, like='a cartoon sound effect')),
    'pop': ('soft toys placed one at a time onto a wooden shelf, a gentle wooden tap each time, pause between each', 6, 3, False,
            dict(slice=5, like='a wooden tap')),
    'drop': ('a soft plush toy drops onto old wooden floorboards, a soft muffled thud', .6, 1, False),
    'throw': ('a quick light whoosh of a small soft toy tossed through the air', .5, 2, False),
    'bump': ('soft plush toys tossed one at a time onto a wooden floor, a light muffled thud each, pause between each', 6, 2, False,
             dict(slice=5, like='a soft thud')),
    'shelf': ('a cheerful short wooden marimba flourish, three bright rising notes, satisfying game reward', 1.3, 4, False),
    'coin': ('a few coins clink into a small tin, bright and cheerful', .7, 1, False),
    'buy': ('an old brass shop cash register rings ka-ching with a little bell', 1.4, 1, False),
    'fanfare': ('a short joyful celtic fanfare on fiddle and tin whistle, triumphant game reward jingle', 2.6, 1, False),
    'ach': ('a magical sparkly achievement chime, warm bells and a harp glissando, game reward', 1.8, 1, False),
    'bell': ('a small golden hand bell rings clearly, bright, magical shimmer', 1.8, 1, False),
    'whistle': ("a shepherd whistles to his sheepdog with his fingers, one sharp rising two-tone whistle", 1.5, 1, False,
                dict(cands=4, like='a whistle')),
    'tick': ('a soft wooden tick, tiny game menu click', .25, 1, False),
    'click': ('a soft satisfying wooden button click, game menu', .25, 1, False),
    'hover': ('a very soft subtle light wooden tick, game menu hover', .2, 1, False),
    'nope': ('a gentle cute cartoon negative bloop, soft wooden thunk, game error', .5, 1, False),
    'aww': ('a small group of people sigh aww in friendly disappointment', 1.6, 1, False),
    'step': ('slow footsteps of wellington boots walking on old creaky wooden floorboards indoors', 8, 5, False,
             dict(slice=2, like='a footstep on wood')),
    'jump': ('a short light whoosh of someone hopping up, cloth movement', .4, 1, False),
    'spot': ('a magical twinkling reveal, bright little chimes', 1.2, 1, False),
    'sense': ('a soft magical shimmer swells up, gentle glassy chimes and a warm hum', 1.4, 1, False),
    'rumble': ('a big diesel lorry rumbles up and stops outside, engine idling', 3.0, 1, False,
               dict(cands=3, like='a truck engine rumbling')),
    'reels': ('an old slot machine spinning its reels, fast mechanical clicking and whirring', 2.2, 1, False),
    'reel_stop': ('a slot machine reel stopping with a solid mechanical clunk', .45, 1, False),
    'lever': ('pulling the lever of an old one-armed bandit slot machine, mechanical clunk and spring', .9, 1, False),
    'jackpot': ('slot machine jackpot, bells ringing and coins pouring out, celebratory', 3.0, 1, False),
    'needle': ('a record player needle drops onto a vinyl record, a soft thump then warm crackle', 1.4, 1, False),
    'pipes_start': ('bagpipes starting up, the bag inflating and the drones wheezing into life', 2.2, 1, False),
    'pipes_wheeze': ('bagpipes holding a continuous wheezy drone note', 4.0, 1, True),
    'pipes_burst': ('bagpipes give a comic squawk and deflate with a long wheeze', 1.6, 1, False),
    'amb_shop': ('a cosy old country shop interior, a wood fire gently crackling, soft rain on the windows, a clock ticking, quiet and peaceful',
                 30.0, 1, True),
}
LOUD_AS = {'bull': 'moo'}   # new sounds that have no old take to match: as loud as this one


CLAP = None


def clap(files, like):
    """How much each recording sounds like `like` rather than the usual mix-ups, by LAION's CLAP model."""
    global CLAP
    import torch
    from transformers import ClapModel, ClapProcessor
    if CLAP is None:
        CLAP = ClapModel.from_pretrained('laion/larger_clap_general'), ClapProcessor.from_pretrained('laion/larger_clap_general')
    m, p = CLAP
    labels = [like, 'a cow mooing', 'a goat', 'a sheep bleating', 'a person speaking', 'music', 'a cartoon sound effect', 'a click',
              'a soft thud', 'fabric rustling', 'a wooden tap', 'a whistle', 'a footstep on wood', 'noise', 'a truck engine rumbling']
    labels = list(dict.fromkeys(labels))
    with torch.no_grad():
        t = m.get_text_features(**p(text=labels, return_tensors='pt', padding=True)); t = getattr(t, 'pooler_output', t)
        t = t / t.norm(dim=-1, keepdim=True)
        out = []
        for y in files:
            a = m.get_audio_features(**p(audio=[librosa.resample(y, orig_sr=SR, target_sr=48000)], sampling_rate=48000, return_tensors='pt'))
            a = getattr(a, 'pooler_output', a); a = a / a.norm(dim=-1, keepdim=True)
            out.append(float((100 * a @ t.T)[0].softmax(-1)[0]))
    return out


def hits(y, longest=.7):
    """The separate sounds in a take of several: from each onset to just before the next."""
    on = librosa.onset.onset_detect(y=y, sr=SR, units='samples', backtrack=True, delta=.12)
    out = []
    for a, b in zip(on, list(on[1:]) + [len(y)]):
        seg = y[a:min(b - int(SR * .01), a + int(SR * longest))]
        if len(seg) > SR * .08 and np.abs(seg).max() > np.abs(y).max() * .25: out.append(trim(seg, fade=.04))
    return out


def sfx(names):
    names = names or list(SFX)
    jobs = []
    for n in names:
        prompt, sec, takes, loop, *opt = SFX[n]
        opt = opt[0] if opt else {}
        count = opt.get('cands') or opt.get('slice') or takes
        for i in range(count):
            text = prompt[i % len(prompt)] if isinstance(prompt, list) else prompt
            jobs.append((n, i, text + ('' if loop else DRY), sec, loop, 'c' if opt else ''))

    def go(j):
        n, i, text, sec, loop, c = j
        out = f'{RAW}/sfx/{n}_{c}{i + 1}.mp3'
        body = dict(text=text, duration_seconds=min(30, max(.5, sec)), prompt_influence=.55, model_id='eleven_text_to_sound_v2', loop=loop)
        post('sound-generation', body, out)
        return n, out

    with ThreadPoolExecutor(4) as e:
        done = list(e.map(go, jobs))
    for n in sorted(set(d[0] for d in done)):
        prompt, sec, takes, loop, *opt = SFX[n]
        opt = opt[0] if opt else {}
        olds = sorted(glob.glob(f'{FX}/{n}.wav') + glob.glob(f'{FX}/{n}_[0-9].wav'))
        ref = olds or sorted(glob.glob(f'{FX}/{LOUD_AS.get(n, n)}_[0-9].wav'))
        target = np.median([loud(librosa.load(f, sr=SR)[0]) for f in ref]) if ref else .25
        ys = [librosa.load(raw, sr=SR)[0] for m, raw in done if m == n]
        if opt.get('slice'): ys = [h for y in ys for h in hits(y)]
        elif not loop: ys = [trim(y) for y in ys]
        note = ''
        if 'like' in opt and len(ys) > takes:
            score = clap(ys, opt['like'])
            best = np.argsort(score)[::-1][:takes]
            note = f' (best {takes} of {len(ys)}, sounding like {opt["like"]}: ' + ', '.join(f'{score[i]:.2f}' for i in best) + ')'
            ys = [ys[i] for i in best]
        for f in olds:
            os.remove(f)
        for i, y in enumerate(ys):
            y = y * min(target / loud(y), .93 / np.abs(y).max())
            sf.write(f'{FX}/{n if len(ys) == 1 else f"{n}_{i + 1}"}.wav', y, SR, subtype='PCM_16')
        print(f'{n}: {len(ys)} take(s){note}', flush=True)


# ---- Hamish's voice ----------------------------------------------------------------------------------------------
HAMISH = 'U5UjeJMsOvyhYhXfZdvZ'   # a deep, warm, seasoned Scottish storyteller from the ElevenLabs voice library
# how he says a line, sent along with it but not part of what's shown (or hashed)
MOOD = {
    'Morning!': '[cheerful]', 'Ah, there you are!': '[warmly]', 'Look at you go!': '[delighted]', 'Plenty more': '[chuckles]',
    'Well now.': '[amazed]', 'Every last coo': '[proudly]', "There's only one thing": '[mischievously]', "It's you!": '[laughs]',
    'Only... I may have': '[sheepishly]', 'Nearly there!': '[excited]', 'Mind the bagpipes': '[grumbling]', 'Have you tried': '[conspiratorially]',
}


def lines():
    """Every line Hamish says: the strings in Hamish.cs, Ending's Say(...) and Speech("Hamish", ...)."""
    found = []
    src = open(f'{SCRIPTS}/Props/Hamish.cs').read()
    for block in re.findall(r'static readonly string\[\] \w+ =\s*\{(.*?)\};', src, re.S):
        found += re.findall(r'"((?:[^"\\]|\\.)*)"', block)
    for f in glob.glob(f'{SCRIPTS}/**/*.cs', recursive=True):
        s = open(f).read()
        found += re.findall(r'Speech\("Hamish",\s*"((?:[^"\\]|\\.)*)"', s)
        if f.endswith('Ending.cs'): found += re.findall(r'\bSay\("((?:[^"\\]|\\.)*)"', s)
    out = []
    for l in found:
        l = l.replace('\\"', '"')
        if '{' not in l and l not in out: out.append(l)
    return out


def key(text):
    h = 2166136261
    for b in text.encode('utf-8'):
        h = ((h ^ b) * 16777619) & 0xffffffff
    return f'v_{h:08x}'


def voice(_):
    os.makedirs(VOICE, exist_ok=True)
    ls = lines()
    keep = {key(l) for l in ls}

    def go(l):
        tag = next((t for k, t in MOOD.items() if l.startswith(k)), '[warmly]')
        # MOO-VE UP is the machine's name: say it as the pun it is
        said = l.replace('MOO-VE UP', 'Moo-ve Up')
        body = dict(text=f'{tag} {said}', model_id='eleven_v3', voice_settings=dict(stability=.5, similarity_boost=.8))
        raw = post(f'text-to-speech/{HAMISH}?output_format=mp3_44100_128', body, f'{RAW}/voice/{key(l)}.mp3')
        y = trim(librosa.load(raw, sr=SR)[0], top=.02, tailq=.002, pre=.03, fade=.12)
        y *= min(.32 / (np.sqrt((y ** 2).mean()) * 3 + 1e-9), .95 / np.abs(y).max())
        sf.write(f'{VOICE}/{key(l)}.wav', y, SR, subtype='PCM_16')
        return f'{key(l)} {len(y) / SR:4.1f}s  {l}'

    with ThreadPoolExecutor(3) as e:
        for r in e.map(go, ls): print(r, flush=True)
    for f in glob.glob(f'{VOICE}/v_*.wav'):   # lines that were reworded since
        if os.path.basename(f)[:-4] not in keep: os.remove(f); print('removed', os.path.basename(f))


# ---- the record player -------------------------------------------------------------------------------------------
STYLE = ['instrumental', 'traditional scottish folk', 'cosy and heart-warming', 'acoustic live band in a wooden room', 'memorable melody',
         'gentle enough to play under a relaxing game', 'warm natural recording']
AVOID = ['vocals', 'singing', 'lyrics', 'spoken word', 'electronic', 'synth', 'distorted', 'heavy drums', 'sad', 'dark', 'aggressive']
TRACKS = {
    '1_the_wee_coo_jig': (['D major', '112 bpm', '6/8 jig', 'fiddle', 'button accordion', 'acoustic guitar', 'bodhran', 'playful and bouncy'], [
        'a cheerful fiddle jig melody over strummed guitar and a light bodhran',
        'the accordion takes the tune, the fiddle dances around it, toes tapping',
        'a softer passage, tin whistle and guitar alone, light and twinkly',
        'everyone joins for the tune once more, then a neat cheerful ending']),
    '2_hamishs_reel': (['G major', '118 bpm', 'scottish reel', 'fiddle', 'piano', 'tin whistle', 'upright bass', 'lively but light'], [
        'a lively fiddle reel over bouncy piano chords and upright bass',
        'tin whistle doubles the fiddle, handclaps on the off-beat',
        'the piano plays the tune gently on its own, a cosy moment',
        'the full band returns with the reel, finishing with a happy flourish']),
    '3_heather_on_the_brae': (['A minor to C major', '76 bpm', 'slow highland air', 'celtic harp', 'low whistle', 'soft strings', 'fingerpicked guitar', 'peaceful'], [
        'a celtic harp plays a tender slow air, soft strings underneath',
        'a low whistle sings the melody over harp and fingerpicked guitar, misty hills at dawn',
        'the strings swell warmly, hopeful and bright',
        'the harp returns with the air, settling into a calm gentle ending']),
    '4_the_bothy_waltz': (['D major', '96 bpm', '3/4 waltz', 'accordion', 'fiddle', 'acoustic guitar', 'double bass', 'fireside'], [
        'a warm accordion waltz by the fireside, guitar and double bass swaying',
        'the fiddle answers with a sweet second melody',
        'a quiet verse, solo fiddle and guitar, soft and smiling',
        'the whole band waltzes the tune once more and ends with a long warm chord']),
    '5_the_lorry_polka': (['A major', '126 bpm', 'scottish polka', 'mandolin', 'accordion', 'banjo', 'tuba', 'woodblock', 'cheeky and fun'], [
        'a cheeky mandolin and accordion polka with an oompah tuba',
        'banjo and fiddle trade the tune, woodblock clip-clopping like tiny hooves',
        'a tiptoeing section, pizzicato and mandolin, playful pauses',
        'the polka comes back bigger and finishes with a cheeky last note']),
}


def music(names):
    names = names or list(TRACKS)
    os.makedirs(SCORE, exist_ok=True)

    def go(n):
        styles, parts = TRACKS[n]
        body = dict(model_id='music_v2_5', seed=int(os.environ.get('SEED', 3)), composition_plan=dict(chunks=[
            dict(text='[%s] {instrumental, %s}' % (c, p), duration_ms=34000, positive_styles=STYLE + styles, negative_styles=AVOID)
            for c, p in zip(('Theme', 'Variation', 'Interlude', 'Finale'), parts)]))
        raw = post('music?output_format=mp3_44100_192', body, f'{RAW}/music/{n}.mp3')
        y = librosa.load(raw, sr=SR, mono=False)[0]
        if y.ndim == 1: y = np.stack([y, y])
        m = np.abs(y).max(0)
        a = int(np.argmax(m > m.max() * .02)); b = len(m) - int(np.argmax(m[::-1] > m.max() * .003))
        y = y[:, a:b]
        fade = min(y.shape[1] // 4, int(SR * 2.5)); y[:, -fade:] *= np.linspace(1, 0, fade) ** 2
        y *= min(.11 / np.sqrt((y ** 2).mean()), .95 / np.abs(y).max())
        sf.write(f'{SCORE}/{n}.wav', y.T, SR, subtype='PCM_16')
        return f'{n}: {y.shape[1] / SR:.0f}s'

    with ThreadPoolExecutor(2) as e:
        for r in e.map(go, names): print(r, flush=True)


TRAILER = [   # part, seconds, what happens: cut to these
    ('Intro', 9, 'a gentle celtic harp and soft low whistle, a quiet sunny morning, sparse and warm, gentle anticipation'),
    ('Build', 10, 'a fiddle starts a playful tune over pizzicato strings and a soft bodhran pulse, building curiosity'),
    ('Main Theme', 24, 'the full band bursts into a joyful bouncy scottish jig, fiddle and accordion and tin whistle, stomping bodhran, very fun'),
    ('Big Finish', 9, 'the jig rises to its biggest moment, everyone playing, triumphant and heart-warming'),
    ('Sting', 8, 'a short warm final chord on harp and accordion, then a cheeky little fiddle flourish to end'),
]


def trailer(_):
    body = dict(model_id='music_v2_5', seed=int(os.environ.get('SEED', 5)), composition_plan=dict(chunks=[
        dict(text='[%s] {instrumental, %s}' % (n, p), duration_ms=int(d * 1000),
             positive_styles=['instrumental', 'scottish celtic folk', 'cosy heart-warming video game trailer', 'acoustic band', 'clear tempo'],
             negative_styles=['vocals', 'singing', 'lyrics', 'electronic', 'synth', 'epic orchestral', 'dark', 'sad'])
        for n, d, p in TRAILER]))
    raw = post('music?output_format=mp3_44100_192', body, f'{RAW}/music/trailer_{os.environ.get("SEED", 5)}.mp3')
    print(raw, flush=True)


if __name__ == '__main__':
    what, rest = sys.argv[1], sys.argv[2:]
    {'sfx': sfx, 'voice': voice, 'music': music, 'trailer': trailer}[what](rest)
