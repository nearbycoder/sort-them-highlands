"""Cuts the trailer together from the shots the game films (see trailer/README.md).

    uv run --with numpy --with pillow --with librosa --with soundfile --with pyloudnorm python trailer/edit.py

Reads build/trailer/clips/*.mp4 + .wav, the score take in build/audio-source/music and Hamish's welcome line,
and writes build/trailer/trailer.mp4 at 1920x1080, 30 fps. Every cut lands on a beat of the score.
"""
import math, os, subprocess, sys
import numpy as np, librosa, soundfile as sf, pyloudnorm
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIPS = f'{ROOT}/build/trailer/clips'
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/build/trailer/trailer.mp4'
SCORE = f'{ROOT}/build/audio-source/music/trailer_5.mp3'
WELCOME = f'{ROOT}/game/Assets/Resources/Voice/v_a715ebe3.wav'   # "Morning! The lorry's tipped three thousand wee coos..."
FONT = f'{ROOT}/game/Assets/Fonts/Fredoka-SemiBold.ttf'
LOGO = f'{ROOT}/site/img/logo.png'
W, H, FPS, SR = 1920, 1080, 30, 48000
LENGTH = 60.0

# (start in the trailer, clip, where in the clip, words on screen, how loud the shot's own sound is, where the words sit)
CUTS = [
    (0.00,  'S01_open',      0.3,  None,                   .55),
    (4.62,  'S02_heap',      0.8,  None,                   .55),
    (8.13,  'S03_hamish',    0.4,  None,                   .5),
    (10.61, 'S04_pickup',    1.0,  'Scoop them up',        .6),
    (12.63, 'S05_beam',      1.5,  'Find where they live', .6),
    (14.58, 'S06_shelf',     1.5,  'Fill every shelf',     .6),
    (16.63, 'S07_upgrades',  0.8,  'Buy bigger arms',      .6, .89),
    (19.11, 'S08_carry',     0.8,  'Carry loads',          .6),
    (21.13, 'S09_throw',     1.0,  'Throw them home',      .6),
    (23.10, 'S10_comebye',   1.2,  'Whistle them over',    .6),
    (25.10, 'S11_oatcake',   1.5,  'Time for an oatcake',        .6),
    (27.63, 'S12_pipes',     2.0,  'Mind the bagpipes',    .7),
    (30.12, 'S13_bell',      1.0,  'Ring the bell',        .6),
    (32.14, 'S14_tower',     2.0,  'Build the tower',      .6),
    (35.11, 'S15_sorted',    2.5,  '3,251 coos. 296 shelves.', .6),
    (38.13, 'S16_ending',   15.5,  None,                   .8),
    (41.12, 'S16_ending',   29.6,  None,                  1.25),   # "Only... I may have ordered one or two extra."
    (45.60, 'S16_ending',   36.0,  '...one or two.',       .9),
    (51.62, 'S17_endcard',   0.5,  None,                   .5),
]
# the score dips under Hamish: (from, to, level)
DUCK = [(0.25, 9.9, .42), (41.0, 45.4, .3)]
VOICE_AT = 0.4


def frames(clip, at, n):
    """n frames of a clip from `at` seconds, scaled to the trailer's size."""
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{at:.3f}', '-i', f'{CLIPS}/{clip}.mp4', '-frames:v', str(n),
                          '-vf', f'scale={W}:{H}:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    got = 0
    while got < n:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        got += 1
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    p.wait()
    if got < n: raise SystemExit(f'{clip} ran out of frames at {at + got / FPS:.2f}s')


def card(text, size, fill=(255, 246, 224), stroke=(58, 36, 24)):
    """Words in Fredoka with a thick outline and a soft shadow, as RGBA."""
    f = ImageFont.truetype(FONT, size)
    sw = max(4, size // 9)
    l, t, r, b = f.getbbox(text, stroke_width=sw)
    pad = size // 3
    im = Image.new('RGBA', (r - l + pad * 2, b - t + pad * 2))
    sh = Image.new('RGBA', im.size)
    ImageDraw.Draw(sh).text((pad - l, pad - t + size // 12), text, font=f, fill=(20, 10, 5, 150), stroke_width=sw, stroke_fill=(20, 10, 5, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(size / 14)))
    ImageDraw.Draw(im).text((pad - l, pad - t), text, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)
    return im


def pop(t, dur=.32):
    """Scale for an overshooting pop-in t seconds after it starts."""
    if t >= dur: return 1
    x = max(t, 0) / dur
    c = 2.2
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def place(frame, im, cx, cy, scale=1., alpha=1., angle=0.):
    if alpha <= 0 or scale <= .01: return
    if scale != 1 or angle:
        im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.BICUBIC)
        if angle: im = im.rotate(angle, Image.BICUBIC, expand=True)
    a = np.asarray(im, np.float32)
    x0, y0 = round(cx - a.shape[1] / 2), round(cy - a.shape[0] / 2)
    xs, ys = max(0, -x0), max(0, -y0)
    x1, y1 = min(W, x0 + a.shape[1]), min(H, y0 + a.shape[0])
    a = a[ys:ys + y1 - max(0, y0), xs:xs + x1 - max(0, x0)]
    k = a[..., 3:] / 255 * alpha
    reg = frame[max(0, y0):y1, max(0, x0):x1]
    reg[:] = reg * (1 - k) + a[..., :3] * k


def video(path):
    logo = Image.open(LOGO).convert('RGBA')
    logo = logo.resize((1040, round(logo.height * 1040 / logo.width)), Image.LANCZOS)
    free, url = card('Free on Mac, Windows & Linux', 74), card('nearbycoder.github.io/sort-them-highlands', 40)
    words = {c[3]: card(c[3], 104) for c in CUTS if c[3]}
    shade = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path],
                           stdin=subprocess.PIPE)
    for i, cut in enumerate(CUTS):
        start, clip, at, text = cut[:4]
        y = cut[5] if len(cut) > 5 else .78
        a, b = round(start * FPS), round((CUTS[i + 1][0] if i + 1 < len(CUTS) else LENGTH) * FPS)
        for j, src in enumerate(frames(clip, at, b - a)):
            t, n = (a + j) / FPS, j / FPS
            f = src.astype(np.float32)
            if text:   # pops in a beat after the cut, tilts a touch, and is gone just before the next one
                left = (b - a - j) / FPS
                place(f, words[text], W / 2, H * y, pop(n - .12) * (1 + .03 * n), min(1, (n - .1) / .08, left / .12), 2.5 - 1.2 * min(n, 1))
            if clip == 'S17_endcard':   # dim the top and bottom so the logo and words read, then the logo and lines land on beats
                f *= 1 - .5 * (np.abs(shade - .5) * 2) ** 1.6 - .14
                place(f, logo, W / 2, H * .37, pop(t - 52.11, .4) * (1 + .006 * (t - 52)), min(1, (t - 52.11) / .06))
                place(f, free, W / 2, H * .72, pop(t - 53.61), min(1, (t - 53.61) / .06))
                place(f, url, W / 2, H * .82, 1, min(1, (t - 54.61) / .3))
            f *= min(1, t / .5, (LENGTH - t) / 1.2)   # fade in from black, and out at the end
            enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
        print(f'{start:5.2f}  {clip}', flush=True)
    enc.stdin.close()
    enc.wait()


def audio(path):
    n = int(LENGTH * SR)
    t = np.arange(n) / SR
    music = librosa.load(SCORE, sr=SR, mono=False)[0].T[:n]
    music = np.pad(music, ((0, n - len(music)), (0, 0)))
    level = np.ones(n, np.float32)
    for a, b, g in DUCK:   # 0.3s ramps into and out of every dip
        level = np.minimum(level, 1 - (1 - g) * np.clip(np.minimum((t - a) / .3, (b - t) / .3), 0, 1))
    mix = music * level[:, None]
    sfx = np.zeros((n, 2), np.float32)
    for i, cut in enumerate(CUTS):
        start, clip, at, gain = cut[0], cut[1], cut[2], cut[4]
        end = CUTS[i + 1][0] if i + 1 < len(CUTS) else LENGTH
        y, sr = sf.read(f'{CLIPS}/{clip}.wav', dtype='float32', always_2d=True)
        if sr != SR: y = librosa.resample(y.T, orig_sr=sr, target_sr=SR).T
        if y.shape[1] == 1: y = np.repeat(y, 2, 1)
        seg = y[int(at * SR):int(at * SR) + int((end - start) * SR)].copy()
        k = min(len(seg) // 2, int(.012 * SR))
        seg[:k] *= np.linspace(0, 1, k)[:, None]
        seg[-k:] *= np.linspace(1, 0, k)[:, None]
        o = int(start * SR)
        sfx[o:o + len(seg)] += seg[:n - o] * gain
    mix += sfx * .8
    v, sr = sf.read(WELCOME, dtype='float32', always_2d=True)
    v = librosa.resample(v.T, orig_sr=sr, target_sr=SR).T if sr != SR else v
    v = np.repeat(v, 2, 1) if v.shape[1] == 1 else v
    o = int(VOICE_AT * SR)
    mix[o:o + len(v)] += v[:n - o] * 1.15
    mix *= np.minimum(1, (LENGTH - t) / 1.2)[:, None] * np.minimum(1, t / .05)[:, None]
    meter = pyloudnorm.Meter(SR)
    mix *= 10 ** ((-14 - meter.integrated_loudness(mix)) / 20)
    peak = np.abs(mix).max()
    if peak > .89: mix = np.tanh(mix / .89 * 1.0) * .89 if peak > 1.2 else mix * (.89 / peak)
    sf.write(path, mix, SR, subtype='PCM_24')


if __name__ == '__main__':
    tmp = OUT[:-4]
    audio(tmp + '_mix.wav')
    print('mixed')
    video(tmp + '_picture.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp + '_picture.mp4', '-i', tmp + '_mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k',
                    '-movflags', '+faststart', '-shortest', OUT], check=True)
    os.remove(tmp + '_picture.mp4')
    print(OUT)
