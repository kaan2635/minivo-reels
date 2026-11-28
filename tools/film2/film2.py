import numpy as np, wave, subprocess, os, sys, glob, math, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

D = '/home/claude/film2'
W, H, FPS = 1080, 1920, 30
SR = 44100
IMGDIR = '/mnt/user-data/uploads/Minivo 2/Reklam/film02-flow/gorseller'
UP = '/mnt/user-data/uploads/Minivo 2/'
FX = '/usr/share/fonts/truetype/google-fonts/Poppins-ExtraBold.ttf'
FB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
if not os.path.exists(FX): FX = FB

def img(n):
    f = sorted(glob.glob(f'{IMGDIR}/minivoflow_{n:02d}_*.jpg'))
    return f[0]

def vdur(k):
    with wave.open(f'{D}/vo/{k}.wav') as w: return w.getnframes() / w.getframerate()

LINES = {
 '01': 'Elif üç gecedir uyumamıştı.',
 '02': 'Bebeğini ne zaman yatırsa...',
 '03': 'gözleri açılıyordu.',
 '05': 'Sallıyor, emziriyor, ninni söylüyordu.',
 '06': 'Saat dördü geçmişti.',
 '07': 'Ertesi gün Zeynep tek bir şey sordu:',
 '08': '“En son ne zaman uyandı?”',
 '09': 'Elif bilmiyordu.',
 '10': 'Oysa bebekler fazla yorulunca, uykuya dalmakta zorlanabilir.',
 '11': 'Minivo, bebeğin ne kadar süredir uyanık olduğunu sayıyor ve sıradaki uykuyu önceden söylüyor.',
 '12': 'O akşam Elif, bebeğini tam zamanında yatırdı.',
 '13': 'Ve ilk kez... ikisi de uyudu.',
}

# segment: (vo key or None, extra seconds, [(image#, motion, share)], flags)
SEG = [
 ('01', 0.25, [(22, 'push', 1)], {'punch': True}),
 ('02', 0.10, [(20, 'down', 1)], {}),
 ('03', 0.05, [(1, 'fastpush', 1)], {'punch': True}),
 (None, 1.25, [(19, 'shake', 0.55), (18, 'shake', 0.45)], {'cry': True}),
 ('05', 0.15, [(16, 'left', 0.5), (17, 'right', 0.5)], {}),
 ('06', 0.30, [(14, 'pull', 1)], {}),
 ('07', 0.15, [(12, 'push', 1)], {'flash': True, 'whoosh': True, 'day': True}),
 ('08', 0.15, [(11, 'fastpush', 1)], {'punch': True}),
 ('09', 0.35, [(10, 'push', 1)], {'punch': True}),
 ('10', 0.20, [(8, 'push', 0.5), (9, 'pull', 0.5)], {}),
 ('11', 0.30, [(7, 'push', 0.18), ('PHONE', None, 0.82)], {'whoosh': True}),
 ('12', 0.15, [(5, 'push', 1)], {}),
 ('13', 0.70, [(3, 'pull', 0.45), (2, 'push', 0.55)], {}),
 ('14', 0.40, [('END', None, 1)], {'flash': True}),
]

def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)

_cache = {}
def base(n):
    if n not in _cache:
        im = Image.open(img(n)).convert('RGB')
        if n == 20:
            im = im.crop((150, 0, 150 + int(im.height * 0.47 * 9 / 16), int(im.height * 0.47)))
            im = im.filter(ImageFilter.UnsharpMask(2, 80, 2))
        # cover 1080x1920 with 22% headroom for motion
        s = max(W * 1.22 / im.width, H * 1.22 / im.height)
        im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        im = ImageEnhance.Contrast(im).enhance(1.06)
        im = ImageEnhance.Color(im).enhance(1.08)
        _cache[n] = im
    return _cache[n]

def frame_from(n, motion, p, tloc, punch):
    im = base(n); bw, bh = im.size
    z0, z1, dx0, dx1, dy0, dy1 = 1.0, 1.0, 0, 0, 0, 0
    if motion == 'push': z0, z1 = 1.0, 1.12
    elif motion == 'fastpush': z0, z1 = 1.0, 1.25
    elif motion == 'pull': z0, z1 = 1.14, 1.0
    elif motion == 'left': z0 = z1 = 1.08; dx0, dx1 = 0.06, -0.06
    elif motion == 'right': z0 = z1 = 1.08; dx0, dx1 = -0.06, 0.06
    elif motion == 'down': z0, z1 = 1.06, 1.1; dy0, dy1 = -0.05, 0.04
    elif motion == 'shake': z0, z1 = 1.1, 1.16
    e = ease(p) if motion not in ('fastpush',) else 1 - (1 - p) ** 2
    z = z0 + (z1 - z0) * e
    if punch and tloc < 0.22:
        z *= 1 + 0.07 * (1 - tloc / 0.22) ** 2
    cw, ch = bw / 1.22 / z, bh / 1.22 / z
    cx = bw / 2 + (dx0 + (dx1 - dx0) * e) * bw / 2
    cy = bh / 2 + (dy0 + (dy1 - dy0) * e) * bh / 2
    if motion == 'shake':
        a = 22 * (1 - p * 0.6)
        cx += a * math.sin(tloc * 71); cy += a * math.cos(tloc * 53)
    cx = min(max(cx, cw / 2), bw - cw / 2); cy = min(max(cy, ch / 2), bh - ch / 2)
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return im.transform((W, H), Image.EXTENT, box, Image.BICUBIC)

# ---------- phone insert ----------
def phone_layer(path, crop=None):
    sc = Image.open(path).convert('RGB')
    if crop: sc = sc.crop(crop)
    pw = 820; ph = int(sc.height * pw / sc.width)
    sc = sc.resize((pw, ph), Image.LANCZOS)
    m = Image.new('L', (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, pw - 1, ph - 1], 64, fill=255)
    fr = Image.new('RGBA', (pw + 36, ph + 36), (0, 0, 0, 0))
    ImageDraw.Draw(fr).rounded_rectangle([0, 0, pw + 35, ph + 35], 80, fill=(18, 14, 24, 255))
    sc = sc.convert('RGBA'); sc.putalpha(m); fr.alpha_composite(sc, (18, 18))
    sh = Image.new('RGBA', (fr.width + 160, fr.height + 160), (0, 0, 0, 0))
    a = fr.split()[3].point(lambda v: v * 150 // 255)
    s2 = Image.new('RGBA', fr.size, (0, 0, 0, 255)); s2.putalpha(a)
    sh.alpha_composite(s2, (80, 100)); sh = sh.filter(ImageFilter.GaussianBlur(30)); sh.alpha_composite(fr, (80, 80))
    return sh

_ph = {}
def phone_frame(tloc, dur, bg_img):
    if not _ph:
        _ph['a'] = phone_layer(UP + 'AppStore/android-ekran-goruntuleri-2.0/06-siradaki.png', (0, 0, 1080, 1700))
        _ph['b'] = phone_layer(UP + 'AppStore/android-ekran-goruntuleri/03-uyku-egitimi.png', (0, 0, 1080, 1700))
        _ph['bg'] = base(bg_img).resize((W, H)).filter(ImageFilter.GaussianBlur(22))
        _ph['bg'] = ImageEnhance.Brightness(_ph['bg']).enhance(0.55)
    c = _ph['bg'].copy().convert('RGBA')
    swap = dur * 0.58
    key = 'a' if tloc < swap else 'b'
    lt = tloc if key == 'a' else tloc - swap
    L = _ph[key]
    up = 1 - (1 - min(1, lt / 0.45)) ** 3
    s = 1.0 + 0.04 * (tloc / dur)
    Lr = L.resize((int(L.width * s), int(L.height * s)), Image.BILINEAR)
    x = (W - Lr.width) // 2; y = int(230 + (1 - up) * 900)
    c.alpha_composite(Lr, (x, y))
    d = ImageDraw.Draw(c)
    title = 'Sıradaki uyku tahmini' if key == 'a' else 'Uyku eğitimi rehberi'
    f = ImageFont.truetype(FX, 68); tw = d.textlength(title, font=f)
    al = int(255 * min(1, lt / 0.3))
    d.text(((W - tw) / 2, 170), title, font=f, fill=(255, 255, 255, al), stroke_width=6, stroke_fill=(20, 10, 30, al))
    return c.convert('RGB')

_end = {}
def end_frame(tloc):
    if not _end:
        _end['frames'] = sorted(glob.glob('/home/claude/film/endcard/*.jpg'))
    i = min(len(_end['frames']) - 1, int(tloc * 30))
    return Image.open(_end['frames'][i]).convert('RGB')

# ---------- captions ----------
def cap_chunks(text, dur):
    words = text.split(); chunks = []; cur = []
    for w in words:
        cur.append(w)
        if len(cur) >= 2 and (len(' '.join(cur)) > 11 or w.endswith((',', '.', ':', '?', '?”'))):
            chunks.append(' '.join(cur)); cur = []
    if cur: chunks.append(' '.join(cur))
    tot = sum(len(c) + 3 for c in chunks); t = 0; out = []
    for c in chunks:
        d = dur * (len(c) + 3) / tot; out.append((t, t + d, c)); t += d
    return out

def tr_upper(s): return s.replace('“', '').replace('”', '').replace('i', 'İ').replace('ı', 'I').upper()

def draw_caption(c, text, age, yellow=False):
    d = ImageDraw.Draw(c)
    f = ImageFont.truetype(FX, 92)
    s = tr_upper(text)
    pop = 1 + 0.18 * max(0, 1 - age / 0.12)
    if pop > 1.001:
        f = ImageFont.truetype(FX, int(92 * pop))
    tw = d.textlength(s, font=f)
    if tw > 980:
        f = ImageFont.truetype(FX, int(f.size * 980 / tw)); tw = d.textlength(s, font=f)
    y = 1200 - (f.size - 92) // 2
    d.text(((W - tw) / 2, y), s, font=f, fill=(255, 224, 70) if yellow else (255, 255, 255), stroke_width=9, stroke_fill=(0, 0, 0))

# ---------- audio ----------
def tone(f, d, amp, decay=3.0):
    n = int(SR * d); tt = np.arange(n) / SR
    env = np.exp(-tt * decay) * np.minimum(1, tt * 250)
    return (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt) * np.exp(-tt * 6)) * env * amp

def build_audio(timeline, total):
    out = np.zeros(int(SR * (total + 1)))
    N = lambda m: 440 * 2 ** ((m - 69) / 12)
    night = [76, 71, 67, 71, 74, 71, 67, 71, 72, 69, 64, 69, 71, 67, 62, 67]
    day = [72, 76, 79, 76, 74, 77, 81, 77, 76, 79, 84, 79, 77, 74, 71, 74]
    beat = 60 / 84 / 2
    t = 0.0; i = 0
    day_t = timeline['day_start']; cry_t = timeline['cry']
    while t < total - 0.5:
        if cry_t - 0.05 < t < cry_t + 1.3:
            t += beat; i += 1; continue
        seq = day if t >= timeline['app'] else night
        n = tone(N(seq[i % 16]), 1.6, 0.16)
        a = int(t * SR); out[a:a + len(n)] += n[:len(out) - a]
        if i % 4 == 0:
            b = tone(N(seq[i % 16] - 24), 2.4, 0.13, 1.6); out[a:a + len(b)] += b[:len(out) - a]
        t += beat; i += 1
    music = out * 0.55
    voice = np.zeros_like(out)
    for st, k in timeline['vo']:
        with wave.open(f'{D}/vo/{k}.wav') as w:
            v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        a = int(st * SR); voice[a:a + len(v)] += v[:len(out) - a] * 1.25
    # duck music under voice
    env = np.convolve(np.abs(voice), np.ones(4410) / 4410, mode='same')
    duck = 1 - 0.55 * np.clip(env / 0.05, 0, 1)
    mix = music * duck + voice
    # cry
    d = 1.25; n = int(SR * d); tt = np.arange(n) / SR
    f0 = 560 + 140 * np.sin(2 * np.pi * 5 * tt) - 60 * tt
    ph = 2 * np.pi * np.cumsum(f0) / SR
    sig = sum(np.sin(k * ph) / k ** 1.1 for k in range(1, 9)) * np.minimum(1, tt * 25) * np.exp(-np.maximum(0, tt - 0.9) * 8)
    sig /= np.abs(sig).max(); a = int(cry_t * SR); mix[a:a + n] += sig * 0.45
    # whooshes
    rng = np.random.default_rng(1)
    for wt in timeline['whoosh']:
        n = int(SR * 0.5); noise = rng.standard_normal(n)
        tt = np.arange(n) / SR
        b = np.convolve(noise, np.ones(30) / 30, 'same') * np.sin(np.pi * tt / 0.5) ** 2
        a = max(0, int((wt - 0.25) * SR)); mix[a:a + n] += b[:len(mix) - a] * 0.9
    # boom on punch cuts
    for pt in timeline['punch']:
        n = int(SR * 0.4); tt = np.arange(n) / SR
        b = np.sin(2 * np.pi * (70 - 40 * tt) * tt) * np.exp(-tt * 9)
        a = int(pt * SR); mix[a:a + n] += b[:len(mix) - a] * 0.35
    mix = mix[:int(SR * total)]
    mix[-int(SR * 1.2):] *= np.linspace(1, 0.0, int(SR * 1.2))
    mix /= max(1e-6, np.abs(mix).max()) / 0.92
    with wave.open(f'{D}/audio.wav', 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())

def plan():
    segs = []; t = 0.0
    tl = {'vo': [], 'whoosh': [], 'punch': [], 'cry': 0, 'day_start': 0, 'app': 0}
    for vo, extra, shots, fl in SEG:
        dur = (vdur(vo) if vo else 0) + extra
        if vo: tl['vo'].append((t + 0.04, vo))
        if fl.get('cry'): tl['cry'] = t
        if fl.get('whoosh'): tl['whoosh'].append(t)
        if fl.get('punch'): tl['punch'].append(t)
        if fl.get('day'): tl['day_start'] = t
        st = t
        for n, motion, share in shots:
            sd = dur * share
            if n == 'PHONE': tl['app'] = st
            segs.append(dict(n=n, motion=motion, start=st, dur=sd, punch=fl.get('punch') and st == t, flash=fl.get('flash') and st == t))
            st += sd
        caps = cap_chunks(LINES[vo], vdur(vo)) if vo in LINES else []
        for a, b, c in caps:
            segs[-1].setdefault('caps', [])
        for a, b, c in caps:
            tl.setdefault('caps', []).append((t + 0.04 + a, t + 0.04 + b, c, vo == '08'))
        t += dur
    return segs, tl, t

def render(preview_times=None):
    segs, tl, total = plan()
    nfr = int(total * FPS)
    def frame_at(t):
        s = next((s for s in segs if s['start'] <= t < s['start'] + s['dur']), segs[-1])
        tloc = t - s['start']; p = tloc / s['dur']
        if s['n'] == 'PHONE': c = phone_frame(tloc, s['dur'], 7)
        elif s['n'] == 'END': c = end_frame(tloc)
        else: c = frame_from(s['n'], s['motion'], p, tloc, s['punch'])
        c = c.convert('RGB')
        if s['flash'] and tloc < 0.18:
            c = Image.blend(c, Image.new('RGB', (W, H), (255, 255, 255)), 0.85 * (1 - tloc / 0.18))
        # vignette-free; captions
        if s['n'] not in ('END', 'PHONE'):
            for a, b, txt, yel in tl.get('caps', []):
                if a <= t < b: draw_caption(c, txt, t - a, yel)
        if tl['cry'] <= t < tl['cry'] + 1.2:
            d = ImageDraw.Draw(c); f = ImageFont.truetype(FX, 170)
            k = min(1, (t - tl['cry']) / 0.12); f = ImageFont.truetype(FX, int(120 + 60 * k))
            sx = 'UNGAAA!'; tw = d.textlength(sx, font=f)
            d.text(((W - tw) / 2 + 8 * math.sin(t * 60), 260), sx, font=f, fill=(255, 80, 90), stroke_width=10, stroke_fill=(255, 255, 255))
        return c
    if preview_times:
        for t in preview_times:
            frame_at(t).resize((360, 640)).save(f'{D}/prev_{t:05.2f}.jpg', quality=85)
        return total
    build_audio(tl, total)
    tmp = f'{D}/minivo_film02.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', f'{D}/audio.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    for i in range(nfr):
        p.stdin.write(frame_at(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    os.replace(tmp, f'{D}/minivo_film02_uyku.mp4')
    return total

if __name__ == '__main__':
    if sys.argv[1] == 'plan':
        segs, tl, total = plan(); print(round(total, 2)); [print(round(s['start'], 2), round(s['dur'], 2), s['n'], s['motion']) for s in segs]
    elif sys.argv[1] == 'preview':
        print(render([float(x) for x in sys.argv[3].split(',')]))
    else:
        print(render())
