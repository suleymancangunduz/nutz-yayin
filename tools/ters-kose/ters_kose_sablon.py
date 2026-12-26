"""Ters Köşe · Shorts şablonu (izleyici tutma optimizasyonu)

Kullanım:
    python3 ters_kose_sablon.py 2            # tek bölüm
    python3 ters_kose_sablon.py all          # tüm bölümler
    python3 ters_kose_sablon.py 2 --still 1.0 9.5   # test kareleri

Kaynaklar (dokunulmaz, sadece okunur):
    - Orijinal bölüm videoları: SOURCE_DIR/ters_kose_{n}_v2.mp4 (görsel + ses kaynağı)
    - Bölüm verisi: DATA_FILE (ses zaman çizelgesi, otomatik hesaplanır, gerekirse elle düzeltilir)
Çıktı: OUT_DIR/ters_kose_{n}_v3.mp4  (orijinallerin üzerine yazmaz)
"""
import sys, os, json, math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import cards as K

# ════════════════════════ AYARLAR ════════════════════════
SETTINGS = dict(
    COUNTDOWN_SECS=3,          # geri sayım süresi (3-2-1)
    CLOSING_SECS=2.0,          # kapanış mesajı süresi (en fazla 2 sn)
    COUNTDOWN_DELAY=0.25,      # soru seslendirmesi bittikten sonra geri sayıma kadar bekleme
    GAP=0.22,                  # seslendirme parçaları arası boşluk (eski uzun boşlukların yerine)
    PAD_IN=0.05, PAD_OUT=0.14, # parça kenar payları (kelime kesilmesin)
    KEEP_HOOK_IN_FOLLOWUPS=False,  # devam bölümlerinde "İlk aklına gelen cevap yanlış" tekrarı
    XF=0.18,                   # sahne geçişi (çapraz geçiş) süresi
    BED_VOL=0.0,               # konuşmasız anlardan üretilen arka plan yatağı (0 = kapalı; ses parçaları kendi müziğini taşır)
    # ElevenLabs ses efektleri: (dosya, tepe seviyesi dBFS)
    # (dosya, tepe seviyesi dBFS, alçak geçiren filtre Hz) — yumuşak ve kısık; konuşmanın altında kalır
    SFX=dict(tick=('sfx_tick.mp3', -30, 2500), dogru=('sfx_dogru.mp3', -27, 4000), gecis=('sfx_gecis.mp3', -32, 3000)),
    LOOP_XF=0.35,              # döngü için ses yumuşatma
)
SOURCE_DIR = '/home/claude/nutz-yayin/videos/ters-kose'
DATA_FILE = '/home/claude/tk2/tk_data.json'
OUT_DIR = '/home/claude/tk2/out'
SFX_DIR = '/home/claude/tk2/sfx'
STAMP = '/home/claude/tk2/yeni/stamp_tam.png'
OUT_NAME = 'ters_kose_{n}_v1.mp4'   # her yeniden üretimde sürümü artır (uygulama önbelleği için)
# Şablon geometrisi (1080x1920, orijinal Ters Köşe yerleşimi)
W, H, FPS, SR = 1080, 1920, 30, 44100
HEADER_Y = (200, 470)          # "Düşün…" başlığı ile değişen bölge
CARD = (58, 505, 1022, 1292)   # soru kartı
BAR = dict(x0=120, x1=959, y0=1430, y1=1461, label_y=1374)
MSG_BOX = (110, 1318, 970, 1540)   # kapanış mesajı: süre çubuğunun yeri (Shorts alt arayüzünün üstünde)
TRACK = (78, 32, 62)                # RGB
GRAD = [(129, 251, 173), (251, 198, 101), (252, 112, 132)]  # yeşil → sarı → pembe
LABEL = (241, 204, 112)
FD = '/usr/share/fonts/truetype/google-fonts/'
EMOJI_FONT = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
# ═════════════════════════════════════════════════════════

def F(w, s): return ImageFont.truetype(FD + f'Poppins-{w}.ttf', s)

def ek_te(n):
    """Bölüm numarasına göre Türkçe bulunma eki: #3'te, #6'da ..."""
    last = {0: 'da', 1: 'de', 2: 'de', 3: 'te', 4: 'te', 5: 'te', 6: 'da', 7: 'de', 8: 'de', 9: 'da'}
    tens = {10: 'da', 20: 'de', 30: 'da', 40: 'ta', 50: 'de', 60: 'ta', 70: 'te', 80: 'de', 90: 'da'}
    if n % 10 == 0 and n % 100 in tens: return tens[n % 100]
    if n == 100: return 'de'
    return last[n % 10]

# ───────────── ses ─────────────
def load_audio(path):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                                        capture_output=True).stdout, np.float32).copy()

def bed_from(orig, speech, quiet_db=-35.0):
    """Orijinal sesteki sessiz (konuşmasız) anlardan sürekli bir arka plan yatağı üretir.
    Konuşma, tık veya efekt içeren her 20 ms'lik dilim (± koruma payı) dışarıda bırakılır."""
    hop = int(.02 * SR); nfr = len(orig) // hop
    db = np.array([20 * np.log10(np.sqrt(np.mean(orig[i * hop:(i + 1) * hop] ** 2)) + 1e-9) for i in range(nfr)])
    ok = db < quiet_db
    for a, b in speech: ok[max(0, int((a - .05) / .02)):int((b + .15) / .02)] = False
    guard = 3; bad = ~ok; okg = ok.copy()
    for k in range(1, guard + 1): okg[:-k] &= ~bad[k:]; okg[k:] &= ~bad[:-k]
    pieces, i = [], 0
    while i < nfr:
        if okg[i]:
            j = i
            while j < nfr and okg[j]: j += 1
            if j - i >= 6: pieces.append(orig[i * hop:j * hop])
            i = j
        else: i += 1
    if not pieces: return np.zeros(SR, np.float32)
    xf = int(.04 * SR); out = pieces[0].copy()
    for p in pieces[1:]:
        k = min(xf, len(out), len(p)); r = np.linspace(0, 1, k, dtype=np.float32)
        out[-k:] = out[-k:] * (1 - r) + p[:k] * r; out = np.concatenate([out, p[k:]])
    return out

def tick(f0, dur=.07):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * f0 * t) * np.exp(-t * 55) + .4 * np.sin(2 * np.pi * f0 * 2 * t) * np.exp(-t * 80)).astype(np.float32)

# ───────────── görsel yardımcılar ─────────────
EP = 0
NUM_FONT = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 42)
def badge(f, n):
    """#10 rozetindeki numarayı n ile değiştirir."""
    for y in range(192, 248): f[y, 664:756] = f[y, 762]
    im = Image.fromarray(f[:, :, ::-1].copy()); ImageDraw.Draw(im).text((666, 219), f'#{n}', font=NUM_FONT, fill=(250, 214, 104), anchor='lm')
    return np.array(im)[:, :, ::-1].copy()

def grab(cap, t):
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read()
    return badge(f, EP) if ok and EP > 10 else f

def paste(fr, rgba, x, y, a=1.0):
    h, w = rgba.shape[:2]; x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0 or a <= 0: return
    s = rgba[y0 - y:y1 - y, x0 - x:x1 - x]; al = s[..., 3:4].astype(np.float32) / 255 * a
    fr[y0:y1, x0:x1] = (fr[y0:y1, x0:x1] * (1 - al) + s[..., [2, 1, 0]] * al).astype(np.uint8)

def zoom_patch(fr, src, box, s, glow=0.0):
    """box bölgesini merkezinden s oranında büyütüp yumuşak kenarla yerine yapıştırır (+ isteğe bağlı parlama)."""
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    patch = src[y0:y1, x0:x1]
    nw, nh = int(w * s), int(h * s)
    big = cv2.resize(patch, (nw, nh), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    if glow > 0:   # sadece yazı/ikon piksellerini parlat (kart zemini kutu gibi görünmesin)
        g = cv2.cvtColor(big.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
        wgt = np.clip((g - 95) / 90, 0, 1)[..., None]
        big = np.minimum(255, big * (1 + .35 * glow * wgt) + 22 * glow * wgt)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2; X, Y = cx - nw // 2, cy - nh // 2
    m = np.ones((nh, nw), np.float32); e = max(3, int(min(nw, nh) * .08))
    m[:e] *= np.linspace(0, 1, e)[:, None]; m[-e:] *= np.linspace(1, 0, e)[:, None]
    m[:, :e] *= np.linspace(0, 1, e)[None]; m[:, -e:] *= np.linspace(1, 0, e)[None]
    X0, Y0, X1, Y1 = max(X, 0), max(Y, 0), min(X + nw, W), min(Y + nh, H)
    mm = m[Y0 - Y:Y1 - Y, X0 - X:X1 - X, None]
    fr[Y0:Y1, X0:X1] = (fr[Y0:Y1, X0:X1] * (1 - mm) + big[Y0 - Y:Y1 - Y, X0 - X:X1 - X] * mm).astype(np.uint8)

def emoji_img(ch, size):
    f = ImageFont.truetype(EMOJI_FONT, 109); im = Image.new('RGBA', (136, 128), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=f, embedded_color=True)
    return im.crop(im.getbbox()).resize((size, size), Image.LANCZOS)

def rich_line(parts, size, maxw):
    """[(metin, renk) | ('EMOJI:x', None)] → RGBA satır"""
    f = F('Bold', size); items = []
    for t, c in parts:
        if t.startswith('EMOJI:'): items.append(('e', emoji_img(t[6:], int(size * 1.05)), None))
        else: items.append(('t', t, c))
    wsum = sum(it[1].width + 10 if it[0] == 'e' else f.getlength(it[1]) for it in items)
    im = Image.new('RGBA', (int(wsum) + 20, int(size * 1.6)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 10
    for k, v, c in items:
        if k == 'e': im.alpha_composite(v, (int(x), int(size * .25))); x += v.width + 10
        else: d.text((x, size * .8), v, font=f, fill=c, anchor='lm'); x += f.getlength(v)
    if im.width > maxw: im = im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
    return np.array(im)

def find_rows(q):
    """Soru kartındaki metin satırlarını ve sarı '?' kutusunu bulur."""
    x0, y0, x1, y1 = CARD; reg = q[y0 + 20:y1 - 20, x0 + 20:x1 - 20]
    g = cv2.cvtColor(reg, cv2.COLOR_BGR2GRAY)
    sat = reg.max(2).astype(int) - reg.min(2)
    ink = (g > 165) | (sat > 120)
    prof = ink.sum(1); rows = []; on = False
    for y, v in enumerate(prof):
        if v > 6 and not on: s = y; on = True
        if v <= 6 and on:
            if y - s > 14: rows.append([s, y])
            on = False
    merged = []
    for r in rows:
        if merged and r[0] - merged[-1][1] < 10: merged[-1][1] = r[1]
        else: merged.append(r)
    boxes = []
    for a, b in merged:
        cols = np.where(ink[a:b].sum(0) > 0)[0]
        boxes.append((x0 + 20 + cols.min() - 10, y0 + 20 + a - 8, x0 + 20 + cols.max() + 10, y0 + 20 + b + 8))
    m = ((q[:, :, 2] > 235) & (q[:, :, 1] > 180) & (q[:, :, 0] < 150)).astype(np.uint8)
    m[:y0] = 0; m[y1:] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, _, st, _ = cv2.connectedComponentsWithStats(m); qbox = None
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if w > 60 and h > 50 and a / (w * h) > .7 and (qbox is None or a > qbox[4]): qbox = (x, y, w, h, a)
    qb = (qbox[0] - 6, qbox[1] - 6, qbox[0] + qbox[2] + 6, qbox[1] + qbox[3] + 6) if qbox else None
    if qb: boxes = [b for b in boxes if not (b[1] <= qb[1] + 10 and b[3] >= qb[3] - 10)]
    return boxes, qb

def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def back(x):
    x = min(max(x, 0), 1); c = 1.70158; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ───────────── bölüm kurgusu ─────────────
def build(n, stills=None):
    S = SETTINGS; D = json.load(open(DATA_FILE))[str(n)]
    first = D.get('first', n == 1)
    global EP; EP = n
    src = f'{SOURCE_DIR}/ters_kose_{min(n, 10)}_v2.mp4'   # 11+ : #10'un zemini kullanılır, rozetteki numara yenilenir
    cap = cv2.VideoCapture(src)
    orig = load_audio(src)
    # 1) seslendirme parçaları → yeni zaman çizelgesi
    #    kaynak 'o' = orijinal videonun sesi, 'n' = bölümün yeni seslendirmesi (D['custom'])
    C = D.get('custom'); newv = load_audio(C['voice']) if C else None
    order = []; segs = C['segs'] if C else []; qseg_from = 0
    if not first:
        if C and C.get('open'):
            order += [('wrong', 'n', *segs[0][:2]), ('wrong2', 'n', *segs[1][:2]), ('correct', 'n', *segs[2][:2]), ('new', 'n', *segs[3][:2])]
            qseg_from = 4
        else:
            order += [('wrong', 'o', *D['wrong']), ('correct', 'o', *D['correct']), ('new', 'o', *D['new'])]
            if S['KEEP_HOOK_IN_FOLLOWUPS']: order.append(('hook', 'o', *D['hook']))
    else:
        order.append(('hook', 'o', *D['hook']))
    qlist = [('n', s_[0], s_[1]) for s_ in segs[qseg_from:]] if C else [('o', a, b) for a, b in D['qsents']]
    for k, (sr, a, b) in enumerate(qlist): order.append((f'q{k}', sr, a, b))
    nq = len(qlist)
    t = 0.0; place = []
    for i, (kind, sr, a, b) in enumerate(order):
        a0 = max(0, a - S['PAD_IN']); b0 = b + S['PAD_OUT']
        if i + 1 < len(order) and order[i + 1][1] == sr:
            b0 = min(b0, order[i + 1][2] - .02)
            if kind == 'wrong' and sr == 'o': b0 = max(b0, order[i + 1][2] - .02)   # orijinal "YANLIŞ" damga efekti sonuna kadar duyulsun
        place.append(dict(kind=kind, src=sr, a=a0, b=b0, t0=t, t1=t + (b0 - a0)))
        t += (b0 - a0) + (S['GAP'] if i + 1 < len(order) else 0)
    q_end = place[-1]['t1']
    T_cd = q_end + S['COUNTDOWN_DELAY']; T_close = T_cd + S['COUNTDOWN_SECS']
    TOTAL = math.floor((T_close + S['CLOSING_SECS']) * FPS) / FPS   # kapanış asla 2 sn'yi aşmaz
    P = {p['kind']: p for p in place}
    q_start = P['q0']['t0'] if first else P['new']['t0']
    sc = D['scenes']
    # 2) görsel kaynaklar
    Q = grab(cap, sc['tcd'] - .15)                     # tam soru kartı (geri sayımdan hemen önce)
    CD = grab(cap, sc['tcd'] + .35)                    # "Düşün…" başlığı
    clean_bar = Q[BAR['label_y'] - 40:BAR['y1'] + 12].copy()   # çubuksuz arka plan
    qb_custom = None
    if C:                                              # yeni soru kartı: orijinal kartın içi boşaltılıp yeniden çizilir
        Q = K.blank(Q)
        for im, x, y, qbx in K.layout([(l[0], l[1], tuple(l[2]) if len(l) > 2 else K.WHITE, 'Bold') for l in C['q']], gap=30):
            K.paste(Q, im, x, y); qb_custom = qbx or qb_custom
    rows, qb = find_rows(Q)
    if qb_custom: qb = (qb_custom[0] - 6, qb_custom[1] - 6, qb_custom[2] + 6, qb_custom[3] + 6); rows = [r for r in rows if not (r[1] <= qb[1] + 10 and r[3] >= qb[3] - 10)]
    header_think = CD[HEADER_Y[0]:HEADER_Y[1]].copy()
    # satır vurguları: soru cümleleri sırayla kart satırlarına dağıtılır
    qs = [P[f'q{k}'] for k in range(nq)]
    emph = []
    if rows:
        per = np.array_split(np.arange(len(rows)), len(qs)) if len(rows) >= len(qs) else [np.array([min(k, len(rows) - 1)]) for k in range(len(qs))]
        for p, idxs in zip(qs, per):
            if len(idxs) == 0: continue
            d = (p['t1'] - p['t0']) / len(idxs)
            for j, r in enumerate(idxs): emph.append((p['t0'] + j * d, p['t0'] + (j + 1) * d, rows[r]))
    q_last = qs[-1]; qmark_hit = q_last['t0'] + .55 * (q_last['t1'] - q_last['t0'])
    # kapanış mesajı
    nxt = n + 1
    msg_lines = [rich_line([('EMOJI:🤔', None), (' Emin misin?', (255, 255, 255))], 48, 800),
                 rich_line([('EMOJI:💬', None), (' Cevabını yorumlara yaz!', (255, 255, 255))], 42, 800),
                 rich_line([('EMOJI:👀', None), (' Doğru cevap ', (255, 255, 255)), (f"#{nxt}'{ek_te(nxt)}!", LABEL)], 42, 800)]
    mx0, my0, mx1, my1 = MSG_BOX
    card = Image.new('RGBA', (mx1 - mx0, my1 - my0), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle([2, 2, card.width - 3, card.height - 3], 34, fill=(48, 18, 40, 235), outline=LABEL + (255,), width=4)
    msg_card = np.array(card)
    lab_font = F('Bold', 48); timer = emoji_img('⏱', 44)
    if C and C.get('open') and not first:
        o = C['open']; WB = K.blank(grab(cap, sc['tc'] - .35)); GB = K.blank(grab(cap, sc['tq'] - .25))
        wl = K.layout([(f"#{n - 1}{K.gen_suffix(n - 1)} CEVABI", 34, K.YELLOW, 'Bold'), (o['recap'], 36, K.GRAY, 'Medium'),
                       (o['big'], 80, K.WHITE, 'Bold')], y_top=K.CARD[1] + 46, gap=20)
        for im, x, y, _ in wl: K.paste(WB, im, x, y)
        why = K.layout([(o['why'], 40, K.GRAY, 'Medium')], y_top=K.CARD[3] - 120)[0]
        stamp = np.array(Image.open(STAMP))
        gl = K.layout([(o['answer'], 96, K.GREEN, 'Bold')] + [(l, 42, K.GREEN_SOFT if i else K.WHITE, 'Bold') for i, l in enumerate(o['lines'])], gap=26)
        GB0 = GB.copy(); K.paste(GB0, *gl[0][:3])
    def custom_open(tt):
        if tt < P['correct']['t0'] - .02:
            f = WB.copy(); ts = P['wrong2']['t0']
            if tt >= ts:
                k = (tt - ts) / .22; sc_ = 1.6 - .6 * min(1, k) ** .5
                K.paste(f, stamp, (W - stamp.shape[1]) // 2, 850, min(1, k * 1.5), sc_)
                K.paste(f, *why[:3], a=min(1, (tt - ts - .15) / .25))
            return f
        lt = tt - P['correct']['t0']; f = GB0.copy(); d = P['correct']['t1'] - P['correct']['t0']
        for i, (im, x, y, _) in enumerate(gl[1:]):
            a = min(1, (lt - (.35 + i * d * .35)) / .3)
            if a > 0: K.paste(f, im, x, y + int(16 * (1 - a)), a)
        green_check(f, lt); return f
    # 3) kare üretici
    def frame(tt):
        # önceki cevap bölümü
        if not first and tt < q_start - S['XF'] / 2 and C and C.get('open'):
            return custom_open(tt)
        if not first and tt < q_start - S['XF'] / 2:
            pw, pc = P['wrong'], P['correct']
            if tt < pc['t0']:
                ot = min(sc['tc'] - .07, pw['a'] + tt)
                f = grab(cap, ot)
            else:
                k = (tt - pc['t0']) / max(.1, (pc['t1'] - pc['t0']))
                ot = sc['tc'] + .12 + min(1, k) * (sc['tq'] - sc['tc'] - .3)
                f = grab(cap, ot).copy()
                green_check(f, tt - pc['t0'])
            return f
        f = Q.copy()
        if tt < q_start + S['XF'] / 2 and not first:                    # hızlı geçiş
            a = ease((tt - (q_start - S['XF'] / 2)) / S['XF'])
            pc = P['correct']
            if C and C.get('open'): prev = custom_open(pc['t1'])
            else: prev = grab(cap, sc['tq'] - .18).copy(); green_check(prev, 9)
            return cv2.addWeighted(prev, 1 - a, f, a, 0)
        # soru vurguları (sesle senkron)
        for a, b, box in emph:
            if a - .05 <= tt <= b + .35:
                k = (tt - a) / max(.25, b - a)
                pulse = math.sin(min(1, max(0, k)) * math.pi)
                bw = box[2] - box[0]; smax = min(.055, (CARD[2] - CARD[0] - 30 - bw) / max(1, bw))
                zoom_patch(f, Q, box, 1 + max(.012, smax) * pulse, glow=.55 * pulse)
        if qb:
            base = .025 * (.5 + .5 * math.sin(tt * 2 * math.pi / 1.4))           # hafif nabız
            hit = max(0, 1 - abs(tt - qmark_hit) / .35) * .10                    # "kaç?" anında vurgu
            last = 0
            if T_close - 1 <= tt < T_close: last = .12 * math.sin((tt - (T_close - 1)) * math.pi)  # son saniye
            zoom_patch(f, Q, qb, 1 + base + hit + last, glow=(hit + last) * 4)
        if T_cd <= tt < T_close:                                              # geri sayım
            f[HEADER_Y[0]:HEADER_Y[1]] = header_think
            k = (tt - T_cd) / S['COUNTDOWN_SECS']; num = S['COUNTDOWN_SECS'] - int(tt - T_cd)
            draw_bar(f, 1 - k, num, tt - T_cd - int(tt - T_cd), lab_font, timer)
        elif tt >= T_close:                                                   # kapanış: soru yerinde kalır
            a = ease((tt - T_close) / .25)
            paste(f, msg_card, mx0, my0 + int(18 * (1 - a)), a)
            hs = [ln.shape[0] for ln in msg_lines]; y = my0 + ((my1 - my0) - sum(hs)) // 2
            for i, ln in enumerate(msg_lines):
                aa = ease((tt - T_close - .08 * i) / .25)
                paste(f, ln, (W - ln.shape[1]) // 2, y + int(14 * (1 - aa)), aa); y += hs[i]
        return f

    def green_check(f, lt):
        """Doğru cevap için yeşil doğrulama animasyonu: kart çevresinde parlama + onay rozeti."""
        x0, y0, x1, y1 = CARD
        if lt < .9:
            k = lt / .9; grow = int(26 * k)
            im = Image.new('RGBA', (x1 - x0 + 2 * grow + 20, y1 - y0 + 2 * grow + 20), (0, 0, 0, 0))
            ImageDraw.Draw(im).rounded_rectangle([10, 10, im.width - 11, im.height - 11], 46 + grow, outline=(120, 230, 110, 255), width=10)
            paste(f, np.array(im), x0 - grow - 10, y0 - grow - 10, .6 * (1 - k))
        s = back(lt / .35); r = int(46 * s)
        if r > 2:
            cx, cy = x1 - 40, y0 + 40
            cv2.circle(f, (cx, cy), r + 6, (40, 120, 40), -1, cv2.LINE_AA)
            cv2.circle(f, (cx, cy), r, (90, 210, 90), -1, cv2.LINE_AA)
            pts = np.array([[cx - r * .45, cy + r * .02], [cx - r * .1, cy + r * .38], [cx + r * .5, cy - r * .35]], np.int32)
            cv2.polylines(f, [pts], False, (255, 255, 255), max(3, int(r * .2)), cv2.LINE_AA)

    def draw_bar(f, frac, num, sub, font, timer):
        y0 = BAR['label_y'] - 40; f[y0:y0 + clean_bar.shape[0]] = clean_bar
        x0, x1, b0, b1 = BAR['x0'], BAR['x1'], BAR['y0'], BAR['y1']; r = (b1 - b0) // 2
        im = Image.new('RGBA', (x1 - x0 + 4, b1 - b0 + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, x1 - x0, b1 - b0], r, fill=TRACK + (255,))
        fw = max(b1 - b0, int((x1 - x0) * frac))
        grad = np.zeros((b1 - b0, fw, 4), np.uint8)
        for i in range(fw):
            u = i / max(1, (x1 - x0)) * 2; j = min(1, int(u)); v = u - j
            c = [GRAD[j][ch] * (1 - v) + GRAD[min(2, j + 1)][ch] * v for ch in range(3)]
            grad[:, i, :3] = c; grad[:, i, 3] = 255
        mask = Image.new('L', (fw, b1 - b0), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, fw - 1, b1 - b0 - 1], r, fill=255)
        gi = Image.fromarray(grad); gi.putalpha(mask); im.alpha_composite(gi, (0, 0))
        paste(f, np.array(im), x0, b0)
        s = 1 + .18 * max(0, 1 - sub / .25)                                   # rakam her saniye hafifçe zıplar
        lab = Image.new('RGBA', (220, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(lab)
        lab.alpha_composite(timer, (40, 22)); d.text((100, 45), str(num), font=font, fill=LABEL, anchor='lm')
        lab = lab.resize((int(220 * s), int(90 * s)), Image.LANCZOS)
        paste(f, np.array(lab), W // 2 - lab.width // 2 - 10, BAR['label_y'] - lab.height // 2)

    # 4) ses kurgusu
    def audio():
        mix = np.zeros(int(TOTAL * SR) + SR, np.float32)
        speech = [(p['a'], p['b']) for p in place if p['src'] == 'o']
        allspeech = [tuple(x) for x in D.get('all_speech', speech)]
        bed = bed_from(orig, allspeech) * S['BED_VOL']
        reps = int(np.ceil(len(mix) / max(1, len(bed)))) + 1
        bedl = np.concatenate([bed] * reps)[:len(mix)]
        # döngü: son LOOP_XF saniyede yatak başlangıcına yumuşak geçiş
        k = int(S['LOOP_XF'] * SR); e = int(TOTAL * SR); r = np.linspace(0, 1, k, dtype=np.float32)
        bedl[e - k:e] = bedl[e - k:e] * (1 - r) + bedl[:k] * r
        mix += bedl
        for p in place:
            srcw = newv if p['src'] == 'n' else orig
            x = srcw[int(p['a'] * SR):int(p['b'] * SR)].copy(); m = int(.025 * SR)
            x[:m] *= np.linspace(0, 1, m); x[-m:] *= np.linspace(1, 0, m)
            s = int(p['t0'] * SR); mix[s:s + len(x)] += x
        def sfx(name, at):
            if name not in S['SFX']: return
            fn, peak, lp = S['SFX'][name]
            x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{SFX_DIR}/{fn}', '-af', f'lowpass=f={lp},afade=t=out:st=0.25:d=0.2',
                                              '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32).copy()
            x = x * (10 ** (peak / 20) / max(1e-6, np.abs(x).max()))
            s = int(at * SR)
            if s < 0: x = x[-s:]; s = 0
            mix[s:s + len(x)] += x[:max(0, len(mix) - s)]
        for i in range(S['COUNTDOWN_SECS']): sfx('tick', T_cd + i)          # her saniye tık
        sfx('sure_bitti', T_close)                                          # süre bitti → kapanış
        if not first:
            if 'wrong2' in P: sfx('damga', P['wrong2']['t0'] - .03)        # yeni bölümlerde YANLIŞ damgası
            sfx('dogru', P['correct']['t0'] - .05)                          # doğru cevap
            sfx('gecis', q_start - S['XF'] / 2 - .05)                       # yeni soruya geçiş
        mix = mix[:e]
        return np.clip(mix, -1, 1)

    info = dict(total=TOTAL, q_start=q_start, q_end=q_end, countdown=(T_cd, T_close), closing=(T_close, TOTAL),
                orig_dur=sc['dur'], rows=len(rows), qbox=qb)
    if stills is not None:
        named = dict(Q=(q_start + q_end) / 2 + .2, D=T_cd + 1.5, C=T_close + 1.2, A=.9, B=(P['correct']['t0'] + 1.6) if not first else .5, W2=(P['wrong2']['t0'] + .6) if 'wrong2' in P else 1.5)
        for s in stills: cv2.imwrite(f'{OUT_DIR}/still_{n}_{s}.jpg', frame(named.get(s) or float(s)))
        return info
    os.makedirs(OUT_DIR, exist_ok=True)
    tmp = f'{OUT_DIR}/.tk_{n}_v.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for fi in range(int(round(TOTAL * FPS))): p.stdin.write(frame(fi / FPS).tobytes())
    p.stdin.close(); p.wait()
    out = f'{OUT_DIR}/' + OUT_NAME.format(n=n)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-i', tmp, '-map', '1:v', '-map', '0:a',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out + '.part.mp4'], input=audio().tobytes(), check=True)
    os.replace(out + '.part.mp4', out); os.remove(tmp)
    return info

if __name__ == '__main__':
    arg = sys.argv[1]
    eps = range(1, 17) if arg == 'all' else [int(arg)]
    if '--still' in sys.argv:
        st = sys.argv[sys.argv.index('--still') + 1:]
        for n in eps: print(n, build(n, stills=st))
    else:
        for n in eps: print(n, build(n))
