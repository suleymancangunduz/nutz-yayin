"""Ters Köşe kartları: orijinal tasarımla birebir (renkler/ölçüler orijinal videolardan örneklendi).
Kart içeriği metin + emoji satırlarıyla tanımlanır; '*kelime*' sarı vurgu, '[?]' sarı soru kutusu olur."""
import re, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

FD = '/usr/share/fonts/truetype/google-fonts/'
EMOJI_FONT = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
CARD = (58, 505, 1022, 1292)
WHITE = (244, 242, 254); YELLOW = (241, 206, 136); HILITE = (240, 211, 149); GRAY = (184, 190, 189)
GREEN = (124, 255, 174); GREEN_SOFT = (204, 240, 219); QBOX = (250, 207, 104); QMARK = (30, 18, 8); PINK = (250, 104, 133)
_emoji = {}

def F(w, s): return ImageFont.truetype(FD + f'Poppins-{w}.ttf', s)

def emoji(ch, size):
    k = (ch, size)
    if k not in _emoji:
        f = ImageFont.truetype(EMOJI_FONT, 109); im = Image.new('RGBA', (160, 136), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((0, 0), ch, font=f, embedded_color=True)
        bb = im.getbbox(); im = im.crop(bb); s = size / im.height
        _emoji[k] = im.resize((max(1, int(im.width * s)), size), Image.LANCZOS)
    return _emoji[k]

EMO = re.compile(r'([\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\u2300-\u23FF]\ufe0f?(?:\u200d[\U0001F000-\U0001FAFF\u2600-\u27BF]\ufe0f?)*)')

from fontTools.ttLib import TTFont as _TT
_CMAP = set(_TT(FD + 'Poppins-Bold.ttf').getBestCmap())
FALLBACK = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def split_fallback(s):
    out, cur, fb = [], '', None
    for ch in s:
        f = ord(ch) not in _CMAP and not ch.isspace()
        if fb is None or f == fb: cur += ch
        else: out.append((cur, fb)); cur = ch
        fb = f
    if cur: out.append((cur, fb))
    return out

def tokens(text, color):
    """'*x*' → vurgu, '[?]' → soru kutusu, emoji → görsel."""
    out = []
    for part in re.split(r'(\*[^*]+\*|\[\?\])', text):
        if not part: continue
        if part == '[?]': out.append(('q', None, None)); continue
        c = color
        if part.startswith('*') and part.endswith('*'): part, c = part[1:-1], HILITE
        for p2 in EMO.split(part):
            if not p2: continue
            if EMO.fullmatch(p2): out.append(('e', p2, None))
            else:
                for run, fb in split_fallback(p2): out.append(('f' if fb else 't', run, c))
    return out

def line_img(text, size, color=WHITE, weight='Bold', maxw=900):
    f = F(weight, size); toks = tokens(text, color); es = int(size * 1.12); qh = int(size * 1.45); qw = int(size * 2.05)
    widths = []
    ff = ImageFont.truetype(FALLBACK, int(size * .95))
    for k, v, c in toks:
        widths.append(emoji(v, es).width if k == 'e' else qw if k == 'q' else ff.getlength(v) if k == 'f' else f.getlength(v))
    H = int(max(size * 1.55, qh + 8)); W = int(sum(widths) + 8 * len(toks)) + 10
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 5; cy = H / 2
    qbox = None
    for (k, v, c), w in zip(toks, widths):
        if k == 'e':
            e = emoji(v, es); im.alpha_composite(e, (int(x), int(cy - e.height / 2))); x += e.width + 8
        elif k == 'q':
            y0 = int(cy - qh / 2); d.rounded_rectangle([x, y0, x + qw, y0 + qh], int(qh * .28), fill=QBOX + (255,))
            d.text((x + qw / 2, cy + size * .02), '?', font=F('Bold', int(size * 1.05)), fill=QMARK, anchor='mm')
            qbox = (int(x), y0, int(x + qw), y0 + qh); x += qw + 8
        else:
            d.text((x, cy), v, font=ff if k == 'f' else f, fill=c, anchor='lm'); x += w + 0
    if im.width > maxw:
        s = maxw / im.width; im = im.resize((maxw, int(im.height * s)), Image.LANCZOS)
        if qbox: qbox = tuple(int(v * s) for v in qbox)
    return im, qbox

def blank(frame):
    """Kartın içini, kenar çizgisi ve dikey renk geçişi korunarak boşaltır."""
    f = frame.copy(); x0, y0, x1, y1 = CARD
    for y in range(y0 + 24, y1 - 24):
        c = frame[y, x0 + 18:x0 + 30].mean(0)
        f[y, x0 + 26:x1 - 26] = c
    for y in list(range(y0 + 10, y0 + 24)) + list(range(y1 - 24, y1 - 10)):
        c = frame[y, (x0 + x1) // 2 - 300:(x0 + x1) // 2 + 300]
        f[y, x0 + 50:x1 - 50] = np.median(c, 0).astype(np.uint8)
    return f

def layout(lines, y_top=None, gap=22):
    """lines: [(metin, boyut, renk, kalınlık)] → [(rgba, x, y, qbox_abs)] kart içinde dikey ortalı."""
    imgs = [line_img(t, s, c, w) for t, s, c, w in lines]
    total = sum(i.height for i, _ in imgs) + gap * (len(imgs) - 1)
    x0, y0, x1, y1 = CARD; y = y_top if y_top is not None else (y0 + y1) // 2 - total // 2
    out = []
    for im, qb in imgs:
        x = (x0 + x1) // 2 - im.width // 2
        out.append((np.array(im), x, y, (qb[0] + x, qb[1] + y, qb[2] + x, qb[3] + y) if qb else None)); y += im.height + gap
    return out

def paste(fr, rgba, x, y, a=1.0, scale=1.0):
    if scale != 1.0:
        h, w = rgba.shape[:2]; nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
        rgba = cv2.resize(rgba, (nw, nh), interpolation=cv2.INTER_LINEAR); x += (w - nw) // 2; y += (h - nh) // 2
    H, W = fr.shape[:2]; h, w = rgba.shape[:2]
    X0, Y0, X1, Y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if X1 <= X0 or Y1 <= Y0 or a <= 0: return
    s = rgba[Y0 - y:Y1 - y, X0 - x:X1 - x]; al = s[..., 3:4].astype(np.float32) / 255 * a
    fr[Y0:Y1, X0:X1] = (fr[Y0:Y1, X0:X1] * (1 - al) + s[..., [2, 1, 0]] * al).astype(np.uint8)

GEN = {1: "'İN", 2: "'NİN", 3: "'ÜN", 4: "'ÜN", 5: "'İN", 6: "'NIN", 7: "'NİN", 8: "'İN", 9: "'UN", 0: "'UN"}
def gen_suffix(n):
    if n % 10 == 0: return {10: "'UN", 20: "'NİN", 30: "'UN", 40: "'IN", 50: "'NİN", 60: "'IN", 70: "'İN", 80: "'İN", 90: "'IN"}.get(n % 100, "'ÜN")
    return GEN[n % 10]
