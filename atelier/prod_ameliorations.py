# prod_ameliorations.py (v198) — chaque recherche d'énergie change l'allure des installations.
#   en_nuc2 sûreté · en_nuc3 recyclage du combustible · en_nuc4 nouvelle génération · en_nuc5 fusion
#   en_geo2 forages profonds · en_geo3 chauffage de la ville      en_solar2 panneaux haut rendement
#   en_barrage2 grand barrage · en_hydro turbine dans la rivière   en_batterie · en_arbre (arbre solaire) · en_transfo, en_transfo2
#   rch_combustion (refaite sans fumée peinte : le jeu l'anime), en_comb2 turbines, 3 chaleur récupérée, 4 captage ; f = filtres
#   en_inc2 incinérateur propre, 3 biogaz, 4 plasma ; s = avec la piste de ski
import bpy, bmesh, math, random, os
import ne_atelier as A, ne_kit as K, ne_illustre as I, ne_bati as B, prod_gens as G
import prod_commerces as C, prod_recherche as R
from prod_logements import tronc_pyramide
from prod_reperes import CUIVRE
OUTD = os.path.join(os.path.dirname(A.OUT), 'illustre')
def T(n, h, **k): return I.mat('ame_' + n, h, **k)
def ton():
    return dict(be=T('beton', 'DCD8CE'), bf=T('betonF', 'ACA89E'), bl=T('blanc', 'F5F6F4', rugo=0.35), gr=T('gris', '8E9AA5'), no=T('noir', '30353C'), bu=T('bleu', '3F78B4'), ve=T('vert', '3F9E68'), vc=T('vertC', '86C95C'),
                ja=T('jaune', 'F2C038'), ro=T('rouge', 'D8473C'), or_=T('orange', 'EE8232'), ino=T('inox', 'CBD2D8', rugo=0.25), vi=T('vitre', '6FA9C8', peint=False, rugo=0.12, nuit='FFE2A0'),
                cy=T('cyan', '5FE0F0', peint=False, nuit='9FF6FF'), vio=T('violet', 'B678F2', peint=False, nuit='D9A8FF'), pv=T('pv', '1E3A6E', peint=False, rugo=0.12), pv2=T('pv2', '2C5596', peint=False, rugo=0.12))
def tuyau(n, pts, r, m):
    for k in range(len(pts) - 1): G.boudin('%s%d' % (n, k), pts[k], pts[k + 1], r, r, m)
def anneau(n, x, y, z, r, e, m, k=36, axe='Z'):
    for i in range(k):
        a, b = i * 2 * math.pi / k, (i + 1) * 2 * math.pi / k; f = lambda t: (x + math.cos(t) * r, y + math.sin(t) * r, z) if axe == 'Z' else (x, y + math.cos(t) * r, z + math.sin(t) * r)
        G.boudin('%s%d' % (n, i), f(a), f(b), e, e, m)
def revolution(n, x, y, pts, m, k=56):
    """Un volume tourné d'un seul tenant, donc bien lisse : pts = [(rayon, z)...]."""
    bm = bmesh.new(); L = [[bm.verts.new((x + math.cos(i * 2 * math.pi / k) * r, y + math.sin(i * 2 * math.pi / k) * r, z)) for i in range(k)] for r, z in pts]
    for a, b in zip(L, L[1:]):
        for i in range(k): bm.faces.new((a[i], a[(i + 1) % k], b[(i + 1) % k], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return K._obj(n, bm, m, smooth=True)
def tour(n, x, y, Q, r=1.25, h=3.1, bande=None):
    f = lambda t: r * (0.65 + 0.35 * abs(1 - t / .72) ** 1.75 if t < .72 else 0.65 + 0.1 * ((t - .72) / .28) ** 1.5)
    revolution(n, x, y, [(f(i / 28), 0.2 + h * i / 28) for i in range(29)], Q['be'])
    if bande: revolution(n + 'B', x, y, [(f(i / 28) + .012, 0.2 + h * i / 28) for i in range(20, 25)], bande)
    I.cyl(n + 'L', r * .77, 0.1, x, y, 0.2 + h, Q['bf'], seg=44); I.cyl(n + 'T', r * .66, 0.02, x, y, 0.29 + h, T('trou', '6C6A66', peint=False), seg=44)
    for i in range(18): a = i * math.pi / 9; I.bloc('%sP%d' % (n, i), 0.07, 0.07, 0.24, x + r * .97 * math.cos(a), y + r * .97 * math.sin(a), 0.03, Q['bf'], bev=0)
def halle(n, sx, sy, h, x, y, P, Q, bande, fx=3, fy=4):
    I.bloc(n, sx, sy, h, x, y, 0.05, Q['bl'], bev=0.03); I.bloc(n + 'T', sx + .1, sy + .1, 0.07, x, y, h + .05, Q['gr'], bev=0.015); I.bloc(n + 'B', sx + .02, sy + .02, 0.15, x, y, h - .26, bande, bev=0.01)
    for f, c, L, axe in B.faces_rect(sx, sy): B.rangee(n + 'F' + f, f, c, L, axe, fx if f[1] == 'x' else fy, 0.26, 0.24, 0.26, P, ox=x, oy=y, volets=False)
def cloture(S, Q):
    for i in range(int(S / .5)): I.bloc('Pq%d' % i, 0.05, 0.05, 0.45, -S / 2 + .15, -S / 2 + .3 + i * .5, 0.04, T('piquet', '8A6A48'), bev=0)
    I.bloc('Gri', 0.02, S - .5, 0.34, -S / 2 + .15, 0, 0.1, Q['ino'], bev=0)

# ------------------------------------------------------------------ le nucléaire
def nuc(niv):
    def f(P):
        Q = ton(); S = 6.5; C.plaque(S, S, P)
        if niv == 5: return fusion(P, Q)
        tour('To', -1.55, 1.3, Q, bande=Q['vc'] if niv >= 4 else None)
        halle('Tu', 1.8, 1.25, 1.0, 0.9, -1.35, P, Q, Q['bu'])
        halle('Bu', 1.1, 0.8, 0.6, -1.9, -1.75, P, Q, Q['bu'], 2, 3)
        if niv < 4:      # le réacteur sous sa double enceinte, contreforts et anneau bleu
            I.cyl('So', 1.2, 0.22, 1.35, 1.2, 0.05, Q['bf'], seg=44); I.cyl('Re', 1.08, 1.55, 1.35, 1.2, 0.2, Q['be'], seg=44); I.boule('Do', 1.08, 1.35, 1.2, 1.75, Q['be'], sz=0.6, sub=4); I.cyl('An', 1.12, 0.16, 1.35, 1.2, 1.5, Q['bu'], seg=44)
            for i in range(10): a = i * math.pi / 5; I.bloc('Ct%d' % i, 0.16, 0.13, 1.4, 1.35 + 1.13 * math.cos(a), 1.2 + 1.13 * math.sin(a), 0.1, Q['bl'], rz=a, bev=0.02)
            anneau('Rs', 1.35, 1.2, 2.18, 0.55, 0.03, Q['ino'], 28); I.cyl('Ev', 0.09, 0.3, 1.35, 1.2, 2.36, Q['ro'], seg=14)
        else:            # la nouvelle génération : deux dômes lisses, cerclés de lumière
            for i, (x, y, r) in enumerate(((1.7, 1.75, 0.92), (0.1, 1.95, 0.7))):
                I.cyl('Rb%d' % i, r * 1.1, 0.35, x, y, 0.05, Q['gr'], seg=44); I.cyl('Rc%d' % i, r, r * .7, x, y, 0.38, Q['bl'], seg=44); I.boule('Rd%d' % i, r, x, y, 0.38 + r * .7, Q['bl'], sz=0.8, sub=4)
                for z in (0.55, 0.38 + r * .62): I.cyl('Ri%d%.1f' % (i, z), r * 1.012, 0.06, x, y, z, Q['cy'], seg=44)
                I.cyl('Rt%d' % i, r * .22, 0.12, x, y, 0.36 + r * 1.48, Q['gr'], seg=20)
            tuyau('Tg', [(1.7, 0.85, 0.3), (1.7, 0.1, 0.3), (1.2, -0.5, 0.3)], 0.08, Q['ino'])
        # l'enceinte de sécurité, ses guérites et ses projecteurs
        for (sx, sy, x, y) in ((.1, S - .3, -S / 2 + .15, 0), (S - .3, .1, 0, S / 2 - .15), (.1, 1.9, S / 2 - .15, S / 2 - 1.1), (.1, 2.4, S / 2 - .15, -S / 2 + 1.35), (S - .3, .1, 0, -S / 2 + .15)): I.bloc('Mu%.1f%.1f' % (x, y), sx, sy, 0.34, x, y, 0.04, Q['be'], bev=0.015); I.bloc('Mb%.1f%.1f' % (x, y), sx + .02, sy + .02, 0.06, x, y, 0.37, Q['bu'], bev=0.005)
        for i, (x, y) in enumerate(((S / 2 - .3, -S / 2 + .3), (-S / 2 + .3, -S / 2 + .3), (S / 2 - .3, S / 2 - .3))):
            I.bloc('Gu%d' % i, 0.34, 0.34, 0.9, x, y, 0.04, Q['bl'], bev=0.02); I.bloc('Gv%d' % i, 0.36, 0.36, 0.2, x, y, 0.62, Q['vi'], bev=0.01); I.bloc('Gt%d' % i, 0.46, 0.46, 0.07, x, y, 0.94, Q['bu'], bev=0.02)
        if niv >= 3:     # l'atelier de recyclage : toit vert, flèches, châteaux de transport
            I.bloc('At', 1.35, 1.0, 0.8, -0.65, -0.35, 0.05, Q['bl'], bev=0.03); I.bloc('Atb', 1.37, 1.02, 0.18, -0.65, -0.35, 0.5, Q['ve'], bev=0.01); I.bloc('Att', 1.42, 1.08, 0.07, -0.65, -0.35, 0.85, Q['vc'], bev=0.02)
            for k in range(3):
                a0 = k * 2.094; tuyau('Fl%d' % k, [(-0.65 + math.cos(a0 + j * .3) * .3, -0.35 + math.sin(a0 + j * .3) * .3, 0.95) for j in range(6)], 0.045, Q['bl']); a = a0 + 1.62; I.cyl('Fp%d' % k, 0.11, 0.05, -0.65 + math.cos(a) * .3, -0.35 + math.sin(a) * .3, 0.93, Q['bl'], seg=3)
            for k in range(3): I.cyl('Ca%d' % k, 0.15, 0.55, 2.55, -2.3 + k * .42, 0.2, Q['ja'], seg=20, axis='X'); I.cyl('Cb%d' % k, 0.18, 0.08, 2.5, -2.3 + k * .42, 0.2, Q['no'], seg=20, axis='X'); I.cyl('Cc%d' % k, 0.18, 0.08, 3.0, -2.3 + k * .42, 0.2, Q['no'], seg=20, axis='X')
    return f
def fusion(P, Q):
    """Le tokamak : un anneau de plasma sous une verrière, douze bobines, plus de tour ni de fumée."""
    x, y = 0.15, 0.35
    I.cyl('Ba', 2.35, 0.3, x, y, 0.05, Q['bl'], seg=56); I.cyl('Bb', 2.38, 0.07, x, y, 0.2, Q['cy'], seg=56); I.cyl('Bc', 2.1, 0.1, x, y, 0.33, Q['gr'], seg=56)
    anneau('Pl', x, y, 0.95, 1.25, 0.24, Q['vio'], 40); anneau('Pi', x, y, 0.95, 0.75, 0.05, Q['cy'], 32)
    for k in range(12):
        a = k * math.pi / 6; cx, cy = x + math.cos(a) * 1.25, y + math.sin(a) * 1.25
        for j in range(14):
            p = lambda t: (cx + math.cos(a) * math.cos(t) * .5, cy + math.sin(a) * math.cos(t) * .5, 0.95 + math.sin(t) * .56)
            G.boudin('Bo%d_%d' % (k, j), p(j * math.pi / 7), p((j + 1) * math.pi / 7), 0.075, 0.075, Q['bl'] if k % 2 else Q['ino'])
    I.cyl('Co', 0.34, 1.9, x, y, 0.4, Q['bl'], seg=28); I.boule('Cs', 0.36, x, y, 2.35, Q['cy'], sub=3)
    for k in range(3): I.cyl('Cr%d' % k, 0.37, 0.07, x, y, 0.9 + k * .45, Q['cy'], seg=28)
    for k in range(8):   # les arceaux ouverts de la verrière
        a = k * math.pi / 4 + .39
        for j in range(7):
            t0, t1 = j * .2243, (j + 1) * .2243; q = lambda t: (x + math.cos(a) * math.cos(t) * 2.2, y + math.sin(a) * math.cos(t) * 2.2, 0.4 + math.sin(t) * 2.3); G.boudin('Ar%d_%d' % (k, j), q(t0), q(t1), 0.05, 0.05, Q['bl'])
    anneau('Ah', x, y, 1.75, 1.78, 0.04, Q['bl'], 40)
    halle('La', 1.5, 1.0, 0.75, -2.2, -2.3, P, Q, Q['ve'], 2, 3); halle('Lb', 1.3, 0.9, 0.6, 2.2, -2.45, P, Q, Q['bu'], 2, 3)
    for k, (px, py) in enumerate(((2.8, 2.8), (-2.8, 2.8), (-2.8, 0.0), (0.2, -2.8), (2.9, -0.9))): I.arbre('Arb%d' % k, px, py, h=1.4, r=0.4)

# ------------------------------------------------------------------ la géothermie
def geo(niv):
    def f(P):
        Q = ton(); S = 4.3; C.plaque(S, S, P); halle('Sa', 1.8, 1.1, 0.9, -1.0, -1.1, P, Q, Q['ve'])
        for i in range(2):
            for j in range(3): x, y = 0.6 + i * .66, -1.6 + j * .6; I.bloc('Ae%d%d' % (i, j), 0.62, 0.56, 0.16, x, y, 0.6, Q['gr'], bev=0.02); I.cyl('Ve%d%d' % (i, j), 0.22, 0.04, x, y, 0.76, Q['no'], seg=20)
        for x in (0.32, 1.55):
            for y in (-1.85, -0.15): I.bloc('Pi%.1f%.1f' % (x, y), 0.06, 0.06, 0.58, x, y, 0.04, Q['gr'], bev=0)
        # la tour de forage, haute et ajourée
        X, Y, H = -1.05, 1.15, 3.3; I.bloc('Pf', 1.15, 1.15, 0.28, X, Y, 0.05, Q['gr'], bev=0.02); I.bloc('Pfb', 1.18, 1.18, 0.07, X, Y, 0.22, Q['ja'], bev=0)
        n = 6; w = lambda t: 0.42 * (1 - t) + 0.13 * t
        for sx in (1, -1):
            for sy in (1, -1): G.boudin('Mo%d%d' % (sx, sy), (X + sx * w(0), Y + sy * w(0), 0.33), (X + sx * w(1), Y + sy * w(1), H), 0.035, 0.03, Q['ro'])
        for k in range(n):
            a, b = k / n, (k + 1) / n; za, zb = .33 + (H - .33) * a, .33 + (H - .33) * b
            for s in (1, -1):
                G.boudin('Tx%d%d' % (k, s), (X + s * w(a), Y - w(a), za), (X + s * w(b), Y + w(b), zb), 0.016, 0.016, Q['bl']); G.boudin('Ty%d%d' % (k, s), (X - w(a), Y + s * w(a), za), (X + w(b), Y + s * w(b), zb), 0.016, 0.016, Q['bl'])
        I.bloc('Te', 0.4, 0.4, 0.13, X, Y, H, Q['ja'], bev=0.02); I.cyl('Ti', 0.045, H - .3, X, Y, 0.3, Q['ino'], seg=12)
        for k, (x, y) in enumerate(((0.35, 0.75), (0.35, 1.55), (1.15, 1.55))): I.bloc('Pd%d' % k, 0.42, 0.42, 0.05, x, y, 0.04, Q['bf'], bev=0.01); I.cyl('Pt%d' % k, 0.1, 0.32, x, y, 0.08, Q['ro'], seg=14); I.cyl('Pv%d' % k, 0.1, 0.03, x, y, 0.44, Q['ja'], seg=14)
        tuyau('Ta', [(0.35, 1.55, 0.25), (0.35, 0.3, 0.25), (-0.5, 0.3, 0.25), (-0.5, -0.5, 0.25)], 0.05, Q['ino'])
        if niv >= 3:     # les gros tuyaux orange de la chaleur, et l'échangeur vitré
            for k in range(2): tuyau('Ch%d' % k, [(0.0, -0.15 + k * .2, 0.32), (1.85, -0.15 + k * .2, 0.32), (1.85, 1.95, 0.32)][:3] if not k else [(0.0, 0.07, 0.32), (1.62, 0.07, 0.32), (1.62, 1.95, 0.32)], 0.085, Q['or_'] if k else Q['ro'])
            I.bloc('Ec', 0.85, 0.7, 0.75, 1.0, 0.85, 0.05, Q['vi'], bev=0.02); I.bloc('Ect', 0.92, 0.77, 0.07, 1.0, 0.85, 0.8, Q['or_'], bev=0.015)
            for k in range(3): I.cyl('Eb%d' % k, 0.1, 0.55, 0.75 + k * .25, 0.85, 0.1, Q['or_'], seg=16)
            for k in range(2): I.cyl('Cu%d' % k, 0.32, 0.95, -1.75 + k * .0, -0.15 + k * .0, 0.05, Q['bl'], seg=28) if k == 0 else I.boule('Cud', 0.32, -1.75, -0.15, 1.0, Q['or_'], sz=0.5, sub=3)
    return f

# ------------------------------------------------------------------ soleil, eau, stockage
def solar2(P):
    Q = ton(); I.bloc('Sol', 2.16, 2.16, 0.035, 0, 0, 0, P['gazon'], bev=0.01)
    for k in range(3):
        y = -0.7 + k * 0.7; I.cyl('Ax%d' % k, 0.03, 2.0, -1.0, y, 0.46, Q['ino'], seg=10, axis='X')
        for x in (-0.75, 0.0, 0.75): I.cyl('Pd%d%.1f' % (k, x), 0.03, 0.44, x, y, 0.03, Q['ino'], seg=10)
        for i in range(4):
            x = -0.765 + i * 0.51; I.bloc('Pa%d%d' % (k, i), 0.485, 0.56, 0.03, x, y, 0.47, Q['pv'], rx=0.42, bev=0.004); I.bloc('Pc%d%d' % (k, i), 0.5, 0.575, 0.022, x, y, 0.466, Q['bl'], rx=0.42, bev=0.004)
            for j in (-0.12, 0.12): I.bloc('Pl%d%d%.1f' % (k, i, j), 0.012, 0.55, 0.034, x + j, y, 0.4705, Q['pv2'], rx=0.42, bev=0)
def barrage2(P):
    Q = ton(); C.plaque(4.3, 4.3, P, 'gazon'); eau, eau2, mou = R.M('eau', '3E9CC8', rugo=0.2), R.M('eau2', '7CC6E4', rugo=0.2), R.M('mousse', 'F4FBFF')
    H = 1.95; I.bloc('Am', 1.6, 4.05, H - .3, -1.3, 0, 0.03, Q['be'], bev=0.03); I.bloc('AmE', 1.45, 3.85, 0.04, -1.3, 0, H - .28, eau, bev=0.01); I.bloc('Av', 1.8, 3.95, 0.05, 1.2, 0, 0.05, eau, bev=0.01)
    for k in range(17):
        a = (k - 8) / 8; y = a * 2.0; x = -0.45 + 0.42 * (1 - a * a); rz = math.atan(0.42 * a)
        for j in range(4): I.bloc('Mu%d_%d' % (k, j), 0.62 - j * .11, 0.29, H / 4 + .01, x + (.62 - j * .11) / 2 - .2, y, 0.03 + j * H / 4, Q['be'] if j % 2 else Q['bl'], rz=rz, bev=0.012)
        I.bloc('Cr%d' % k, 0.46, 0.29, 0.06, x + .02, y, H + .03, Q['gr'], rz=rz, bev=0); I.bloc('Pa%d' % k, 0.05, 0.29, 0.13, x + .24, y, H + .06, Q['bl'], rz=rz, bev=0.005)
    for i, y in enumerate((-1.45, -0.95, -0.45, 0.05)):
        x = -0.45 + 0.42 * (1 - (y / 2) ** 2)
        for j in range(4): I.bloc('Ch%d_%d' % (i, j), 0.09, 0.32, H / 4 + .04, x + .62 - j * .11 - .17, y, 0.05 + j * H / 4, eau2 if j % 2 else mou, bev=0.03)
        for k in range(7): I.boule('Mo%d%d' % (i, k), 0.13, x + .62 + (k % 3) * .12, y - .2 + k * .065, 0.12, mou, sz=0.7, sub=2)
        I.bloc('Va%d' % i, 0.2, 0.09, 0.5, x + .02, y + .25, H + .06, Q['bu'], bev=0.01)
    I.bloc('Us', 1.15, 1.5, 0.8, 0.95, 1.25, 0.05, P['mur'], bev=0.03); I.bloc('Ust', 1.25, 1.6, 0.1, 0.95, 1.25, 0.85, P['toit'], bev=0.02)
    for y in (0.8, 1.25, 1.7): I.fenetre('Uf%.1f' % y, '+x', 1.525, y, 0.22, 0.32, 0.42, P, volets=False); I.cyl('Tu%.1f' % y, 0.15, 0.1, 0.95, y, 0.95, Q['bu'], seg=20)
    for k in range(3): tuyau('Pe%d' % k, [(0.0, 0.75 + k * .45, 1.3), (0.5, 0.8 + k * .45, 0.6)], 0.1, Q['bu'])
    for k, (px, py) in enumerate(((1.9, 1.9), (1.95, -1.95))): I.arbre('Ar%d' % k, px, py, h=1.1, r=0.3)
def hydro(P):
    """Une turbine flottante : deux flotteurs jaunes, la roue à demi dans l'eau."""
    Q = ton(); mou = R.M('mousse', 'F4FBFF')
    for s in (1, -1): I.cyl('Fl%d' % s, 0.14, 1.5, -0.75, s * .5, 0.1, Q['ja'], seg=20, axis='X'); I.boule('Fa%d' % s, 0.14, 0.75, s * .5, 0.1, Q['ja'], sx=1.6, sub=3); I.boule('Fb%d' % s, 0.14, -0.75, s * .5, 0.1, Q['ja'], sub=3)
    for x in (-0.45, 0.45): I.bloc('Tr%.1f' % x, 0.12, 1.1, 0.06, x, 0, 0.22, Q['bl'], bev=0.01)
    I.cyl('Ro', 0.09, 0.86, 0, -0.43, 0.24, Q['ino'], seg=16, axis='Y')
    for k in range(8):
        a = k * math.pi / 4 + .2
        if math.sin(a) > -0.3: I.bloc('Pl%d' % k, 0.05, 0.78, 0.34, math.cos(a) * .22, 0, 0.24 + math.sin(a) * .22 - .17, Q['bu'], ry=-a + math.pi / 2, bev=0.008)
    I.bloc('Ge', 0.3, 0.26, 0.3, -0.45, 0.5, 0.25, Q['bl'], bev=0.03); I.cyl('Ma', 0.02, 0.5, 0.5, -0.5, 0.2, Q['no'], seg=8); I.boule('Lu', 0.06, 0.5, -0.5, 0.72, Q['ro'], sub=2)
    for k in range(9): I.boule('Mo%d' % k, 0.09, -0.95 - (k % 3) * .13, -.4 + k * .1, 0.03, mou, sz=0.4, sub=2)
def batterie(P):
    Q = ton(); C.plaque(4.3, 4.3, P)
    for i in range(2):
        for j in range(3):
            x, y = -0.95 + i * 1.75, -1.35 + j * 1.05; I.bloc('Co%d%d' % (i, j), 1.45, 0.72, 0.82, x, y, 0.08, Q['bl'], bev=0.03); I.bloc('Cs%d%d' % (i, j), 1.5, 0.76, 0.06, x, y, 0.04, Q['no'], bev=0); I.bloc('Ct%d%d' % (i, j), 1.0, 0.5, 0.07, x, y, 0.9, Q['gr'], bev=0.015)
            I.bloc('Cb%d%d' % (i, j), 1.46, 0.73, 0.1, x, y, 0.12, Q['ve'], bev=0)
            for s in (1, -1):
                for q in range(4): I.bloc('Le%d%d%d%d' % (i, j, s, q), 0.2, 0.012, 0.3, x - .42 + q * .28, y + s * .362, 0.38, Q['vc'] if q < 3 else Q['gr'], bev=0.01)
            I.bloc('Pi%d%d' % (i, j), 0.012, 0.34, 0.42, x + .728, y, 0.3, Q['vc'], bev=0.02); I.bloc('Pj%d%d' % (i, j), 0.014, 0.12, 0.06, x + .728, y, 0.72, Q['vc'], bev=0)
    for k in range(3): I.bloc('Tr%d' % k, 0.45, 0.4, 0.5, -1.3 + k * .75, 1.72, 0.05, Q['gr'], bev=0.02); I.cyl('Is%d' % k, 0.05, 0.28, -1.3 + k * .75, 1.72, 0.55, Q['ro'], seg=10)
    I.arbre('Ar', 1.75, 1.7, h=1.3, r=0.36)
def arbre_solaire(P):
    """Un arbre dont les feuilles sont des panneaux : la fierté d'une ville 100 % renouvelable."""
    Q = ton(); I.cyl('So', 0.8, 0.08, 0, 0, 0, P['dalle'], seg=36); I.cyl('Ba', 0.62, 0.2, 0, 0, 0.06, P['bois'], seg=36); I.cyl('Bv', 0.5, 0.05, 0, 0, 0.24, P['gazon'], seg=36); tuyau('Tr', [(0, 0, 0.2), (0.03, 0.02, 1.0), (0, 0, 1.7)], 0.075, Q['bl'])
    for k in range(9):
        a, r, z = k * 2.4, (0.3, 0.62, 0.68)[k % 3], (2.05, 1.72, 1.42)[k % 3]; x, y = math.cos(a) * r, math.sin(a) * r
        G.boudin('Br%d' % k, (0, 0, 1.0 + (2 - k % 3) * .28), (x, y, z), 0.035, 0.025, Q['bl']); I.cyl('Fe%d' % k, 0.29, 0.035, x, y, z, Q['pv'] if k % 2 else Q['pv2'], seg=6); I.cyl('Fc%d' % k, 0.31, 0.022, x, y, z - .012, Q['vc'], seg=6)
def transfo(v2):
    def f(P):
        Q = ton(); I.bloc('Da', 1.3, 1.3, 0.05, 0, 0, 0, P['dalle'], bev=0.02); I.bloc('Ca', 0.85, 0.7, 0.75, 0, 0, 0.05, Q['bl'] if v2 else Q['ve'], bev=0.03); tronc_pyramide('To', 1.0, 0.85, 0.7, 0.5, 0.14, 0.8, Q['gr'])
        for s in (1, -1): I.bloc('Po%d' % s, 0.012, 0.28, 0.52, 0.43, s * .16, 0.12, Q['gr'], bev=0.005); I.bloc('Pg%d' % s, 0.3, 0.012, 0.3, s * .2, -0.355, 0.2, Q['gr'], bev=0.005)
        I.prisme('Ec', [(0.02, 0.26), (-0.08, 0.12), (-0.01, 0.12), (-0.03, 0.03), (0.08, 0.17), (0.01, 0.17)], 0.02, 'X', Q['ja'], x=0.445, y=0, z=0.3)
        for k in range(3): I.cyl('Is%d' % k, 0.05, 0.2, -0.22 + k * .22, 0.45, 0.62, Q['ro'], seg=10)
        if v2:
            I.bloc('Li', 0.87, 0.72, 0.05, 0, 0, 0.66, Q['cy'], bev=0); I.cyl('An', 0.025, 0.75, -0.25, 0, 0.9, Q['no'], seg=8)
            for k in range(3): anneau('On%d' % k, -0.25, 0, 1.68, 0.1 + k * .1, 0.016, Q['cy'], 20, 'X')
    return f

# ------------------------------------------------------------------ la combustion
def comb(niv, fil):
    """La centrale de prod_recherche, sans sa fumée peinte, qui s'équipe étape par étape."""
    def f(P):
        R.combustion(P)
        for o in list(K.objets()):
            if o.name.startswith('Fu') or (niv >= 3 and o.name.startswith('Arb')) or (niv >= 4 and o.name.startswith(('Tas', 'Tap'))): bpy.data.objects.remove(o, do_unlink=True)
        Q = ton()
        if niv >= 2:     # la salle des turbines, neuve et vitrée
            I.bloc('Tn', 1.3, 2.4, 1.15, 1.2, 0.45, 0.05, Q['bl'], bev=0.04); I.bloc('Tnv', 1.32, 2.1, 0.45, 1.2, 0.45, 0.4, Q['vi'], bev=0.02); I.bloc('Tnt', 1.38, 2.48, 0.08, 1.2, 0.45, 1.2, Q['bu'], bev=0.02)
            for k in range(3): I.cyl('Ro%d' % k, 0.2, 0.14, 1.2, -0.3 + k * .75, 1.27, Q['ino'], seg=22)
        if fil:          # les filtres : deux gros caissons et leurs gaines au pied des cheminées
            for k, x in enumerate((1.35, 2.35)):
                I.bloc('Fi%d' % k, 0.72, 0.62, 0.95, x + .1, 2.85, 0.35, Q['vc'], bev=0.03); tronc_pyramide('Fj%d' % k, 0.3, 0.26, 0.72, 0.62, 0.3, 0.06, Q['gr'], x=x + .1, y=2.85); G.boudin('Fk%d' % k, (x + .1, 2.85, 1.35), (x, 2.3, 1.9), 0.12, 0.12, Q['ino'])
                for z in (0.5, 0.72, 0.94): I.bloc('Fl%d%.1f' % (k, z), 0.74, 0.64, 0.035, x + .1, 2.85, z, Q['bl'], bev=0)
        if niv >= 3:     # la chaleur récupérée : ballons et tuyaux orange vers la ville
            for k in range(2): I.cyl('Ba%d' % k, 0.36, 1.35, 2.7, -0.55 + k * .8, 0.05, Q['bl'], seg=28); I.cyl('Bb%d' % k, 0.37, 0.22, 2.7, -0.55 + k * .8, 0.65, Q['or_'], seg=28); I.boule('Bc%d' % k, 0.36, 2.7, -0.55 + k * .8, 1.4, Q['bl'], sz=0.45, sub=3)
            for k in range(2): tuyau('Tc%d' % k, [(2.7, -0.9, 0.2 + k * .0), (2.7 - k * .22, -1.15 - k * .1, 0.2), (2.7 - k * .22, -3.2, 0.2)], 0.08, Q['or_'] if k else Q['ro'])
        if niv >= 4:     # le captage : sphères de CO2, colonnes, plus un gramme de fumée
            for k, (x, y) in enumerate(((0.35, -1.9), (1.5, -1.9))):
                I.boule('Sp%d' % k, 0.52, x, y, 0.85, Q['bl'], sub=4); I.cyl('Sq%d' % k, 0.525, 0.05, x, y, 0.83, Q['vc'], seg=32)
                for j in range(6): a = j * math.pi / 3; G.boudin('Sr%d%d' % (k, j), (x + math.cos(a) * .4, y + math.sin(a) * .4, 0.05), (x + math.cos(a) * .44, y + math.sin(a) * .44, 0.72), 0.03, 0.03, Q['ino'])
            for k in range(2): I.cyl('Cl%d' % k, 0.2, 2.6, 1.2 + k * .55, 1.95 - .55, 0.05, Q['ino'], seg=22); I.boule('Cm%d' % k, 0.2, 1.2 + k * .55, 1.4, 2.65, Q['vc'], sub=3)
            for k, x in enumerate((1.35, 2.35)): h = (4.4, 3.9)[k]; I.cyl('Bo%d' % k, 0.3, 0.12, x, 2.1, h + .4, Q['vc'], seg=24); 
            tuyau('Tk', [(2.35, 2.1, 4.35), (1.75, 1.75, 4.2), (1.75, 1.4, 2.7)], 0.07, Q['vc']); tuyau('Tl', [(1.2, 1.2, 0.4), (0.9, -0.9, 0.4), (0.9, -1.9, 0.85)], 0.06, Q['vc'])
    return f

# ------------------------------------------------------------------ l'incinérateur
def inc(niv, ski):
    def f(P):
        Q = ton(); S = 4.3; C.plaque(S, S, P); n = 9; L = 3.3; x0, y0 = -0.35, 0.0
        for k in range(n):      # un grand volume en pente, façade d'aluminium et de verre
            h = 0.75 + (n - 1 - k) * 0.17; y = -L / 2 + (k + .5) * L / n; I.bloc('Vo%d' % k, 2.2, L / n + .004, h, x0, y, 0.05, Q['bl'] if k % 2 else Q['ino'], bev=0.006)
            for s in (1, -1): I.bloc('Vv%d%d' % (k, s), 0.012, L / n * .62, h * .5, x0 + s * 1.103, y, 0.05 + h * .26, Q['vi'], bev=0.01)
        p = math.atan2(0.17, L / n); Lp = L / math.cos(p) + .1
        m = Q['vc'] if ski else Q['gr']; I.bloc('To', 2.26, Lp, 0.07, x0, 0, 0.8 + 4 * .17 + .02, m, rx=-p, bev=0.01)
        zt = lambda y: 0.89 + 4 * .17 + .07 - math.tan(p) * y
        if ski:                 # la piste, son télésiège et ses skieurs
            I.bloc('Pi', 1.1, Lp * .98, 0.03, x0 - .3, 0, zt(0) - .06, T('piste', 'F8FBFF'), rx=-p, bev=0.005); I.bloc('Pi2', 0.4, Lp * .98, 0.032, x0 + .7, 0, zt(0) - .06, T('piste2', 'DDEBF6'), rx=-p, bev=0.005)
            for k in range(5): y = -1.4 + k * .7; G.boudin('Py%d' % k, (x0 + .7, y, zt(y) - .05), (x0 + .7, y, zt(y) + .42), 0.025, 0.025, Q['no'])
            tuyau('Ca', [(x0 + .7, y, zt(y) + .42) for y in (-1.5, 0, 1.45)], 0.012, Q['no'])
            for k, (x, y, c) in enumerate(((-.7, -.9, 'ro'), (-.2, 0.1, 'bu'), (-.55, .95, 'or_'))):
                z = zt(y) - .03; I.bloc('Sk%d' % k, 0.09, 0.32, 0.018, x0 + x, y, z, Q['no'], rx=-p, bev=0); G.boudin('Sj%d' % k, (x0 + x, y, z), (x0 + x, y - .02, z + .2), 0.05, 0.06, Q[c]); I.boule('St%d' % k, 0.055, x0 + x, y, z + .28, Q['ja'], sub=2)
        X, Y = 1.5, 1.75; I.cyl('Ch', 0.24, 4.2, X, Y, 0.05, Q['bl'], seg=28, r2=0.17)
        for k in range(3): I.cyl('Cb%d' % k, 0.215 - k * .008, 0.16, X, Y, 3.0 + k * .4, Q['ve'], seg=28)
        I.cyl('Cl', 0.2, 0.06, X, Y, 4.22, Q['cy'], seg=28); G.boudin('Cg', (x0 + 1.0, 1.35, 0.7), (X, Y, 1.5), 0.12, 0.12, Q['ino'])
        if niv >= 3:            # le biogaz : deux dômes verts
            for k, y in enumerate((-1.6, -0.68)): I.cyl('Bi%d' % k, 0.42, 0.35, 1.45, y, 0.05, Q['be'], seg=30); I.boule('Bj%d' % k, 0.42, 1.45, y, 0.4, Q['ve'], sz=0.85, sub=4)
        else:
            for k, y in enumerate((-1.7, 0.6)): I.arbre('Ar%d' % k, 1.55, y, h=1.2, r=0.33)
        if niv >= 4:            # le four à plasma : une cuve cerclée de lumière violette
            I.cyl('Fo', 0.4, 1.0, 1.45, 0.4, 0.05, Q['ino'], seg=30); I.boule('Fp', 0.4, 1.45, 0.4, 1.05, Q['bl'], sz=0.6, sub=4)
            for k in range(3): I.cyl('Fq%d' % k, 0.415, 0.09, 1.45, 0.4, 0.3 + k * .27, Q['vio'], seg=30)
    return f

pub = lambda **kw: C.cpal(toit=CUIVRE, **kw)
CO = C.cpal(brique='A8553F', toit='5A6070'); PB = pub(mur='F3E3C2')
TYPES = [('en_solar2', solar2, PB, 4, 1), ('en_transfo', transfo(False), PB, 4, 4), ('en_transfo2', transfo(True), PB, 4, 4), ('en_arbre', arbre_solaire, PB, 4, 1), ('en_hydro', hydro, PB, 4, 2), ('en_batterie', batterie, PB, 3, 4), ('en_barrage2', barrage2, PB, 3, 4),
         ('en_geo2', geo(2), PB, 3, 4), ('en_geo3', geo(3), PB, 3, 4), ('en_nuc2', nuc(2), PB, 3, 4), ('en_nuc3', nuc(3), PB, 3, 4), ('en_nuc4', nuc(4), PB, 3, 4), ('en_nuc5', nuc(5), PB, 3, 4),
         ('rch_combustion', comb(1, 0), CO, 3, 4), ('en_comb2', comb(2, 0), CO, 3, 4), ('en_comb2f', comb(2, 1), CO, 3, 4), ('en_comb3', comb(3, 0), CO, 3, 4), ('en_comb3f', comb(3, 1), CO, 3, 4), ('en_comb4', comb(4, 0), CO, 3, 4), ('en_comb4f', comb(4, 1), CO, 3, 4),
         ('en_inc2', inc(2, 0), PB, 3, 4), ('en_inc2s', inc(2, 1), PB, 3, 4), ('en_inc3', inc(3, 0), PB, 3, 4), ('en_inc3s', inc(3, 1), PB, 3, 4), ('en_inc4', inc(4, 0), PB, 3, 4), ('en_inc4s', inc(4, 1), PB, 3, 4)]
def etapes(quoi='', nv=None):
    Q = [q for q in quoi.split(',') if q]; out = []
    for cle, f, pal, k, n in TYPES:
        if Q and cle not in Q: continue
        def e(cle=cle, f=f, pal=pal, k=k, n=n):
            I.scene(); random.seed(5); K.debut('COL_' + cle); P = B.Pal(cle, B.couleurs_derivees(pal)); f(P); bpy.context.view_layer.update()
            return list(I.rendre_vues(cle, n_vues=nv or n, k=k, dossier=OUTD))
        out.append(e)
    return out
