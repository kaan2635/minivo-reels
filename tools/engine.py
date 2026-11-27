import math, subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
UP = '/mnt/user-data/uploads/Minivo 2/'
FB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
FX = '/usr/share/fonts/truetype/google-fonts/Poppins-ExtraBold.ttf'
FM = '/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
if not os.path.exists(FX): FX = FB
_fc = {}
def font(path, size):
    k = (path, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]

PINK = (255, 126, 182); LAV = (185, 166, 255); WHITE = (255, 255, 255)
GREEN = (92, 214, 140); RED = (255, 92, 92); MUTED = (215, 200, 235)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3
def ease_back(t):
    t = clamp(t); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2

def background():
    bg = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(bg)
    for y in range(H):
        k = y / H
        c = tuple(int(a + (b - a) * k) for a, b in zip((26, 14, 46), (58, 20, 66)))
        d.line([(0, y), (W, y)], fill=c)
    blobs = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(blobs)
    bd.ellipse([-300, -200, 600, 700], fill=(255, 110, 180, 70))
    bd.ellipse([600, 1100, 1500, 2100], fill=(140, 110, 255, 80))
    bd.ellipse([500, 300, 1200, 900], fill=(120, 80, 220, 40))
    blobs = blobs.filter(ImageFilter.GaussianBlur(160))
    bg = Image.alpha_composite(bg.convert('RGBA'), blobs)
    return bg

def logo_layer():
    lg = Image.open(UP + 'InstagramVideolari/minivo_profil_fotografi.png').convert('RGBA').resize((84, 84))
    m = Image.new('L', (84, 84), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 83, 83], 20, fill=255)
    lg.putalpha(m)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    layer.alpha_composite(lg, (70, 120))
    ImageDraw.Draw(layer).text((172, 140), 'MINIVO', font=font(FB, 40), fill=(255, 255, 255, 230))
    return layer

def text_img(lines, size, color=WHITE, fpath=FX, spacing=1.12, align='center', maxw=960):
    """lines: list of str or list of (str,color) segments. returns RGBA tight image"""
    f = font(fpath, size)
    rows = []
    for ln in lines:
        segs = ln if isinstance(ln, list) else [(ln, color)]
        w = sum(f.getlength(s) for s, _ in segs)
        rows.append((segs, w))
    lh = int(size * spacing)
    tw = int(max(w for _, w in rows)) + 20
    im = Image.new('RGBA', (tw, lh * len(rows) + int(size * 0.35)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, (segs, w) in enumerate(rows):
        x = (tw - w) / 2 if align == 'center' else 10
        for s, c in segs:
            d.text((x, i * lh), s, font=f, fill=c)
            x += f.getlength(s)
    if im.width > maxw:
        im = im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
    return im

def shadowed(im, r=18, op=140):
    a = im.split()[3].point(lambda v: v * op // 255)
    sh = Image.new('RGBA', im.size, (10, 0, 20, 0)); sh.putalpha(a)
    pad = r * 3
    big = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    big.alpha_composite(sh, (pad, pad + 8)); big = big.filter(ImageFilter.GaussianBlur(r))
    big.alpha_composite(im, (pad, pad))
    return big, pad

def phone(path, width=700, crop=None):
    im = Image.open(UP + path).convert('RGBA')
    if crop: im = im.crop(crop)
    h = int(im.height * width / im.width)
    im = im.resize((width, h), Image.LANCZOS)
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, width - 1, h - 1], 56, fill=255)
    frame = Image.new('RGBA', (width + 28, h + 28), (0, 0, 0, 0))
    ImageDraw.Draw(frame).rounded_rectangle([0, 0, width + 27, h + 27], 68, fill=(20, 12, 30, 255))
    im.putalpha(m); frame.alpha_composite(im, (14, 14))
    return frame

def pill(text, color, size=40, fg=(20, 10, 30)):
    f = font(FB, size); w = int(f.getlength(text)) + 70; h = int(size * 1.9)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=color + (255,))
    d.text((35, int(h * 0.16)), text, font=f, fill=fg)
    return im

class El:
    """element: image placed with center x, top y, appears at t0 with an anim; optional t1 to fade out"""
    def __init__(self, img, cx, y, t0, t1=None, anim='up', dur=0.45, shadow=True, shake=False):
        if shadow:
            self.img, pad = shadowed(img)
            self.off = pad
        else:
            self.img, self.off = img, 0
        self.cx, self.y, self.t0, self.t1, self.anim, self.dur, self.shake = cx, y, t0, t1, anim, dur, shake
    def draw(self, canvas, t):
        if t < self.t0: return
        p = (t - self.t0) / self.dur
        a = ease_out(p)
        if self.t1 is not None:
            if t > self.t1 + 0.3: return
            if t > self.t1: a *= 1 - (t - self.t1) / 0.3
        im = self.img
        dx = dy = 0
        if self.anim == 'up': dy = int((1 - ease_out(p)) * 90)
        elif self.anim == 'rise': dy = int((1 - ease_out(p)) * 900)
        elif self.anim == 'pop':
            s = 0.6 + 0.4 * ease_back(p) if p < 1 else 1
            if s != 1:
                im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
        if self.shake and 0 < t - self.t0 < 0.6:
            dx = int(math.sin((t - self.t0) * 60) * 14 * (1 - (t - self.t0) / 0.6))
        if a < 1:
            im = im.copy(); al = im.split()[3].point(lambda v: int(v * a)); im.putalpha(al)
        x = int(self.cx - im.width / 2) + dx
        y = int(self.y - self.off + dy - (im.height - self.img.height) / 2)
        canvas.alpha_composite(im, (x, max(-2000, y)) if x >= -2000 else (0, y))

def render(name, dur, elements, extra=None):
    bg = background(); lg = logo_layer()
    tmp = f'/home/claude/reels/out/{name}.tmp.mp4'; out = f'/home/claude/reels/out/{name}.mp4'
    os.makedirs('/home/claude/reels/out', exist_ok=True)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo', '-shortest',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-movflags', '+faststart', tmp],
                         stdin=subprocess.PIPE)
    n = int(dur * FPS)
    for i in range(n):
        t = i / FPS
        c = bg.copy()
        if extra: extra(c, t)
        for e in elements: e.draw(c, t)
        c.alpha_composite(lg)
        p.stdin.write(c.convert('RGB').tobytes())
    p.stdin.close(); p.wait()
    if p.returncode == 0: os.replace(tmp, out)
    return out

def still(name, t, elements, extra=None):
    bg = background(); c = bg.copy()
    if extra: extra(c, t)
    for e in elements: e.draw(c, t)
    c.alpha_composite(logo_layer())
    os.makedirs('/home/claude/reels/prev', exist_ok=True)
    c.convert('RGB').resize((540, 960)).save(f'/home/claude/reels/prev/{name}_{t:.1f}.jpg', quality=88)
