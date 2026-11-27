import numpy as np, wave, subprocess, os, sys, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FILM = '/home/claude/film'
SR = 44100
LEN = {'s1': 67, 's2': 80, 's3': 54, 's4': 38, 's5': 79, 's6': 91, 's7': 107, 's8': 50}
ORDER = ['s1', 's2', 's3', 's4', 's5', 's6', 's7', 's8']
END = 5.0
starts = {}; t = 0.0
for s in ORDER:
    starts[s] = t; t += LEN[s] / 12
starts['s9'] = t; TOTAL = t + END
VO = '/mnt/user-data/uploads/Minivo 2/Reklam/film01-uyku/ses/'
VO_AT = {'01': 's1', '02': 's2', '03': 's3', '04': 's4', '05': 's5', '06': 's6', '07': 's7', '08': 's8', '09': 's9'}
CRY_T = starts['s3'] + 2.95

LINES = {
 '01': 'Gece ikiydi. Elif bebeğini kırk dakikadır sallıyordu.',
 '02': 'Sonunda uyudu. Elif onu beşiğe bıraktı, parmak uçlarında kapıya yürüdü...',
 '03': 've tam kapıyı kapatırken...',
 '04': 'Bu, o gece dört kez daha oldu.',
 '05': "Ertesi gün Elif, arkadaşı Zeynep'e dert yandı. Artık çaresizdi.",
 '06': "Zeynep telefonunu çıkardı. Bizde de böyleydi, dedi. Minivo'yu dene.",
 '07': 'Bebeğin ne kadar süredir uyanık olduğunu takip ediyor, sıradaki uykuyu tahmin ediyor. Uyku eğitimi rehberi de içinde.',
 '08': 'Bir hafta sonra, geceler çok daha sakindi.',
 '09': 'Minivo. Ücretsiz indir, link profilde.',
}

def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))

# ---------------- music box ----------------
def note(f, d, amp):
    n = int(SR * d); tt = np.arange(n) / SR
    env = np.exp(-tt * 3.2) * np.minimum(1, tt * 200)
    w = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 6) + 0.12 * np.sin(2 * np.pi * 3.01 * f * tt) * np.exp(-tt * 9))
    return w * env * amp

def music():
    bpm = 76; beat = 60 / bpm
    N = {'C4': 261.63, 'D4': 293.66, 'E4': 329.63, 'F4': 349.23, 'G4': 392.0, 'A4': 440.0, 'B4': 493.88,
         'C5': 523.25, 'D5': 587.33, 'E5': 659.25, 'G5': 783.99, 'A3': 220.0, 'F3': 174.61, 'G3': 196.0, 'C3': 130.81}
    mel = ['E5', 'G4', 'C5', 'G4', 'D5', 'G4', 'B4', 'G4', 'C5', 'A4', 'E5', 'A4', 'D5', 'F4', 'B4', 'G4']
    bass = ['C3', 'G3', 'A3', 'G3']
    out = np.zeros(int(SR * (TOTAL + 3)))
    i = 0; tpos = 0.0
    while tpos < TOTAL:
        n = mel[i % len(mel)]
        a = int(tpos * SR); seg = note(N[n], 2.0, 0.22)
        out[a:a + len(seg)] += seg[:max(0, len(out) - a)]
        if i % 4 == 0:
            b = note(N[bass[(i // 4) % 4]], 3.0, 0.18); out[a:a + len(b)] += b[:max(0, len(out) - a)]
        tpos += beat / 2; i += 1
    # duck around the cry: silence 0.15s before cry for 1.6s, then fade back
    t = np.arange(len(out)) / SR
    g = np.ones_like(out)
    g[(t > CRY_T - 0.1) & (t < CRY_T + 2.0)] = 0.0
    fade = (t >= CRY_T + 2.0) & (t < CRY_T + 3.0); g[fade] = (t[fade] - CRY_T - 2.0)
    out *= g
    out = out[:int(SR * TOTAL)]
    out[-SR * 2:] *= np.linspace(1, 0, SR * 2)
    out /= max(1e-6, np.abs(out).max()) / 0.5
    with wave.open(f'{FILM}/music.wav', 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((out * 32767).astype(np.int16).tobytes())

def cry_sfx():
    # cartoon cry: wobbling "waa" with formant-ish tone, 1.4s
    d = 1.5; n = int(SR * d); tt = np.arange(n) / SR
    f0 = 520 + 120 * np.sin(2 * np.pi * 5.5 * tt) - 80 * tt
    ph = 2 * np.pi * np.cumsum(f0) / SR
    sig = sum(np.sin(k * ph) / k ** 1.2 for k in range(1, 8))
    env = np.minimum(1, tt * 30) * np.exp(-np.maximum(0, tt - 0.9) * 6)
    trem = 0.75 + 0.25 * np.sin(2 * np.pi * 7 * tt)
    sig = sig * env * trem
    sig /= np.abs(sig).max() / 0.6
    with wave.open(f'{FILM}/cry.wav', 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((sig * 32767).astype(np.int16).tobytes())

# ---------------- subtitles ----------------
def ass_time(x):
    h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60
    return f'{h}:{m:02d}:{s:05.2f}'

def subtitles():
    hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Poppins ExtraBold,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,6,2,2,80,80,560,1
Style: Big,Poppins ExtraBold,170,&H005C5CFF,&H00FFFFFF,&H00FFFFFF,&H64000000,0,0,0,0,100,100,0,0,1,9,3,8,40,40,230,1
Style: Mid,Poppins ExtraBold,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,6,2,8,40,40,250,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for k, sh in VO_AT.items():
        if k == '09': continue
        t0 = starts[sh] + 0.1; d = dur(VO + f'{k}.mp3')
        words = LINES[k].split()
        chunks = []; cur = []
        for w_ in words:
            cur.append(w_)
            if len(cur) >= 3 or w_.endswith(('.', ',', '?')):
                chunks.append(' '.join(cur)); cur = []
        if cur: chunks.append(' '.join(cur))
        total_chars = sum(len(c) + 2 for c in chunks)
        t = t0
        for c in chunks:
            cd = d * (len(c) + 2) / total_chars
            ev.append(f'Dialogue: 0,{ass_time(t)},{ass_time(t + cd)},Cap,,0,0,0,,{{\\fad(40,40)}}{c.replace('i', 'İ').upper()}')
            t += cd
    ev.append(f'Dialogue: 1,{ass_time(CRY_T)},{ass_time(CRY_T + 1.5)},Big,,0,0,0,,{{\\fscx40\\fscy40\\t(0,180,\\fscx110\\fscy110)\\t(180,300,\\fscx100\\fscy100)}}UNGAAA!')
    s4 = starts['s4']
    ev.append(f'Dialogue: 1,{ass_time(s4 + 0.1)},{ass_time(s4 + 3.1)},Mid,,0,0,0,,{{\\fad(150,150)}}02:00 → 05:00')
    s8 = starts['s8']
    ev.append(f'Dialogue: 1,{ass_time(s8 + 0.3)},{ass_time(s8 + 2.6)},Mid,,0,0,0,,{{\\fad(300,300)\\c&HFFC6B9&}}z  z  z')
    open(f'{FILM}/subs.ass', 'w').write(hdr + '\n'.join(ev) + '\n')

# ---------------- end card ----------------
def endcard():
    W, H = 1080, 1920
    FX = '/usr/share/fonts/truetype/google-fonts/Poppins-ExtraBold.ttf'
    FB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
    if not os.path.exists(FX): FX = FB
    bg = Image.new('RGB', (W, H)); d = ImageDraw.Draw(bg)
    for y in range(H):
        k = y / H; d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * k) for a, b in zip((26, 14, 46), (70, 26, 80))))
    blobs = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(blobs)
    bd.ellipse([-300, -200, 600, 700], fill=(255, 110, 180, 80)); bd.ellipse([600, 1100, 1500, 2100], fill=(140, 110, 255, 90))
    bg = Image.alpha_composite(bg.convert('RGBA'), blobs.filter(ImageFilter.GaussianBlur(160)))
    logo = Image.open('/mnt/user-data/uploads/Minivo 2/InstagramVideolari/minivo_profil_fotografi.png').convert('RGBA').resize((340, 340))
    m = Image.new('L', (340, 340), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 339, 339], 78, fill=255); logo.putalpha(m)
    d = ImageDraw.Draw(bg)
    def ctext(y, s, f, fill):
        w = d.textlength(s, font=f); d.text(((W - w) / 2, y), s, font=f, fill=fill)
    frames = []
    os.makedirs(f'{FILM}/endcard', exist_ok=True)
    n = int(END * 30)
    for i in range(n):
        t = i / 30
        c = bg.copy(); dc = ImageDraw.Draw(c)
        a = min(1, t / 0.5); s = 0.7 + 0.3 * (1 - (1 - a) ** 3)
        lg = logo.resize((int(340 * s), int(340 * s)))
        lg.putalpha(lg.split()[3].point(lambda v: int(v * a)))
        c.alpha_composite(lg, ((W - lg.width) // 2, 430 + (340 - lg.height) // 2))
        if t > 0.4:
            f = ImageFont.truetype(FX, 110); w = dc.textlength('Minivo', font=f); dc.text(((W - w) / 2, 830), 'Minivo', font=f, fill=(255, 255, 255))
            f2 = ImageFont.truetype(FB, 52); s2 = 'Bebek Takip'; w = dc.textlength(s2, font=f2); dc.text(((W - w) / 2, 975), s2, font=f2, fill=(255, 190, 220))
        if t > 0.9:
            f3 = ImageFont.truetype(FB, 44); s3 = 'Uyku · Emzirme · Aşı · Gelişim'; w = dc.textlength(s3, font=f3); dc.text(((W - w) / 2, 1080), s3, font=f3, fill=(220, 205, 240))
        if t > 1.3:
            f4 = ImageFont.truetype(FB, 50); s4 = 'Ücretsiz indir · link profilde'
            w = dc.textlength(s4, font=f4); pw = w + 90; px = (W - pw) / 2; py = 1210
            pulse = 1 + 0.03 * np.sin(t * 6)
            dc.rounded_rectangle([px - 10 * (pulse - 1) * 30, py, px + pw, py + 105], 52, fill=(255, 126, 182))
            dc.text((px + 45, py + 18), s4, font=f4, fill=(30, 10, 40))
        c.convert('RGB').save(f'{FILM}/endcard/{i:04d}.jpg', quality=92)
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', f'{FILM}/endcard/%04d.jpg', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', f'{FILM}/endcard.mp4'])

def shotvids():
    parts = []
    for s in ORDER:
        out = f'{FILM}/v_{s}.mp4'
        if not os.path.exists(out):
            subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-framerate', '12', '-i', f'{FILM}/frames/{s}/%04d.png',
                                   '-vf', 'hqdn3d=2:2:4:4,scale=1080:1920:flags=lanczos,unsharp=5:5:0.4,fps=30,format=yuv420p',
                                   '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', out + '.tmp.mp4'])
            os.replace(out + '.tmp.mp4', out)
        parts.append(out)
    parts.append(f'{FILM}/endcard.mp4')
    open(f'{FILM}/concat.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))

def final():
    shotvids()
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{FILM}/concat.txt', '-c', 'copy', f'{FILM}/video_noaudio.mp4'])
    # audio
    inputs = ['-i', f'{FILM}/music.wav', '-i', f'{FILM}/cry.wav']
    filt = ['[0]volume=0.28[m]', f'[1]adelay={int(CRY_T * 1000)}|{int(CRY_T * 1000)},volume=0.8[c]']
    labels = ['[m]', '[c]']
    for i, (k, sh) in enumerate(VO_AT.items()):
        inputs += ['-i', VO + f'{k}.mp3']
        ms = int((starts[sh] + 0.1) * 1000)
        filt.append(f'[{i + 2}]adelay={ms}|{ms},volume=1.6[v{i}]'); labels.append(f'[v{i}]')
    filt.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0,alimiter=limit=0.95,atrim=0:{TOTAL}[a]')
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(filt), '-map', '[a]', '-ac', '2', '-ar', '44100', f'{FILM}/audio.wav'])
    out = f'{FILM}/minivo_film01_uyku.mp4'
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', f'{FILM}/video_noaudio.mp4', '-i', f'{FILM}/audio.wav',
                           '-vf', f"ass={FILM}/subs.ass:fontsdir=/usr/share/fonts/truetype/google-fonts", '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19',
                           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out + '.tmp.mp4'])
    os.replace(out + '.tmp.mp4', out)
    print(out, dur(out))

if __name__ == '__main__':
    step = sys.argv[1]
    if step == 'prep':
        music(); cry_sfx(); subtitles(); endcard(); print('TOTAL', TOTAL, starts)
    elif step == 'final':
        final()
