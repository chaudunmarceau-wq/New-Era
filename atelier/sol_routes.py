# textures de sol illustrées (v192), sans couture, 512×512 pour 2 × 2 cases : asphalte, paves, dalles, terre
import numpy as np, cv2, os
N = 512; OUT = '/home/claude/v192/sol'; os.makedirs(OUT, exist_ok=True)
def rgb(h): return np.array([int(h[i:i+2], 16) for i in (4, 2, 0)], np.float32)
class Q:
    def __init__(s, g): s.r = np.random.default_rng(g)
def bruit(r, g):
    t = np.tile(r.random((g, g)).astype(np.float32), (3, 3)); b = cv2.resize(t, (3*N, 3*N), interpolation=cv2.INTER_CUBIC); return b[N:2*N, N:2*N]
def nappe(r, gs=((3, .5), (7, .3), (17, .2))):
    n = sum(bruit(r, g) * p for g, p in gs); return (n - n.min()) / (n.max() - n.min())
def rampe(v, hexs, pos):
    c = np.array([rgb(h) for h in hexs]); return np.stack([np.interp(v, pos, c[:, k]) for k in range(3)], -1).astype(np.float32)
def touches(img, r, n, L, e, force, angs, dv):
    """Des coups de pinceau : ellipses de la couleur locale, un peu plus claires ou plus sombres."""
    big = np.tile(img, (1, 1, 1)).copy(); src = img.copy()
    for _ in range(n):
        x, y = r.random(2) * N; c = src[int(y) % N, int(x) % N] * (1 + r.uniform(-dv, dv)); a = r.choice(angs) + r.normal(0, 9)
        l_, e_ = r.uniform(*L), r.uniform(*e); al = r.uniform(*force)
        m = np.zeros((N, N), np.uint8)
        R = int(l_ + 3); x0, y0 = int(x) - R, int(y) - R; p = np.zeros((2*R+1, 2*R+1), np.uint8)
        cv2.ellipse(p, ((R) * 16, (R) * 16), (int(l_ * 16), int(e_ * 16)), a, 0, 360, 255, -1, cv2.LINE_AA, 4)
        ys = np.arange(y0, y0 + 2*R + 1) % N; xs = np.arange(x0, x0 + 2*R + 1) % N; ix = np.ix_(ys, xs)
        f = (p.astype(np.float32) / 255 * al)[..., None]; big[ix] = big[ix] * (1 - f) + c * f
    return big
def flou(im, s):
    t = np.tile(im, (3, 3, 1)) if im.ndim == 3 else np.tile(im, (3, 3)); t = t[N-64:2*N+64, N-64:2*N+64]
    return cv2.GaussianBlur(t, (0, 0), s)[64:64+N, 64:64+N]
def poly(M, pts, val):
    for dx in (-N, 0, N):
        for dy in (-N, 0, N): cv2.fillPoly(M, [np.round((pts + (dx, dy)) * 16).astype(np.int32)], val, cv2.LINE_AA, 4)
def pierre(cx, cy, w, h, r, ang=0.0, rond=0.28, jit=0.05):
    """Un pavé : rectangle aux coins ronds, un peu irrégulier."""
    n = 28; t = np.linspace(0, 2*np.pi, n, endpoint=False); k = 2 / rond / 2.2
    x = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (1/k*1.1) * w / 2; y = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (1/k*1.1) * h / 2
    j = 1 + jit * np.sin(t * 2 + r.uniform(0, 6)) * r.uniform(0.3, 1) + jit * .6 * np.sin(t * 3 + r.uniform(0, 6)); x, y = x * j, y * j
    c, s = np.cos(ang), np.sin(ang); return np.stack([cx + x * c - y * s, cy + x * s + y * c], -1)
def pose(base, P, cols, r, joint_dec=2.0, lum=(1.13, .84), ep=2.2):
    """Pose les pierres : ombre du joint, corps, liseré clair en haut à gauche, sombre en bas à droite."""
    img = base.copy(); om = np.zeros((N, N), np.uint8)
    for p in P: poly(om, p + joint_dec, 255)
    img *= (1 - .30 * flou(om.astype(np.float32) / 255, 1.6))[..., None]
    for p, c in zip(P, cols):
        for q, k in ((p, lum[1]), (p - ep * .55, lum[0]), ):
            m = np.zeros((N, N), np.uint8); poly(m, q, 255); poly(m2 := np.zeros((N, N), np.uint8), p, 255)
            f = (np.minimum(m, m2).astype(np.float32) / 255)[..., None]; img = img * (1 - f) + c * k * f
        ce = p.mean(0); q = ce + (p - ce) * (1 - 2.0 * ep / np.abs(p - ce).max(0)); m = np.zeros((N, N), np.uint8); poly(m, q, 255)
        f = flou(m.astype(np.float32) / 255, .8)[..., None]; img = img * (1 - f) + c * f
    return img
def fin(nom, img): cv2.imwrite(f'{OUT}/{nom}.png', np.clip(img, 0, 255).astype(np.uint8))

# l'asphalte : gris-bleu doux, peint, quelques gravillons clairs et de fines réparations
r = np.random.default_rng(4); n = nappe(r); im = rampe(n, ['62646B', '6E7076', '7A7B80', '87878A'], [0, .4, .7, 1])
im = touches(im, r, 1500, (8, 24), (2.5, 5), (.25, .5), (0, 90), .10)
for _ in range(420):
    x, y = r.random(2) * N; c = (178, 172, 168) if r.random() < .6 else (82, 76, 72); cv2.circle(im, (int(x*16), int(y*16)), int(r.uniform(.6, 1.3)*16), c, -1, cv2.LINE_AA, 4)
fin('asphalte', flou(im, .5))
# les pavés : grès des Vosges, en rangs décalés, tons rosés et sable
r = np.random.default_rng(8); base = rampe(nappe(r), ['7A6A5C', '8C7B69'], [0, 1]); P, C = [], []
T = [rgb(h) for h in ('CBB094', 'D3BA9A', 'C4A488', 'D8C3A2', 'BFA18C', 'CDB39A', 'C6B296')]; R = 16; h = N / R; k = 11
for j in range(R):
    w = N / k; dec = (j % 2) * w / 2
    larg = r.uniform(.86, 1.14, k); larg *= k / larg.sum(); x = dec
    for i in range(k):
        l = larg[i] * w; P.append(pierre(x + l/2, (j + .5) * h, l - 4.2, h - 4.2, r, r.normal(0, .018), jit=.035)); x += l
        C.append(T[r.integers(len(T))] * r.uniform(.93, 1.06))
im = pose(base, P, C, r); im = touches(im, r, 2600, (3, 9), (1.2, 2.6), (.2, .45), (0, 20, -20), .09); fin('paves', flou(im, .45))
# les dalles des trottoirs : pierre claire, trois par case
r = np.random.default_rng(5); base = rampe(nappe(r), ['A79C88', 'B7AC97'], [0, 1]); P, C = [], []; T = [rgb(h) for h in ('E4DAC4', 'DDD2BA', 'EAE1CD', 'D6CCB8')]; k = 6; w = N / k
for j in range(k):
    for i in range(k): P.append(pierre((i + .5) * w, (j + .5) * w, w - 5, w - 5, r, 0, rond=.13, jit=.008)); C.append(T[r.integers(4)] * r.uniform(.97, 1.03))
im = pose(base, P, C, r, 2.2, (1.07, .87), 3); im = touches(im, r, 1500, (6, 18), (2, 4), (.18, .4), (0, 90, 35), .05); fin('dalles', flou(im, .5))
# la terre : chemin ocre, ornières douces, cailloux et brins
r = np.random.default_rng(6); im = rampe(nappe(r), ['A87F54', 'BC9264', 'CBA473', 'DAB885'], [0, .4, .7, 1]); im = touches(im, r, 1700, (8, 26), (2.5, 5.5), (.25, .5), (-15, 20, 70), .10); P, C = [], []
for _ in range(46): x, y = r.random(2) * N; s = r.uniform(5, 12); P.append(pierre(x, y, s * 1.3, s, r, r.uniform(0, 3), .5, .08)); C.append(rgb(r.choice(['C9BBA2', 'B0A28C', 'D8CBB2'])))
im = pose(im, P, C, r, 1.6, (1.12, .82), 1.4)
for _ in range(60):
    x, y = r.random(2) * N
    for b in range(4): a = r.uniform(-.6, .6); l = r.uniform(5, 9); cv2.line(im, (int(x*16), int(y*16)), (int((x + a*l)*16), int((y - l)*16)), tuple(float(v) for v in rgb(r.choice(['8FA850', 'A4BC60', '7C9646']))), 1, cv2.LINE_AA, 4)
fin('terre', flou(im, .5))
Z = np.hstack([cv2.imread(f'{OUT}/{n}.png') for n in ('asphalte', 'paves', 'dalles', 'terre')]); cv2.imwrite('/tmp/sol2.png', cv2.resize(Z, None, fx=.8, fy=.8, interpolation=cv2.INTER_AREA))
