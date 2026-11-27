import sys
from engine import *
from PIL import Image, ImageDraw

def swatch(color, label, sub=None, bad=False):
    w, h = 310, 420
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 36, fill=(255, 255, 255, 28), outline=(255, 255, 255, 60), width=2)
    d.rounded_rectangle([28, 28, w - 29, 250], 30, fill=color + (255,))
    f = font(FB, 46); lw = f.getlength(label)
    d.text(((w - lw) / 2, 272), label, font=f, fill=WHITE)
    if sub:
        f2 = font(FM, 28); sw = f2.getlength(sub)
        d.text(((w - sw) / 2, 340), sub, font=f2, fill=(255, 190, 190) if bad else MUTED)
    return im

def footer(t0):
    return El(text_img(['Bilgilendirme amaçlıdır, tanı yerine geçmez.'], 30, (220, 205, 240), FM), 540, 1500, t0, shadow=False)

def cta(t0, y=1400):
    return [El(pill('Ücretsiz indir · link profilde', PINK, 44), 540, y, t0, anim='pop')]

# ---------- Reel 1: kaka rengi ----------
def reel1():
    E = []
    E.append(El(text_img(['Bebeğinizin kakası', [('bu renkteyse', PINK)], 'hemen doktora!'], 118), 540, 420, 0.1, t1=2.6, anim='pop'))
    E.append(El(text_img(['Pediatrist kontrollü renk rehberi'], 44, MUTED, FB), 540, 900, 0.7, t1=2.6))
    E.append(El(pill('NORMAL', GREEN, 48), 540, 330, 2.9, t1=7.2, anim='pop'))
    for i, (c, l, s) in enumerate([((214, 166, 52), 'Sarı', 'hardal, taneli'), ((118, 152, 78), 'Yeşil', 'genelde zararsız'), ((128, 86, 58), 'Kahve', 'mama ile sık')]):
        E.append(El(swatch(c, l, s), 195 + i * 345, 500, 3.3 + i * 0.5, t1=7.2, anim='pop'))
    E.append(El(text_img(['Bu üçü ve tonları normaldir.'], 58, WHITE, FB), 540, 1010, 5.0, t1=7.2))
    E.append(El(pill('DOKTORA DANIŞIN', RED, 48, WHITE), 540, 330, 7.5, t1=10.7, anim='pop'))
    for i, (c, l, s) in enumerate([((236, 230, 214), 'Beyaz', 'soluk, kil rengi'), ((190, 40, 40), 'Kırmızı', 'kanlı'), ((34, 30, 32), 'Siyah', 'ilk günlerden sonra')]):
        E.append(El(swatch(c, l, s, True), 195 + i * 345, 500, 7.9 + i * 0.5, t1=10.7, anim='pop', shake=(i == 0)))
    E.append(El(text_img([[('Soluk/beyaz', PINK), (' kaka', WHITE)], 'beklemeden gösterilmeli.'], 58, WHITE, FB), 540, 990, 9.4, t1=10.7))
    E.append(El(text_img([[('Renk kartı ', WHITE), ('Minivo', PINK), ('’da', WHITE)]], 84), 540, 300, 11.0, anim='pop'))
    E.append(El(phone('AppStore/android-ekran-goruntuleri/14-bez-renk-karti.png', 860, crop=(0, 1180, 1080, 1920)), 540, 470, 11.2, anim='rise', dur=0.7))
    E += cta(11.9, 1160)
    E.append(footer(0.2))
    return 'minivo_r01_kaka_rengi', 15.0, E

# ---------- Reel 2: POV gece 3 ----------
def reel2():
    E = []
    def clock(c, t):
        if t > 8.3: return
        s = f'03:{12 + int(t // 2.5):02d}'
        im = text_img([s], 230, (255, 255, 255, 235), FX)
        a = ease_out(t / 0.5) * (1 if t < 8 else (8.3 - t) / 0.3)
        im2 = im.copy(); im2.putalpha(im.split()[3].point(lambda v: int(v * a)))
        c.alpha_composite(im2, (540 - im.width // 2, 300))
    E.append(El(text_img(['POV:'], 56, PINK, FB), 540, 240, 0.0, t1=8.0, shadow=False))
    E.append(El(text_img(['Son emzirme', 'hangi taraftı?'], 96), 540, 640, 0.4, t1=8.0, anim='pop'))
    lines = [('Sol muydu?', 2.0), ('Sağ mıydı?', 2.9), ('Kaç dakika sürdü?', 3.8), ('Saat kaçtı?!', 4.7)]
    for i, (s, t0) in enumerate(lines):
        E.append(El(text_img([s], 78, WHITE if i % 2 == 0 else LAV, FB), 540, 930 + i * 118, t0, t1=8.0, anim='pop', shake=(i == 3)))
    E.append(El(text_img([[('Eşin: ', PINK), ('“Bilmiyorum,', WHITE)], 'uyuyordum.”'], 70, WHITE, FB), 540, 1420, 5.9, t1=8.0, anim='pop'))
    E.append(El(text_img([[('Minivo', PINK), (' hatırlıyor.', WHITE)]], 96), 540, 300, 8.4, anim='pop'))
    E.append(El(text_img(['Kilit ekranından tek dokunuşla', 'sol/sağ ve süre'], 50, MUTED, FB), 540, 450, 8.9))
    E.append(El(phone('AppStore/2.2-tanitim/05-kilit-ekrani-emzirme.png', 920, crop=(0, 1560, 1206, 2260)), 540, 660, 9.2, anim='rise', dur=0.7))
    E += cta(10.4, 1260)
    return 'minivo_r02_pov_gece3', 13.5, E, clock

# ---------- Reel 3: uyanıklık süresi ----------
def row(age, val):
    w, h = 960, 140
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 32, fill=(255, 255, 255, 28), outline=(255, 255, 255, 50), width=2)
    d.text((44, 34), age, font=font(FB, 54), fill=WHITE)
    f = font(FX, 56); d.text((w - 44 - f.getlength(val), 30), val, font=f, fill=PINK)
    return im

def reel3():
    E = []
    E.append(El(text_img(['Bebeğiniz', 'uyumak bilmiyor mu?'], 100), 540, 460, 0.1, t1=2.7, anim='pop'))
    E.append(El(text_img([[('Belki de ', WHITE), ('fazla yorgun.', PINK)]], 78, WHITE, FB), 540, 830, 1.2, t1=2.7, anim='pop'))
    E.append(El(text_img(['Yaşa göre', [('uyanık kalma süresi', PINK)]], 78), 540, 270, 3.0, t1=10.4, anim='pop'))
    rows = [('0–1 ay', '35–60 dk'), ('2–3 ay', '1–1,5 saat'), ('4–5 ay', '1,5–2,5 saat'), ('6–8 ay', '2–3 saat'), ('9–12 ay', '2,5–4 saat')]
    for i, (a, v) in enumerate(rows):
        E.append(El(row(a, v), 540, 520 + i * 158, 3.6 + i * 0.45, t1=10.4))
    E.append(El(text_img(['Yaklaşık değerler, her bebek farklıdır.'], 34, MUTED, FM), 540, 1318, 6.0, t1=10.4, shadow=False))
    E.append(El(text_img(['Pencere kaçınca uyumak zorlaşır.'], 52, WHITE, FB), 540, 1375, 7.0, t1=10.4))
    E.append(El(text_img([[('Minivo', PINK), (' sıradaki uykuyu', WHITE)], 'tahmin eder'], 84), 540, 280, 10.6, anim='pop'))
    E.append(El(phone('AppStore/android-ekran-goruntuleri-2.0/06-siradaki.png', 880, crop=(0, 700, 1080, 1150)), 540, 560, 10.8, anim='rise', dur=0.7))
    E.append(El(text_img(['Bebeğinizin kendi kayıtlarından.'], 50, MUTED, FB), 540, 1080, 11.4))
    E += cta(11.9, 1220)
    E.append(footer(3.0))
    return 'minivo_r03_uyaniklik', 15.0, E

if __name__ == '__main__':
    mode = sys.argv[1]
    for fn in (reel1, reel2, reel3):
        r = fn(); name, dur, E = r[0], r[1], r[2]; extra = r[3] if len(r) > 3 else None
        if mode == 'still':
            for t in map(float, sys.argv[2].split(',')):
                if t < dur: still(name, t, E, extra)
        else:
            print(render(name, dur, E, extra))
