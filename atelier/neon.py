# neon.py (v224) — « Ville néon » : enseignes, écrans et lanternes accrochés aux immeubles modernes (de jour et de nuit), sans Blender
import cairocffi as C, json, base64, io, math, random, sys
import numpy as np, cv2
from PIL import Image
MO = json.load(open('/home/claude/v224/mo.json')); S = .48; PX, PT = 34, 40
COL = dict(rose='FF3D8B', cyan='2FDFF5', jaune='FFD23F', violet='A05CFF', vert='3DF58A', rouge='FF4436', orange='FF8A2B', bleu='3D7BFF', blanc='FFFFFF')
rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
c_ = lambda n: rgb(COL.get(n, n))
KJ, SA = 'ZCOOL KuaiLe', 'Noto Sans CJK SC'
class Toile:
    """deux dessins à la fois : le jour, et ce qui brille la nuit"""
    def __init__(s, w, h):
        s.J = C.ImageSurface(C.FORMAT_ARGB32, w, h); s.L = C.ImageSurface(C.FORMAT_ARGB32, w, h); s.g = [C.Context(s.J), C.Context(s.L)]
        for g in s.g: g.translate(PX, PT)
    def plan(s, x, y, axe):          # axe : +1 suit la façade de gauche (elle descend vers la droite), -1 celle de droite
        for g in s.g: g.save(); g.transform(C.Matrix(1, S * axe, 0, 1, x, y))
    def fin(s):
        for g in s.g: g.restore()
    def peins(s, f, jour, nuit):      # f trace le chemin ; jour / nuit : (couleur, alpha) ou None = noir (cache ce qui brille derrière)
        for g, q in zip(s.g, (jour, nuit)):
            g.new_path(); f(g)
            if q is None: g.set_operator(C.OPERATOR_DEST_OUT); g.set_source_rgba(0, 0, 0, 1)
            else: g.set_source_rgba(*c_(q[0]), q[1])
            g.fill(); g.set_operator(C.OPERATOR_OVER)
    def trait(s, f, coul, w, jour=1, nuit=1, coeur=True):
        for g, a in zip(s.g, (jour, nuit)):
            g.set_line_cap(C.LINE_CAP_ROUND); g.set_line_join(C.LINE_JOIN_ROUND); g.new_path(); f(g); g.set_source_rgba(*c_(coul), a); g.set_line_width(w); g.stroke()
            if coeur: g.new_path(); f(g); r = c_(coul); g.set_source_rgba(*[v + (1 - v) * .65 for v in r], a); g.set_line_width(w * .42); g.stroke()
    def texte(s, t, x, y, corps, coul, police=SA, gras=True, larg=None, contour=True):
        for i, g in enumerate(s.g):
            g.select_font_face(police, C.FONT_SLANT_NORMAL, C.FONT_WEIGHT_BOLD if gras else C.FONT_WEIGHT_NORMAL); g.set_font_size(corps); e = g.text_extents(t); k = min(1, larg / e[2]) if larg else 1
            g.save(); g.translate(x, y); g.scale(k, 1); g.move_to(-e[2] / 2 - e[0], -e[1] - e[3] / 2); g.text_path(t); g.restore()
            r = c_(coul); g.set_source_rgba(*r, 1); g.set_line_width(corps * (.1 if corps > 17 else .05))
            if contour: g.stroke_preserve()
            g.set_source_rgba(*[v + (1 - v) * (.55 if contour else 0) for v in r], 1); g.fill()
def arrondi(x, y, w, h, r=2):
    def f(g):
        g.new_sub_path(); g.arc(x + w - r, y + r, r, -math.pi / 2, 0); g.arc(x + w - r, y + h - r, r, 0, math.pi / 2); g.arc(x + r, y + h - r, r, math.pi / 2, math.pi); g.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); g.close_path()
    return f
rect = lambda x, y, w, h: (lambda g: g.rectangle(x, y, w, h))
rond = lambda x, y, r: (lambda g: g.arc(x, y, r, 0, 2 * math.pi))
def poly(P):
    def f(g):
        g.move_to(*P[0]); [g.line_to(*p) for p in P[1:]]; g.close_path()
    return f
def ell(x, y, a, b, t0=0, t1=2 * math.pi):
    def f(g):
        g.save(); g.translate(x, y); g.scale(a, b); g.arc(0, 0, 1, t0, t1); g.restore()
    return f
# ---------------------------------------------------------------- les enseignes
def lame(T, xa, ya, cote, txt, coul, w=22, h=None, fond='1E1838'):
    """enseigne verticale perpendiculaire au mur. cote : -1 accrochée au mur de gauche (elle sort vers la gauche), +1 au mur de droite"""
    n = len(txt); h = h or n * (w - 3) + 7
    if cote < 0: T.plan(xa - w, ya + S * w, -1)
    else: T.plan(xa, ya, 1)
    b = 3 if cote > 0 else -3; x0 = 0 if cote > 0 else w          # l'épaisseur, côté rue
    T.peins(rect(-1.4, -1.4, w + 2.8, h + 2.8), ('0F0C22', 1), None); T.peins(arrondi(0, 0, w, h, 3), (fond, 1), (fond, .75)); T.trait(arrondi(1.7, 1.7, w - 3.4, h - 3.4, 2.5), coul, 1.7)
    p = (h - 5) / n
    for i, c in enumerate(txt): T.texte(c, w / 2, 2.5 + p * (i + .5), min(w - 6, p) * .98, 'blanc' if coul == 'rouge' else coul, KJ if ord(c) > 999 else SA)
    T.fin()
def bol(T, x, y, r):
    for k in (-.4, 0, .4): T.trait(lambda g, k=k: (g.move_to(x + k * r, y - r * .35), g.curve_to(x + k * r - r * .3, y - r * .7, x + k * r + r * .3, y - r * .9, x + k * r, y - r * 1.3)), 'blanc', r * .1, .9, .9, False)
    T.peins(ell(x, y, r, r * .22), ('FFE29A', 1), ('FFE29A', 1)); T.peins(lambda g: (g.arc(x, y, r, 0, math.pi), g.close_path()), ('E23B2E', 1), ('E23B2E', 1)); T.peins(rect(x - r * .4, y + r * .9, r * .8, r * .2), ('B42A20', 1), ('B42A20', 1)); T.trait(lambda g: (g.move_to(x + r * .1, y - r * .1), g.line_to(x + r * 1.05, y - r * .95)), '8A5A2B', r * .1, coeur=False); T.trait(lambda g: (g.move_to(x + r * .32, y - r * .05), g.line_to(x + r * 1.2, y - r * .8)), '8A5A2B', r * .1, coeur=False)
def tasse(T, x, y, r):
    T.trait(ell(x + r * .85, y + r * .2, r * .35, r * .32), 'blanc', r * .16, coeur=False); T.peins(lambda g: (g.move_to(x - r * .9, y - r * .4), g.line_to(x + r * .9, y - r * .4), g.curve_to(x + r * .85, y + r * .9, x + r * .4, y + r * .9, x, y + r * .9), g.curve_to(x - r * .4, y + r * .9, x - r * .85, y + r * .9, x - r * .9, y - r * .4)), ('blanc', 1), ('EFFFF6', 1)); T.peins(ell(x, y - r * .4, r * .9, r * .2), ('8ED15A', 1), ('8ED15A', 1))
    for k in (-.3, .3): T.trait(lambda g, k=k: (g.move_to(x + k * r, y - r * .75), g.curve_to(x + k * r - r * .25, y - r, x + k * r + r * .25, y - r * 1.2, x + k * r, y - r * 1.45)), 'blanc', r * .1, .9, .9, False)
def koi(T, x, y, r, coul='FF7A2B'):
    T.peins(lambda g: (g.move_to(x - r, y), g.curve_to(x - r * .5, y - r * .75, x + r * .4, y - r * .5, x + r * .6, y), g.curve_to(x + r * .4, y + r * .5, x - r * .5, y + r * .75, x - r, y)), (coul, 1), (coul, 1)); T.peins(poly([(x + r * .5, y), (x + r * 1.15, y - r * .55), (x + r * .95, y), (x + r * 1.15, y + r * .55)]), (coul, 1), (coul, 1)); T.peins(ell(x - r * .15, y - r * .15, r * .25, r * .2), ('blanc', 1), ('blanc', 1)); T.peins(rond(x - r * .65, y - r * .08, r * .09), ('10122A', 1), ('10122A', 1))
def casque(T, x, y, r):
    T.trait(ell(x, y, r * .8, r * .85, math.pi, 2 * math.pi), 'blanc', r * .2, coeur=False)
    for s in (-1, 1): T.peins(arrondi(x + s * r * .8 - r * .22, y - r * .05, r * .44, r * .75, r * .18), ('jaune', 1), ('jaune', 1))
def canette(T, x, y, r):
    T.peins(arrondi(x - r * .5, y - r, r, r * 2, r * .2), ('rouge', 1), ('rouge', 1)); T.peins(poly([(x - r * .5, y - r * .1), (x + r * .5, y - r * .5), (x + r * .5, y + r * .05), (x - r * .5, y + r * .45)]), ('blanc', 1), ('blanc', 1)); T.peins(ell(x, y - r * .95, r * .45, r * .13), ('D5DDE6', 1), ('D5DDE6', 1))
    for a, b, q in ((-.9, -.6, .13), (.9, -.8, .17), (.85, .3, .11), (-.85, .4, .16)): T.peins(rond(x + a * r, y + b * r, q * r), ('BFF6FF', .9), ('BFF6FF', .9))
def lune(T, x, y, r):
    T.peins(rond(x, y, r * .8), ('FFE9A8', 1), ('FFE9A8', 1))
    for a, b, q in ((-.3, -.2, .16), (.25, .3, .2), (.3, -.35, .1)): T.peins(rond(x + a * r, y + b * r, q * r), ('E8C878', 1), ('E8C878', 1))
    for a, b in ((-1, -.8), (1.05, -.6), (.95, .8), (-1, .65)): T.peins(rond(x + a * r, y + b * r, r * .07), ('blanc', 1), ('blanc', 1))
def bobine(T, x, y, r):
    T.peins(rond(x, y, r * .85), ('F1F4FF', 1), ('F1F4FF', 1))
    for k in range(5): a = k * 2 * math.pi / 5 - .3; T.peins(rond(x + math.cos(a) * r * .48, y + math.sin(a) * r * .48, r * .2), ('38206E', 1), ('38206E', 1))
    T.peins(rond(x, y, r * .1), ('38206E', 1), ('38206E', 1))
PUB = {'bol': (bol, '面馆', '5A1030', 'FF5A3C', 'jaune'), 'tasse': (tasse, '茶', '0E5A48', '3BC98A', 'blanc'), 'koi': (koi, '鱼', '0C3C8C', '29C3E8', 'blanc'), 'casque': (casque, '音乐', '5B1FA8', 'FF4FA0', 'blanc'),
       'canette': (canette, 'FRAIS', '0A6FA8', '6BE3F2', 'blanc'), 'lune': (lune, '月球', '141B52', '6A3FC4', 'FFE9A8'), 'bobine': (bobine, 'CINÉ', '3A1470', 'E8407A', 'jaune')}
def ecran(T, x, y, axe, w, h, pub):
    f, t, a, b, ct = PUB[pub]; T.plan(x, y, axe); T.peins(rect(-2, -2, w + 4, h + 4), ('171529', 1), None)
    for g in T.g:
        q = C.LinearGradient(0, 0, 0, h); q.add_color_stop_rgba(0, *rgb(a), 1); q.add_color_stop_rgba(1, *rgb(b), 1); g.rectangle(0, 0, w, h); g.set_source(q); g.fill(); g.save(); g.rectangle(0, 0, w, h); g.clip()
    if h > w * 1.15: r = min(w * .34, h * .2); f(T, w / 2, h * .44, r); T.texte(t, w / 2, h * .8, min(h * .2, w * .42), ct, KJ if ord(t[0]) > 999 else SA, larg=w * .86)
    else: r = min(h * .3, w * .19); f(T, w * .27, h * .55, r); T.texte(t, w * .68, h * .52, min(h * .52, w * .3), ct, KJ if ord(t[0]) > 999 else SA, larg=w * .5)
    for g in T.g: g.restore()
    T.trait(rect(-.6, -.6, w + 1.2, h + 1.2), 'cyan' if pub in ('koi', 'canette', 'tasse') else 'rose', 1.3); T.fin()
def toit(T, x, y, axe, txt, coul, corps):
    """des lettres debout sur le bord du toit"""
    T.plan(x, y, axe); p = corps * (1.02 if ord(txt[0]) > 999 else .8); w = p * len(txt)
    for i in range(len(txt)): T.trait(lambda g, i=i: (g.move_to(p * (i + .5), 0), g.line_to(p * (i + .5), -corps * .5)), '3A3550', 1.6, 1, 0, False)
    T.trait(lambda g: (g.move_to(0, -2.5), g.line_to(w, -2.5)), '3A3550', 1.8, 1, 0, False)
    for g in T.g[:1]:
        g.save(); g.translate(1.4, 1.2)
    for i, c in enumerate(txt): T.texte(c, p * (i + .5), -corps * .62, corps, coul, KJ if ord(c) > 999 else SA)
    for g in T.g[:1]: g.restore()
    T.fin()
def fil(T, x0, y0, x1, y1, coul, w=1.7, jour=.95): T.trait(lambda g: (g.move_to(x0, y0), g.line_to(x1, y1)), coul, w, jour, 1)
def lanternes(T, x0, y0, x1, y1, n):
    T.trait(lambda g: (g.move_to(x0, y0), g.line_to(x1, y1)), '4A1E1E', .8, 1, 0, False)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + .5) / n; y = y0 + (y1 - y0) * (i + .5) / n + 5.5
        T.peins(ell(x, y, 4.4, 3.9), ('E5342B', 1), ('FF5236', 1)); T.peins(ell(x, y, 1.9, 3.8), ('FF7A4A', 1), ('FFB066', 1))
        for d in (-3.9, 3.9): T.peins(rect(x - 1.8, y + d - .7, 3.6, 1.4), ('F2C14E', 1), ('F2C14E', 1))
        T.peins(rect(x - .5, y + 4.5, 1, 3), ('F2C14E', 1), ('F2C14E', .8))
def bandeau(T, x, y, axe, w, h, txt, coul, fond='241A3E'):
    T.plan(x, y, axe); T.peins(rect(-1, -1, w + 2, h + 2), ('120E22', 1), None); T.peins(rect(0, 0, w, h), (fond, 1), (fond, .8)); T.trait(rect(1, 1, w - 2, h - 2), coul, 1.1); T.texte(txt, w / 2, h / 2, h * .74, 'blanc' if coul == 'rouge' else coul, KJ if ord(txt[0]) > 999 else SA, larg=w * .9); T.fin()
# ---------------------------------------------------------------- les immeubles
C1, C2 = ['rose', 'cyan', 'jaune', 'violet', 'vert', 'rouge', 'orange'], ['cyan', 'rose', 'violet', 'jaune']
LAMES = ['火锅', '夜市', '茶馆', '酒店', '书店', '面馆', '药店', '电影院', '咖啡', 'CAFÉ', 'HÔTEL', '音乐', '理发', '饺子']; TOITS = ['大酒店', 'NÉON', '夜市', 'HÔTEL', '电影院', 'CINÉMA', '茶楼', '好运']; BAND = ['面馆', 'BAR', '超市', '花店', 'RAMEN', '茶', '书店', '饺子', 'MARCHÉ']
def immeuble(T, R, et):      # et : 4 ou 6 niveaux ; dalles tous les 41 px
    xc, xl, xr = 107, 8, 207; bas = 246 if et == 4 else 329; dal = lambda k: 122 + 41 * k; N = 3 if et == 4 else 5      # (y au coin de devant)
    ca, cb = R.sample(C1, 2)
    for k in range(0, N + 1, 1 if et == 4 else 2): c = ca if k % 2 == 0 or et != 4 else cb; fil(T, xl + 1, dal(k) - S * (xc - xl), xc, dal(k), c); fil(T, xc, dal(k), xr - 1, dal(k) - S * (xr - xc), c)
    pubs = R.sample(list(PUB), 3); g = R.random() < .5
    # un grand écran d'un côté, des enseignes de l'autre
    e0 = R.choice((0, 1)) if et == 4 else R.choice((0, 1, 2)); hh = 41 * (2 if et == 4 else R.choice((2, 3))) - 9
    if g: ecran(T, xl + 16, dal(e0) + 7 - S * (xc - xl - 16), 1, 66, hh, pubs[0])
    else: ecran(T, xc + 16, dal(e0) + 7 - S * 16, -1, 68, hh, pubs[0])
    L = R.sample(LAMES, 4); K = R.sample(C1, 4)
    q = [(xl + 4, 1), (xl + 50, 2)] if not g else [(xc + 34, 1), (xr - 6, 0)]
    for i, (x, k) in enumerate(q):
        k = min(N - 2, k + R.choice((0, 1)) + (1 if et == 6 else 0))
        if not g: lame(T, x + 10, dal(k) + 4 - S * (xc - x - 10), -1, L[i], K[i])
        else: lame(T, x - 6, dal(k) + 4 - S * (x - 6 - xc), 1, L[i], K[i])
    lame(T, *((xr - 3, dal(0) + 10 - S * (xr - 3 - xc), 1) if not g else (xl + 3, dal(0) + 10 - S * (xc - xl - 3), -1)), L[2], K[2])
    t = R.choice(TOITS); cp = min(26, 84 / len(t) * (1 if ord(t[0]) > 999 else 1.25))
    if R.random() < .5: toit(T, xl + 8, 116 - S * (xc - xl - 8), 1, t, K[3], cp)
    else: toit(T, xc + 10, 116 - S * 10, -1, t, K[3], cp)
    bandeau(T, xl + 24, bas + 4 - S * (xc - xl - 24), 1, 66, 12, R.choice(BAND), R.choice(C1)); lanternes(T, xc + 4, bas + 2, xr - 14, bas + 2 - S * (xr - 14 - xc), 6)
def bloc(T, R, xl, xr, tl, bl, ca):       # un corps de tour : ses arêtes en lumière (tl, bl : haut et bas au coin gauche)
    xc = 88; d = S * (xc - xl)
    for x, y in ((xl, 0), (xc, d), (xr, 0)): fil(T, x, tl + y, x, bl + y, ca, 1.8)
    fil(T, xl, tl, xc, tl + d, ca); fil(T, xc, tl + d, xr, tl, ca)
def tour(T, R):
    ca, cb, cc = R.sample(C1, 3); bloc(T, R, 30, 147, 85, 138, cb); bloc(T, R, 20, 156, 150, 326, ca); pubs = R.sample(list(PUB), 3); xc = 88; g = R.random() < .5
    y = lambda x, h: 150 + S * (min(x, 2 * xc - x) - 20) + h
    if g: ecran(T, 27, y(27, 16), 1, 52, 84, pubs[0]); lame(T, 118, y(118, 22), 1, R.choice(LAMES), cb); lame(T, 146, y(146, 74), 1, R.choice(LAMES), cc); ecran(T, 97, y(97, 118), -1, 50, 36, pubs[1])
    else: ecran(T, 97, y(97, 16), -1, 52, 84, pubs[0]); lame(T, 56, y(56, 22), -1, R.choice(LAMES), cb); lame(T, 27, y(27, 74), -1, R.choice(LAMES), cc); ecran(T, 27, y(27, 118), 1, 50, 36, pubs[1])
    t = R.choice(['NÉON', '大酒店', 'HÔTEL', '好运']); cp = min(20, 52 / len(t) * (1 if ord(t[0]) > 999 else 1.25))
    if g: toit(T, 33, 83, 1, t, cc, cp)
    else: toit(T, 92, 108, -1, t, cc, cp)
    lanternes(T, 90, 362, 146, 362 - S * 56, 5); bandeau(T, 32, 337, 1, 50, 11, R.choice(BAND), cb)
def gratte(T, R):
    ca, cb, cc = R.sample(C1, 3); bloc(T, R, 42, 133, 127, 199, cc); bloc(T, R, 28, 147, 212, 334, cb); bloc(T, R, 17, 159, 341, 531, ca); pubs = R.sample(list(PUB), 4); xc = 88; g = R.random() < .5
    for a, b in ((49, 118), (127, 118)): fil(T, 88 + (a - 88) * .32, 70, a, b, cc, 1.8)
    y = lambda x, h: 341 + S * (min(x, 2 * xc - x) - 17) + h; z = lambda x, h: 212 + S * (min(x, 2 * xc - x) - 28) + h
    G = lambda f, x, w, h, d, p: ecran(T, x, f(x, d), 1, w, h, p); D = lambda f, x, w, h, d, p: ecran(T, x, f(x, d), -1, w, h, p)
    if g: G(y, 23, 57, 96, 14, pubs[0]); D(z, 95, 46, 66, 14, pubs[1]); D(y, 96, 56, 40, 122, pubs[2]); lame(T, 124, y(124, 20), 1, R.choice(LAMES), cb); lame(T, 150, y(150, 60), 1, R.choice(LAMES), cc); lame(T, 34, z(34, 30), -1, R.choice(LAMES), ca)
    else: D(y, 96, 57, 96, 14, pubs[0]); G(z, 34, 46, 66, 14, pubs[1]); G(y, 23, 56, 40, 122, pubs[2]); lame(T, 52, y(52, 20), -1, R.choice(LAMES), cb); lame(T, 25, y(25, 60), -1, R.choice(LAMES), cc); lame(T, 142, z(142, 30), 1, R.choice(LAMES), ca)
    lanternes(T, 90, 568, 150, 568 - S * 60, 5); bandeau(T, 28, 540, 1, 54, 12, R.choice(BAND), cb)
MOD = {'mo_im3': (lambda T, R: immeuble(T, R, 4), 3), 'mo_imm': (lambda T, R: immeuble(T, R, 6), 3), 'mo_tour': (tour, 2), 'mo_grat': (gratte, 2)}
def arr(sf): h, w = sf.get_height(), sf.get_width(); a = np.frombuffer(bytes(sf.get_data()), np.uint8).reshape(h, sf.get_stride(), order='C')[:, :w * 4].reshape(h, w, 4); return a
def lire(e): return Image.open(io.BytesIO(base64.b64decode(e[5].split(',')[1]))).convert('RGBA')
def uri(im, q): f = io.BytesIO(); im.save(f, 'WEBP', quality=q, method=6); return 'data:image/webp;base64,' + base64.b64encode(f.getvalue()).decode()
def rendre():
    out, vus = {}, {}
    for m, (f, np_) in MOD.items():
        for p in range(np_):
            for r in range(4):
                b = '%s_p%d_r%d' % (m, p, r); e = MO[b]; n = MO.get(b + '_n') or MO['%s_p0_r%d_n' % (m, r)]; J = lire(e); w, h = J.width + 2 * PX, J.height + PT + 8; T = Toile(w, h); e0 = MO['%s_p0_r0' % m]; [g.translate(e[2] - e0[2], e[3] - e0[3]) for g in T.g]; R = random.Random(m + str(p * 4 + r)); f(T, R)
                fond = Image.new('RGBA', (w, h)); fond.paste(J, (PX, PT)); a = arr(T.J); d = a.astype(np.uint16); al = np.maximum(d[..., 3:4], 1); jour = Image.fromarray(np.dstack([np.minimum(255, d[..., 2::-1] * 255 // al), d[..., 3:4]]).astype(np.uint8), 'RGBA'); fond.alpha_composite(jour)
                # la nuit : les fenêtres déjà là, moins ce que les panneaux cachent, plus ce qui brille, plus un halo
                ni = lire(n); q = 3 / n[4]; ni = ni.resize((round(ni.width * q), round(ni.height * q)), Image.LANCZOS); N = Image.new('RGBA', (w, h)); N.paste(ni, (round(PX + e[2] - n[2] * q), round(PT + e[3] - n[3] * q)))
                nn = np.asarray(N).astype(np.float32); nn = nn[..., :3] * nn[..., 3:4] / 255; nn *= 1 - d[..., 3:4] / 255 * .95
                L = arr(T.L)[..., :3][..., ::-1].astype(np.float32); pet = cv2.resize(L, (w // 3, h // 3), interpolation=cv2.INTER_AREA); hal = cv2.resize(cv2.GaussianBlur(pet, (0, 0), 1.6) * .5 + cv2.GaussianBlur(pet, (0, 0), 5) * .55, (w, h))
                tot = nn + L + hal * (1 - np.minimum(1, L.max(2, keepdims=True) / 200)); A = tot.max(2, keepdims=True); A = np.clip(A, 0, 255); C3 = np.clip(tot / np.maximum(A, 1) * 255, 0, 255); nuit = Image.fromarray(np.dstack([C3, A]).astype(np.uint8), 'RGBA').resize((round(w * 2 / 3), round(h * 2 / 3)), Image.LANCZOS)
                k = b.replace('mo_', 'ne_'); out[k] = [w, h, e[2] + PX, e[3] + PT, 3, uri(fond, 84)]; out[k + '_n'] = [nuit.width, nuit.height, round((e[2] + PX) * 2 / 3, 2), round((e[3] + PT) * 2 / 3, 2), 2, uri(nuit, 78)]; vus[k] = (fond, nuit)
    return out, vus
if __name__ == '__main__':
    out, vus = rendre(); json.dump(out, open('/home/claude/v224/neon.json', 'w')); print(len(out), sum(len(v[5]) for v in out.values()) // 1024, 'ko')
    W = Image.new('RGB', (1900, 1420), (130, 175, 100)); W.paste((22, 28, 58), (0, 710, 1900, 1420)); x = 0
    for k in ('ne_im3_p0_r0', 'ne_im3_p1_r1', 'ne_imm_p0_r0', 'ne_imm_p2_r3', 'ne_tour_p0_r0', 'ne_tour_p1_r2', 'ne_grat_p0_r1', 'ne_grat_p1_r0'):
        j, n = vus[k]; W.paste(j, (x, 700 - j.height), j); sil = Image.new('RGBA', j.size, (30, 40, 78, 255)); sil.putalpha(j.getchannel('A')); W.paste(sil, (x, 1410 - j.height), sil); n = n.resize(j.size); b = Image.new('RGB', j.size); b.paste(n, (0, 0), n)
        import PIL.ImageChops as IC; W.paste(IC.add(W.crop((x, 1410 - j.height, x + j.width, 1410)), b), (x, 1410 - j.height)); x += j.width - 18
    W.save('/tmp/z.png')
