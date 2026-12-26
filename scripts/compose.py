import numpy as np, subprocess, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, 'build')
U = os.path.join(ROOT, 'input')
OUT = sys.argv[1]
W, H, FPS = 1080, 1920, 30
SPEED = 0.8
XF = 0.8  # crossfade seconds

GRADE = ("eq=contrast=1.07:saturation=1.12:gamma=1.08:brightness=0.02,"
         "colorbalance=rs=0.04:gs=0.0:bs=-0.05:rm=0.05:gm=0.01:bm=-0.04:rh=0.02:bh=-0.03,"
         "unsharp=5:5:0.4")

def load(path):
    vf = f"setpts=PTS/{SPEED},fps={FPS},scale={W}:{H}:flags=lanczos,{GRADE}"
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', vf, '-an', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                       capture_output=True, check=True)
    a = np.frombuffer(p.stdout, np.uint8)
    return a.reshape(-1, H, W, 3)

A = load(f'{U}/IMG_6021.mp4')
Bc = load(f'{U}/IMG_6022.mp4')
nx = int(XF * FPS)
TOTAL = len(A) + len(Bc) - nx
print('frames', len(A), len(Bc), TOTAL, TOTAL / FPS, file=sys.stderr)

# ---------- fonts ----------
F = os.path.join(ROOT, 'fonts')
def font(name, size, wght=None):
    f = ImageFont.truetype(f'{F}/{name}', size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f
SCRIPT = font('GreatVibes-Regular.ttf', 104)
SCRIPT_BIG = font('GreatVibes-Regular.ttf', 150)
SUB = font('CormorantGaramond-Italic%5Bwght%5D.ttf', 50, 500)
CAPS = font('PlayfairDisplay%5Bwght%5D.ttf', 30, 500)

CREAM = (248, 236, 210)
GOLD = (222, 184, 116)

def text_layer(txt, fnt, color, spacing=0, shadow=10):
    """RGBA image with soft shadow, tight around text."""
    l, t, r, b = fnt.getbbox(txt)
    w = r - l + 2 * spacing * len(txt) + 80; h = b - t + 80
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    def draw(dd, fill):
        if spacing:
            x = 40
            for ch in txt:
                dd.text((x, 40 - t), ch, font=fnt, fill=fill)
                x += fnt.getlength(ch) + spacing
        else:
            dd.text((40 - l, 40 - t), txt, font=fnt, fill=fill)
    sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    draw(ImageDraw.Draw(sh), (0, 0, 0, 190))
    sh = sh.filter(ImageFilter.GaussianBlur(shadow))
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    draw(ImageDraw.Draw(glow), color + (90,))
    glow = glow.filter(ImageFilter.GaussianBlur(6))
    img = Image.alpha_composite(sh, glow)
    draw(ImageDraw.Draw(img), color + (255,))
    if spacing:  # trim right
        bb = img.getbbox(); img = img.crop((0, 0, min(w, bb[2] + 40), h))
    return np.asarray(img).astype(np.float32) / 255

def ornament(width):
    img = Image.new('RGBA', (width + 80, 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(img); cx = (width + 80) // 2; cy = 30
    for sgn in (-1, 1):
        d.line([(cx + sgn * 22, cy), (cx + sgn * width // 2, cy)], fill=GOLD + (230,), width=2)
        d.ellipse([cx + sgn * width // 2 - 4, cy - 4, cx + sgn * width // 2 + 4, cy + 4], fill=GOLD + (230,))
    d.polygon([(cx, cy - 12), (cx + 12, cy), (cx, cy + 12), (cx - 12, cy)], outline=GOLD + (255,), width=2)
    d.polygon([(cx, cy - 5), (cx + 5, cy), (cx, cy + 5), (cx - 5, cy)], fill=GOLD + (255,))
    return np.asarray(img).astype(np.float32) / 255

def over(frame, layer, x, y, alpha=1.0, mask=None):
    h, w = layer.shape[:2]
    x0, y0 = int(round(x)), int(round(y))
    xs, ys = max(0, -x0), max(0, -y0)
    xe, ye = min(w, W - x0), min(h, H - y0)
    if xe <= xs or ye <= ys or alpha <= 0: return
    L = layer[ys:ye, xs:xe]
    a = L[..., 3:4] * alpha
    if mask is not None: a = a * mask[None, xs:xe, None]
    reg = frame[y0 + ys:y0 + ye, x0 + xs:x0 + xe]
    reg[:] = reg * (1 - a) + L[..., :3] * 255 * a

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def ease_io(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

# ---------- subtitles: (start, end, turkish, uzbek) ----------
SUBS = [
    (0.6, 4.4, 'Bir çay içelim mi?', 'Bir piyola choy ichamizmi?'),
    (5.0, 8.6, 'Huzur, bir bardak çayda saklı', 'Xotirjamlik — bir stakan choyda yashiringan'),
    (9.6, 13.4, 'Dışarıda yağmur, içeride sıcaklık', 'Tashqarida yomg‘ir, ichkarida iliqlik'),
    (13.9, 17.4, 'Çay bahane, sohbet şahane', 'Choy — bahona, suhbat — shohona'),
]
layers = []
for s, e, tr, uz in SUBS:
    fnt = SCRIPT
    while fnt.getlength(tr) > W - 120:
        fnt = font('GreatVibes-Regular.ttf', fnt.size - 4)
    layers.append((s, e, text_layer(tr, fnt, CREAM), text_layer(uz, SUB, (255, 250, 240), shadow=8)))
ORN = ornament(300)
TAG = text_layer('ÇAY  ·  SOHBET  ·  HUZUR', CAPS, GOLD, spacing=6, shadow=6)
END1 = text_layer('Afiyet olsun', SCRIPT_BIG, CREAM)
END2 = text_layer('Yoqimli choy ichish tilaymiz', SUB, (255, 250, 240))

# ---------- static overlays ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vign = 1 - 0.38 * np.clip(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.68)) ** 2, 0, 1) ** 1.4
grad = 1 - 0.30 * np.clip((yy - 1100) / 600, 0, 1) ** 1.2 * np.clip((1950 - yy) / 300, 0, 1)
grad = grad * (1 - 0.20 * np.clip((380 - yy) / 380, 0, 1))
shade = (vign * grad)[..., None]
rng = np.random.default_rng(3)
GRAIN = [rng.normal(0, 7, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1) for _ in range(6)]

# bokeh particles
NP = 34
P = dict(x=rng.uniform(0, W, NP), y=rng.uniform(0, H, NP), r=rng.uniform(5, 26, NP),
         vy=rng.uniform(12, 40, NP), ph=rng.uniform(0, 6.28, NP), a=rng.uniform(0.10, 0.32, NP))
def sprite(r):
    s = int(r * 3); g = np.mgrid[-s:s + 1, -s:s + 1].astype(np.float32)
    d = np.sqrt(g[0] ** 2 + g[1] ** 2) / r
    return (np.clip(1.15 - d, 0, 1) ** 1.6 * (0.75 + 0.25 * np.clip(d, 0, 1)))[..., None]
SPR = [sprite(r) for r in P['r']]
BOKEH_COL = np.array([255, 205, 130], np.float32)

def bokeh(frame, t):
    for i in range(NP):
        x = (P['x'][i] + 30 * math.sin(t * 0.6 + P['ph'][i])) % W
        y = (P['y'][i] - P['vy'][i] * t) % H
        a = P['a'][i] * (0.6 + 0.4 * math.sin(t * 1.3 + P['ph'][i])) * min(1, t / 1.5)
        sp = SPR[i]; s = sp.shape[0] // 2
        x0, y0 = int(x) - s, int(y) - s
        if x0 < 0 or y0 < 0 or x0 + sp.shape[1] > W or y0 + sp.shape[0] > H: continue
        reg = frame[y0:y0 + sp.shape[0], x0:x0 + sp.shape[1]]
        reg += (BOKEH_COL - reg) * sp * a  # screen-ish

def get_frame(i):
    """crossfaded footage with slow Ken Burns zoom per clip"""
    def kb(arr, j, n, z0, z1):
        z = z0 + (z1 - z0) * ease_io(j / max(n - 1, 1))
        img = Image.fromarray(arr[min(j, len(arr) - 1)])
        cw, ch = W / z, H / z
        x0 = (W - cw) / 2; y0 = (H - ch) / 2
        return np.asarray(img.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))).astype(np.float32)
    nA = len(A)
    if i < nA - nx:
        return kb(A, i, nA, 1.0, 1.08)
    j = i - (nA - nx)
    fb = kb(Bc, j, len(Bc), 1.06, 1.0)
    if j < nx:
        fa = kb(A, i, nA, 1.0, 1.08); m = ease_io(j / nx)
        return fa * (1 - m) + fb * m
    return fb

proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                         '-i', '-', '-i', (sys.argv[2] if len(sys.argv) > 2 else f'{S}/music.wav'), '-map', '0:v', '-map', '1:a',
                         '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
                         '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
T_END = TOTAL / FPS
for i in range(TOTAL):
    t = i / FPS
    fr = get_frame(i)
    fr *= shade
    bokeh(fr, t)

    # top tag (fades in at start, out at ~4.5s)
    ta = ease((t - 0.3) / 1.0) * (1 - ease((t - 16.5) / 0.8))
    over(fr, TAG, (W - TAG.shape[1]) / 2, 150 - 10 * (1 - ease((t - 0.3) / 1.2)), ta * 0.9)

    for s, e, Lt, Lu in layers:
        if t < s - 0.1 or t > e + 0.1: continue
        tin = t - s; out = 1 - ease((t - (e - 0.6)) / 0.6)
        cy = 1330
        # script: soft left-to-right "handwriting" wipe
        w = Lt.shape[1]; prog = ease(tin / 1.4)
        edge = prog * (w + 160) - 80
        mask = np.clip((edge - np.arange(w)) / 80, 0, 1).astype(np.float32)
        over(fr, Lt, (W - w) / 2, cy - Lt.shape[0] - 10 - 6 * out + 6, out, mask)
        # ornament grows from center
        g = ease((tin - 0.5) / 0.9)
        ow = ORN.shape[1]; vis = g * ow / 2
        om = np.clip((vis - np.abs(np.arange(ow) - ow / 2)) / 20, 0, 1).astype(np.float32)
        om[ow // 2 - 20: ow // 2 + 20] = np.clip(g * 3, 0, 1)
        over(fr, ORN, (W - ow) / 2, cy + 8, out * 0.95, om)
        # uzbek line: fade + rise
        u = ease((tin - 0.9) / 0.9)
        over(fr, Lu, (W - Lu.shape[1]) / 2, cy + 62 + 22 * (1 - u), u * out * 0.95)

    # end card
    if t > 17.2:
        k = ease((t - 17.2) / 1.0)
        fr *= 1 - 0.35 * k
        sc = 0.94 + 0.06 * k
        over(fr, END1, (W - END1.shape[1]) / 2, 820 + 20 * (1 - k), k)
        over(fr, END2, (W - END2.shape[1]) / 2, 1010 + 20 * (1 - ease((t - 17.6) / 1.0)), ease((t - 17.6) / 1.0) * 0.95)
        over(fr, ORN, (W - ORN.shape[1]) / 2, 990, k * 0.9)

    fr += GRAIN[i % 6]
    # fade in / out
    fr *= min(1, ease(t / 0.7)) * min(1, (T_END - t) / 0.9 + 0.0 if T_END - t < 0.9 else 1)
    proc.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    if i % 60 == 0: print(i, file=sys.stderr)
proc.stdin.close(); proc.wait()
print('done', OUT, T_END)
