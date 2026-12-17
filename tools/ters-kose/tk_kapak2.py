import sys; sys.path.insert(0, '/home/claude/vid')
import tk2 as T
from tk2 import *
import thumbs
thumbs.OUT = '/home/claude/nutz-yayin/thumbs/'

def calendar():
    im, d = canvas()
    d.rounded_rectangle(P(150, 130, 650, 690), 40 * S, fill=CREAM, outline=INK, width=14 * S)
    d.rounded_rectangle(P(150, 130, 650, 280), 40 * S, fill=(240, 90, 110, 255), outline=INK, width=14 * S)
    d.rectangle(P(164, 230, 636, 280), fill=(240, 90, 110, 255)); d.line(P(150, 280, 650, 280), fill=INK, width=14 * S)
    for x in (270, 530): d.rounded_rectangle(P(x - 20, 90, x + 20, 180), 16 * S, fill=INK)
    d.text(P(400, 205), 'ŞUBAT?', font=F(64 * S), fill=(255, 255, 255, 255), anchor='mm')
    d.text(P(400, 480), '28', font=F(230 * S), fill=INK, anchor='mm')
    return done(im)

def apples():
    im, d = canvas(900, 700)
    d.rounded_rectangle(P(60, 520, 840, 580), 20 * S, fill=(170, 110, 70, 255), outline=INK, width=10 * S)
    for i, x in enumerate((200, 450, 700)):
        y = 400 if i == 0 else 300
        col = (235, 70, 80, 255)
        d.ellipse(P(x - 110, y - 100, x + 110, y + 110), fill=col, outline=INK, width=10 * S)
        d.line(P(x, y - 95, x + 10, y - 150), fill=INK, width=12 * S)
        d.ellipse(P(x + 15, y - 160, x + 85, y - 120), fill=(90, 200, 100, 255), outline=INK, width=6 * S)
        d.ellipse(P(x - 70, y - 50, x - 35, y), fill=(255, 200, 200, 200))
    # hand grabbing two
    d.arc(P(330, 120, 820, 360), 200, 340, fill=(255, 210, 63, 255), width=16 * S)
    d.polygon(P(805, 225, 840, 290, 770, 280), fill=(255, 210, 63, 255))
    return done(im, 900, 700)

def sand():
    im, d = canvas(900, 700)
    for cx, col in ((240, (240, 200, 130)), (660, (240, 200, 130))):
        d.polygon(P(cx - 170, 400, cx - 110, 290, cx - 40, 225, cx + 40, 225, cx + 110, 290, cx + 170, 400), fill=col + (255,), outline=INK, width=10 * S)
        d.chord(P(cx - 190, 260, cx + 190, 600), 0, 180, fill=(255, 205, 170, 255), outline=INK, width=12 * S)
        [d.arc(P(cx - 190 + k * 95, 380, cx - 95 + k * 95, 470), 20, 160, fill=INK, width=6 * S) for k in range(4)]
        for k in range(14):
            x = cx - 100 + (k * 37) % 200; y = 290 + (k * 53) % 90
            d.ellipse(P(x, y, x + 12, y + 12), fill=(200, 150, 80, 255))
    d.text(P(450, 380), '+', font=F(160 * S), fill=(255, 255, 255, 255), anchor='mm')
    return done(im, 900, 700)

def rooster():
    im, d = canvas(900, 800)
    d.polygon(P(60, 760, 450, 420, 840, 760), fill=(200, 80, 70, 255), outline=INK, width=12 * S)
    for k in range(1, 5):
        y = 420 + k * 80; dx = (y - 420) * 390 / 340
        d.line(P(450 - dx, y, 450 + dx, y), fill=(150, 50, 50, 255), width=6 * S)
    cx, cy = 450, 300
    for a, col in ((-40, (60, 140, 90)), (-15, (40, 110, 160)), (10, (230, 120, 40))):
        d.pieslice(P(cx - 40, cy - 230, cx + 200, cy + 30), 230 + a, 300 + a, fill=col + (255,))
    d.ellipse(P(cx - 130, cy - 80, cx + 90, cy + 110), fill=CREAM, outline=INK, width=10 * S)
    d.ellipse(P(cx - 190, cy - 190, cx - 50, cy - 50), fill=CREAM, outline=INK, width=10 * S)
    for k in range(3): d.ellipse(P(cx - 175 + k * 38, cy - 245, cx - 125 + k * 38, cy - 175), fill=(230, 50, 60, 255), outline=INK, width=5 * S)
    d.polygon(P(cx - 190, cy - 130, cx - 250, cy - 110, cx - 190, cy - 95), fill=(255, 190, 40, 255), outline=INK)
    d.ellipse(P(cx - 165, cy - 80, cx - 135, cy - 30), fill=(230, 50, 60, 255))
    d.ellipse(P(cx - 145, cy - 145, cx - 120, cy - 120), fill=INK)
    for x in (cx - 40, cx + 10): d.line(P(x, cy + 105, x, 425), fill=(255, 170, 40, 255), width=10 * S)
    d.ellipse(P(cx + 160, cy - 20, cx + 240, cy + 80), fill=(250, 240, 220, 255), outline=INK, width=8 * S)
    d.text(P(cx + 200, cy - 80), '?', font=F(90 * S), fill=(255, 255, 255, 255), anchor='mm')
    return done(im, 900, 800)

def ducks():
    im, d = canvas(1000, 520)
    for i, x in enumerate((160, 450, 740)):
        y = 300
        d.ellipse(P(x - 130, y - 60, x + 110, y + 110), fill=(255, 215, 70, 255), outline=INK, width=10 * S)
        d.ellipse(P(x + 20, y - 170, x + 140, y - 50), fill=(255, 215, 70, 255), outline=INK, width=10 * S)
        d.polygon(P(x + 135, y - 120, x + 200, y - 100, x + 135, y - 85), fill=(255, 140, 40, 255), outline=INK)
        d.ellipse(P(x + 85, y - 135, x + 105, y - 115), fill=INK)
        d.arc(P(x - 90, y - 10, x + 40, y + 80), 200, 340, fill=(220, 170, 40, 255), width=8 * S)
    return done(im, 1000, 520)

def pit():
    im, d = canvas(900, 700)
    d.polygon(P(40, 300, 860, 300, 860, 660, 40, 660), fill=(120, 80, 50, 255))
    d.polygon(P(250, 300, 650, 300, 600, 600, 300, 600), fill=(30, 15, 15, 255), outline=INK, width=10 * S)
    d.line(P(40, 300, 860, 300), fill=(90, 190, 90, 255), width=26 * S)
    d.line(P(250, 640, 650, 640), fill=(255, 210, 63, 255), width=8 * S)
    d.text(P(450, 450), '2 m', font=F(70 * S), fill=(255, 210, 63, 255), anchor='mm')
    # shovel
    d.line(P(720, 60, 760, 250), fill=(170, 110, 60, 255), width=18 * S)
    d.polygon(P(725, 240, 800, 230, 810, 320, 765, 350, 725, 320), fill=(190, 200, 210, 255), outline=INK, width=6 * S)
    return done(im, 900, 700)

def match():
    im, d = canvas(900, 720)
    gl = Image.new('RGBA', im.size, (0, 0, 0, 0)); g = ImageDraw.Draw(gl)
    g.ellipse(P(250, 30, 650, 430), fill=(255, 180, 60, 110)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(60 * S)))
    d.line(P(450, 260, 450, 640), fill=(240, 220, 180, 255), width=34 * S)
    d.ellipse(P(420, 210, 480, 290), fill=(200, 50, 50, 255), outline=INK, width=6 * S)
    d.polygon(P(450, 70, 500, 180, 475, 230, 425, 230, 400, 180), fill=(255, 150, 40, 255))
    d.polygon(P(450, 130, 478, 195, 450, 225, 422, 195), fill=(255, 235, 120, 255))
    # candle + lamp silhouettes
    d.rounded_rectangle(P(110, 430, 210, 660), 10 * S, fill=(230, 230, 240, 255), outline=INK, width=8 * S)
    d.line(P(160, 430, 160, 400), fill=INK, width=6 * S)
    d.ellipse(P(680, 470, 820, 660), fill=(120, 140, 160, 255), outline=INK, width=8 * S)
    d.rectangle(P(710, 400, 790, 480), fill=(200, 220, 240, 180), outline=INK, width=8 * S)
    return done(im, 900, 720)

def race():
    im, d = canvas(1000, 600)
    d.rectangle(P(0, 470, 1000, 560), fill=(200, 90, 70, 255))
    for y in (500, 530): d.line(P(0, y, 1000, y), fill=(255, 255, 255, 180), width=4 * S)
    def runner(x, col, lbl):
        d.ellipse(P(x - 45, 130, x + 45, 220), fill=col, outline=INK, width=8 * S)
        d.line(P(x, 220, x - 20, 350), fill=col, width=30 * S)
        d.line(P(x - 20, 350, x + 50, 460), fill=col, width=24 * S); d.line(P(x - 20, 350, x - 90, 450), fill=col, width=24 * S)
        d.line(P(x - 10, 260, x + 70, 300), fill=col, width=20 * S); d.line(P(x - 10, 260, x - 80, 230), fill=col, width=20 * S)
        d.text(P(x, 90), lbl, font=F(70 * S), fill=(255, 255, 255, 255), anchor='mm')
    runner(330, (120, 210, 240, 255), 'SEN?')
    runner(680, (255, 140, 150, 255), 'SON')
    return done(im, 1000, 600)

EPS = [
    (3, 'Kaç ay *28 gün çeker?', calendar(), '1 ay?', 'top', (150, 235, 150), 2, (.5, .6)),
    (4, 'Kaç *elman var?', apples(), '1 elma?', 'bottom', YEL, 3, (.5, .3)),
    (5, 'Avuç + avuç = *kaç avuç?', sand(), '2 avuç?', 'side', (255, 190, 120), 0, (.5, .5)),
    (6, 'Yumurta hangi *tarafa düşer?', rooster(), 'Sağa?', 'top', YEL, 1, (.5, .6)),
    (7, 'Kaç *ördek var?', ducks(), '5 ördek?', 'bottom', (120, 220, 255), 2, (.5, .3)),
    (8, 'Çukurda kaç m³ *toprak var?', pit(), '8 m³?', 'side', (190, 240, 140), 3, (.5, .55)),
    (9, 'İlk neyi *yakarsın?', match(), 'Mum?', 'top', (255, 160, 200), 0, (.5, .55)),
    (10, 'Sonuncuyu geçtin, *kaçıncısın?', race(), 'Sondan ikinci?', 'top', (255, 140, 150), 1, (.5, .3)),
]
if __name__ == '__main__':
    import cv2
    orig = thumbs.save
    for e in EPS:
        n = e[0]
        T.save = lambda f, p, n=n: orig(f, f'ters-kose/ters_kose_{n}_kapak.jpg')
        make(*e)
