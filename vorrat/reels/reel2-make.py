import sys, subprocess, os
sys.path.insert(0, '/home/claude/feiertage')
from make import font, wrap, BG, INK, RED
from PIL import Image, ImageDraw
import numpy as np, cv2

W, H, FPS = 1080, 1920, 30
WHITE = (255, 255, 255)
C = '/home/claude/leanfach-media/vorrat/clips/'
FR = '/home/claude/reel2/fr/'
DIALOG = '/home/claude/leanfach-media/vorrat/stimmen/reel2-vorsaetze-v1.mp3'
MUSIK = '/home/claude/reel2/musik-gitarre.wav'
logo = Image.open('/home/claude/v2/logo.png').convert('RGBA')
SPEECH_END = 42.40
END = 44.40

# Untertitel-Zeilen: (start, ende, sprecher, text, einblendung)
L = [
    (0.00, 5.00, 'tom', 'Ab 1. Januar: jeden Tag Sport, kein Zucker, Spanisch lernen und um fünf Uhr aufstehen.', 'vier'),
    (5.00, 8.40, 'shiv', 'Alles gleichzeitig?', None),
    (8.40, 10.90, 'shiv', 'Das ist kein Plan, das ist ein Stapel.', None),
    (10.90, 12.95, 'tom', 'Und was soll ich sonst machen?', None),
    (12.95, 17.30, 'shiv', 'Kaizen. Das heißt: kleine Schritte, aber jeden Tag.', 'kaizen'),
    (17.30, 21.45, 'shiv', 'Nimm einen Vorsatz. Mach ihn so klein, dass er fast lächerlich ist.', 'schritte'),
    (21.45, 23.00, 'shiv', 'Zwei Minuten Sport.', 'schritte'),
    (23.00, 25.75, 'shiv', 'Und nach einer Woche legst du eine Stufe drauf.', 'schritte'),
    (25.75, 27.95, 'tom', 'Zwei Minuten bringen doch nichts.', None),
    (27.95, 32.85, 'shiv', 'Zwei Minuten, die du wirklich machst, bringen mehr als eine Stunde, die du nur planst.', None),
    (32.85, 36.20, 'tom', 'Okay. Ich fang mit den Laufschuhen an.', None),
    (36.20, 39.00, 'shiv', 'Und du? Welchen Vorsatz fängst du so an?', 'frage'),
    (39.00, SPEECH_END, 'shiv', 'A, B, C oder einen ganz eigenen?', 'frage'),
]
# Welche Stufe von "schritte" ist aktiv
def step_k(t): return 0 if t < 21.45 else (1 if t < 23.0 else 2)

# Bildspur: (start, ende, art, quelle, param)  clip: Startzeit im Clip; still: (zoom_von, zoom_bis, fokus_y)
V = [
    (0.00, 5.00, 'clip', C + 'tom-vorsatzliste.mp4', 0.0),
    (5.00, 10.90, 'clip', C + 'shiv-lacht-erklaert.mp4', 0.0),
    (10.90, 12.95, 'clip', C + 'tom-skeptisch.mp4', 0.0),
    (12.95, 17.30, 'still', FR + 'f1.jpg', (1.00, 1.10, 0.30)),
    (17.30, 21.45, 'still', FR + 'f2.jpg', (1.04, 1.14, 0.35)),
    (21.45, 25.75, 'still', FR + 'f3.jpg', (1.02, 1.12, 0.55)),
    (25.75, 27.95, 'clip', C + 'tom-skeptisch.mp4', 2.6),
    (27.95, 32.85, 'still', FR + 'f4.jpg', (1.12, 1.02, 0.30)),
    (32.85, 36.20, 'clip', C + 'tom-schuhe.mp4', 1.2),
    (36.20, 39.00, 'still', FR + 'f5.jpg', (1.00, 1.08, 0.40)),
    (39.00, SPEECH_END, 'still', FR + 'f6.jpg', (1.04, 1.12, 0.30)),
]

def rr(d, box, r, **k): d.rounded_rectangle(box, r, **k)

def pill(d, cx, y, text, f, fill, color, pad=40, h=None):
    tw = d.textlength(text, font=f); h = h or int(f.size * 1.6)
    rr(d, (cx - tw / 2 - pad, y, cx + tw / 2 + pad, y + h), h // 2, fill=fill)
    d.text((cx - tw / 2, y + (h - f.size * 1.18) / 2), text, font=f, fill=color)
    return y + h

PH = {'vier': 128, 'kaizen': 230, 'schritte': 84, 'frage': 428}

def overlay(seg, sub_k=0, pop=1.0):
    s0, s1, sp, txt, prop = seg
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = font(int(54 * pop))
    ln = wrap(d, txt, font(54), 880)
    lh = int(54 * 1.28); hh = len(ln) * lh + 56
    ytop = 1560 - hh // 2
    rr(d, (60, ytop, W - 60, ytop + hh), 30, fill=WHITE + (245,))
    y = ytop + 26
    for s in ln:
        d.text(((W - d.textlength(s, font=f)) / 2, y), s, font=f, fill=INK); y += lh
    fn = font(44); nt = 'Tom' if sp == 'tom' else 'Shiv'
    tw = d.textlength(nt, font=fn)
    rr(d, (90, ytop - 92, 90 + tw + 60, ytop - 18), 22, fill=(RED if sp == 'shiv' else INK) + (255,))
    d.text((120, ytop - 84), nt, font=fn, fill=BG)
    y0 = ytop - 120 - PH.get(prop, 0)
    if prop == 'vier':
        pill(d, W // 2, y0, '4 Vorsätze?', font(int(78 * pop)), RED + (255,), BG)
    elif prop == 'kaizen':
        y = pill(d, W // 2, y0, 'Kaizen', font(78), RED + (255,), BG)
        pill(d, W // 2, y + 18, 'kleine Schritte, jeden Tag', font(46, 'SemiBold'), WHITE + (240,), INK)
    elif prop == 'schritte':
        ff = font(42, 'SemiBold'); items = ['1 Vorsatz', '2 Minuten', 'jede Woche +1']
        ws = [d.textlength(s, font=ff) + 60 for s in items]; gap = 18
        x = (W - sum(ws) - gap * 2) / 2
        for k, s in enumerate(items):
            act = (k == sub_k)
            pill(d, x + ws[k] / 2, y0, s, ff, (RED if act else WHITE) + (245,), BG if act else INK, pad=30, h=84)
            x += ws[k] + gap
    elif prop == 'frage':
        ff = font(50, 'SemiBold')
        for k, s in enumerate(['A  Sport', 'B  Ernährung', 'C  Lernen', 'oder: dein eigener']):
            pill(d, W // 2, y0 + k * 112, s, ff, (RED if k == 3 else WHITE) + (245,), BG if k == 3 else INK, pad=60, h=92)
    lg = logo.resize((110, 110)); im.alpha_composite(lg, (W - 170, 60))
    return im

def prep(im):
    a = np.asarray(im)
    alpha = a[:, :, 3:4].astype(np.uint16)
    pm = (a[:, :, :3].astype(np.uint16) * alpha // 255).astype(np.uint16)
    ys, xs = np.nonzero(a[:, :, 3])
    return pm, alpha, (ys.min(), ys.max() + 1)

def blend(fr, ov):
    pm, al, (y0, y1) = ov
    reg = fr[y0:y1].astype(np.uint16)
    fr[y0:y1] = (reg * (255 - al[y0:y1]) // 255 + pm[y0:y1]).astype(np.uint8)
    return fr

OV = {}
for i, seg in enumerate(L):
    if seg[4] == 'schritte':
        for k in range(3): OV[(i, k)] = prep(overlay(seg, k))
    else:
        OV[(i, 0)] = prep(overlay(seg, 0))
HOOK_POP = [prep(overlay(L[0], 0, p)) for p in (0.7, 0.8, 0.9, 1.05)]

stills = {}
def still_frame(path, z, fy):
    if path not in stills:
        im = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB)
        stills[path] = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)
    src = stills[path]
    cx, cy = W / 2, H * fy
    M = np.float32([[z, 0, cx - z * cx], [0, z, cy - z * cy]])
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

class ClipReader:
    def __init__(self, path, t0):
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(t0), '-i', path, '-vf', f'scale={W}:{H}:flags=lanczos,fps={FPS}',
                                   '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        self.last = None
    def read(self):
        b = self.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: self.last = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
        return self.last.copy()

OUT = sys.argv[1] if len(sys.argv) > 1 else 'reel2-vorsaetze-v1.mp4'
ONLY = [float(x) for x in sys.argv[2:]]  # Testbilder: Zeitpunkte als PNG statt Video

outro_bg = np.full((H, W, 3), BG, np.uint8)
oim = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(oim)
lg = logo.resize((420, 420)); oim.alpha_composite(lg, ((W - 420) // 2, 600))
ff = font(60); s = 'Lean Einfach Erklärt.'
od.text(((W - od.textlength(s, font=ff)) / 2, 1110), s, font=ff, fill=INK)
OUTRO = prep(oim)

def frame_at(t, state):
    if t >= SPEECH_END:
        fr = blend(outro_bg.copy(), OUTRO); a = min(1, (t - SPEECH_END) / 0.5)
        if a < 1: fr = (fr.astype(np.float32) * a + outro_bg * (1 - a)).astype(np.uint8)
        return fr
    vi = [i for i, v in enumerate(V) if v[0] <= t < v[1]][0]
    v0, v1, kind, path, par = V[vi]
    if kind == 'clip':
        if state.get('cur') != vi: state['r'] = ClipReader(path, par + (t - v0)); state['cur'] = vi
        fr = state['r'].read()
    else:
        state['cur'] = vi
        za, zb, fy = par; k = (t - v0) / (v1 - v0); k = k * k * (3 - 2 * k)
        fr = still_frame(path, za + (zb - za) * k, fy)
    li = [i for i, l in enumerate(L) if l[0] <= t < l[1]]
    if li:
        i = li[0]
        if i == 0 and t < 0.4: ov = HOOK_POP[min(3, int(t / 0.1))]
        elif L[i][4] == 'schritte': ov = OV[(i, step_k(t))]
        else: ov = OV[(i, 0)]
        fr = blend(fr, ov)
    return fr

if ONLY:
    for t in ONLY:
        Image.fromarray(frame_at(t, {})).save(f'test-{t:05.2f}.jpg', quality=88)
    print('test ok'); sys.exit()

enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', DIALOG, '-i', MUSIK,
                        '-filter_complex', f'[1:a]apad,atrim=0:{END}[v];[2:a]volume=0.07,atrim=0:{END},afade=t=out:st={END-1.5}:d=1.5[m];[v][m]amix=inputs=2:duration=first:normalize=0[a]',
                        '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '160k', 'tmp.mp4'], stdin=subprocess.PIPE)
state = {}
for n in range(int(END * FPS)):
    enc.stdin.write(frame_at(n / FPS, state).tobytes())
enc.stdin.close(); enc.wait()
os.replace('tmp.mp4', OUT)
print('ok', OUT)
