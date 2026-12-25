# prod_transports.py (v197) — les transports des recherches.
#   Véhicules (2 vues, le jeu les retourne pour les deux autres sens) : bus, tram, vélo, vélo-cargo, navette, taxi volant.
#   Installations (4 vues) : gare, entrée de métro, station de vélos, bornes de recharge, gare du train magnétique, vertiport.
import bpy, math, random, os
import ne_atelier as A, ne_kit as K, ne_illustre as I, ne_bati as B, prod_gens as G
import prod_commerces as C
from prod_logements import tronc_pyramide
from prod_reperes import CUIVRE, texte, beffroi
from prod_recherche import M
OUTD = os.path.join(os.path.dirname(A.OUT), 'illustre')
ell, vitre, profil = G.ell, G.vitre, G.profil
def T(n, h, **k): return I.mat('tra_' + n, h, **k)
def tons():
    return dict(no=T('noir', '2C3036'), vi=T('vitre', '4A7492', peint=False, rugo=0.12, nuit='FFE2A0'), gr=T('gris', 'A8B0B8'), bl=T('blanc', 'F6F7F4', rugo=0.35), ph=T('phare', 'FFF2B8', peint=False, nuit='FFF2B8'),
                fe=T('feu', 'E0483C', peint=False), ve=T('vert', '2FA36B', rugo=0.4), vf=T('vertF', '1F7A50', rugo=0.4), ja=T('jaune', 'F5C638', rugo=0.4), or_=T('orange', 'EE7E32', rugo=0.4), bu=T('bleu', '2F78C8', rugo=0.4), pe=T('peau', 'F0BE98'), ro=T('rouge', 'D8443A', rugo=0.4))
def roues(P, L, w, r, m, n='R'):
    for x in L:
        for s in (1, -1): I.cyl('%sP%.2f%d' % (n, x, s), r, 0.07, x, s * (w - 0.03) - 0.035, r, P['no'], seg=22, axis='Y'); I.cyl('%sJ%.2f%d' % (n, x, s), r * 0.52, 0.085, x, s * (w - 0.03) - 0.042, r, m, seg=16, axis='Y')

# ------------------------------------------------------------------ véhicules (l'avant vers +x)
def bus(P):
    W, w, L = 0.52, 0.26, 0.98
    profil('Caisse', [(-L, 0.13), (-L, 0.72), (-L + 0.05, 0.78), (L - 0.1, 0.78), (L, 0.62), (L, 0.13)], W, P['bl'], bev=0.045)
    profil('Bas', [(-L - .004, 0.125), (-L - .004, 0.33), (L + .004, 0.33), (L + .004, 0.125)], W + 0.012, P['ve'], bev=0.03)
    for s in (1, -1):
        for k in range(6): I.bloc('V%d%d' % (k, s), 0.25, 0.008, 0.24, -0.79 + k * 0.29, s * (w + 0.003), 0.41, P['vi'], bev=0.012)
        for x in (0.68, -0.18): I.bloc('Po%.1f%d' % (x, s), 0.2, 0.01, 0.46, x, s * (w + 0.006), 0.17, P['vi'], bev=0.01); I.bloc('Poj%.1f%d' % (x, s), 0.012, 0.014, 0.46, x, s * (w + 0.007), 0.17, P['no'], bev=0)
        I.bloc('Fil%d' % s, 1.9, 0.01, 0.03, 0, s * (w + 0.008), 0.345, P['ja'], bev=0); ell('Ph%d' % s, L, s * 0.18, 0.24, 0.02, 0.05, 0.035, P['ph'], 2); I.bloc('Fe%d' % s, 0.02, 0.06, 0.1, -L, s * 0.2, 0.36, P['fe'], bev=0.008)
        I.bloc('Re%d' % s, 0.04, 0.03, 0.12, L - 0.03, s * (w + 0.018), 0.46, P['no'], bev=0.01)
    I.bloc('Pare', 0.012, 0.45, 0.25, L + 0.002, 0, 0.375, P['vi'], bev=0.012); I.bloc('Gir', 0.02, 0.34, 0.085, L - 0.035, 0, 0.64, P['ja'], ry=-0.55, bev=0.004)
    I.bloc('Ar', 0.012, 0.4, 0.2, -L - 0.004, 0, 0.45, P['vi'], bev=0.01); I.bloc('Clim', 0.5, 0.34, 0.06, -0.35, 0, 0.775, P['gr'], bev=0.02); I.bloc('Bat', 0.42, 0.34, 0.045, 0.3, 0, 0.775, P['vf'], bev=0.018)
    roues(P, (0.56, -0.56), w, 0.11, P['gr'])
def tram(P):
    W, w = 0.5, 0.25
    for i, x in enumerate((-1.16, 0.0, 1.16)):
        a, b = x - 0.55, x + 0.55; bout = 1 if i == 2 else -1 if i == 0 else 0
        pts = [(a, 0.1), (a, 0.76), (b, 0.76), (b, 0.1)] if not bout else ([(a, 0.1), (a, 0.76), (b - 0.12, 0.76), (b + 0.14, 0.36), (b + 0.14, 0.1)] if bout > 0 else [(a - 0.14, 0.1), (a - 0.14, 0.36), (a + 0.12, 0.76), (b, 0.76), (b, 0.1)])
        profil('Cs%d' % i, pts, W, P['bl'], bev=0.04); profil('Ba%d' % i, [(p, z) for p, z in ((pts[0][0] - .004, 0.095), (pts[0][0] - .004, 0.29), (pts[-1][0] + .004, 0.29), (pts[-1][0] + .004, 0.095))], W + 0.012, P['vf'], bev=0.03)
        for s in (1, -1):
            I.bloc('Vt%d%d' % (i, s), 0.92, 0.008, 0.27, x - bout * 0.03, s * (w + 0.003), 0.37, P['vi'], bev=0.015); I.bloc('Li%d%d' % (i, s), 1.04, 0.01, 0.028, x, s * (w + 0.007), 0.305, P['ja'], bev=0)
            for q in (-0.13, 0.13): I.bloc('Pt%d%d%.1f' % (i, s, q), 0.19, 0.012, 0.5, x + q * 0.75, s * (w + 0.006), 0.13, P['vi'], bev=0.01)
            I.bloc('Pj%d%d' % (i, s), 0.014, 0.018, 0.5, x, s * (w + 0.007), 0.13, P['ve'], bev=0)
        if i < 2: I.bloc('Souf%d' % i, 0.12, W * 0.86, 0.56, x + 0.58, 0, 0.15, P['no'], bev=0.02)
        I.bloc('Toit%d' % i, 0.7, 0.32, 0.05, x - bout * 0.06, 0, 0.755, P['gr'], bev=0.015)
    vitre('Pare', [(1.85, -w, 0.36), (1.85, w, 0.36), (1.59, w, 0.76), (1.59, -w, 0.76)], 0.07, 0.93, 0.06, 0.9, P['vi']); vitre('ParA', [(-1.85, -w, 0.36), (-1.85, w, 0.36), (-1.59, w, 0.76), (-1.59, -w, 0.76)], 0.07, 0.93, 0.06, 0.9, P['vi'])
    for s in (1, -1): ell('Ph%d' % s, 1.85, s * 0.17, 0.3, 0.02, 0.05, 0.03, P['ph'], 2); I.bloc('Fe%d' % s, 0.02, 0.07, 0.05, -1.85, s * 0.17, 0.28, P['fe'], bev=0.008)
    for x, z0, x1, z1 in ((0.0, 0.8, 0.22, 0.95), (0.22, 0.95, 0.02, 1.1)): G.boudin('Pan%.1f' % z0, (x, 0, z0), (x1, 0, z1), 0.014, 0.014, P['no'])
    I.bloc('Arch', 0.03, 0.4, 0.02, 0.02, 0, 1.1, P['no'], bev=0.005)
def velo_seul(P, m, y=0.0, x=0.0, n='V'):
    for q in (-0.2, 0.2):
        I.cyl('%sRo%.1f' % (n, q), 0.125, 0.022, x + q, y - 0.011, 0.125, P['no'], seg=24, axis='Y'); I.cyl('%sRi%.1f' % (n, q), 0.095, 0.026, x + q, y - 0.013, 0.125, P['gr'], seg=24, axis='Y')
    for a, b in (((-0.2, 0.125), (-0.07, 0.3)), ((-0.07, 0.3), (0.13, 0.31)), ((0.13, 0.31), (0.0, 0.12)), ((0.0, 0.12), (-0.07, 0.3)), ((-0.2, 0.125), (0.0, 0.12)), ((0.2, 0.125), (0.12, 0.38))): G.boudin('%sT%.2f%.2f' % (n, a[0], b[0] + b[1]), (x + a[0], y, a[1]), (x + b[0], y, b[1]), 0.015, 0.015, m)
    I.bloc(n + 'Sel', 0.1, 0.05, 0.025, x - 0.08, y, 0.34, P['no'], bev=0.01); I.bloc(n + 'Gui', 0.025, 0.2, 0.022, x + 0.12, y, 0.39, P['no'], bev=0.006)
def cycliste(P, haut, casque, x=0.0):
    j = T('jean', '40587E'); h = 0.0
    for s in (1, -1):
        k = 0.05 if s > 0 else -0.05
        G.boudin('Cu%d' % s, (x - 0.07, s * 0.045, 0.4), (x + 0.07, s * 0.055, 0.31 + k), 0.042, 0.034, j); G.boudin('Mo%d' % s, (x + 0.07, s * 0.055, 0.31 + k), (x + 0.02 + k, s * 0.055, 0.11 + k), 0.032, 0.026, j); ell('Pi%d' % s, x + 0.045 + k, s * 0.055, 0.09 + k, 0.05, 0.028, 0.022, P['no'], 2)
        G.boudin('Br%d' % s, (x + 0.02, s * 0.075, 0.62), (x + 0.11, s * 0.08, 0.42), 0.028, 0.022, haut)
    ell('Bus', x - 0.03, 0, 0.53, 0.075, 0.09, 0.14, haut, 3); G.boudin('Cou', (x, 0, 0.62), (x + 0.03, 0, 0.71), 0.035, 0.033, P['pe']); ell('Tet', x + 0.04, 0, 0.735, 0.082, 0.078, 0.088, P['pe'], 3); ell('Cas', x + 0.03, 0, 0.778, 0.098, 0.09, 0.07, casque, 3)
def velo(P): velo_seul(P, P['ve']); cycliste(P, P['or_'], P['bl'])
def cargo(P):
    velo_seul(P, P['ja']); cycliste(P, P['bu'], P['ja'], -0.02)
    I.bloc('Cais', 0.46, 0.34, 0.3, 0.42, 0, 0.12, P['ve'], bev=0.025); I.bloc('CaiC', 0.48, 0.36, 0.035, 0.42, 0, 0.41, P['vf'], bev=0.01)
    for s in (1, -1): I.bloc('CaiF%d' % s, 0.3, 0.008, 0.06, 0.42, s * 0.172, 0.24, P['bl'], bev=0)
    roues(P, (0.42,), 0.2, 0.1, P['gr'], 'C'); I.bloc('Col', 0.2, 0.2, 0.14, 0.36, 0.02, 0.44, T('carton', 'C99C66'), bev=0.01); I.bloc('Col2', 0.15, 0.14, 0.1, 0.53, -0.05, 0.44, T('carton2', 'B98A54'), bev=0.01)
def navette(P):
    w = 0.25; profil('Cs', [(-0.52, 0.12), (-0.55, 0.36), (-0.46, 0.68), (0.46, 0.68), (0.55, 0.36), (0.52, 0.12)], 0.5, P['bl'], bev=0.06); profil('Ba', [(-0.53, 0.115), (-0.54, 0.24), (0.54, 0.24), (0.53, 0.115)], 0.51, P['bu'], bev=0.03)
    for s in (1, -1): I.bloc('Vt%d' % s, 0.86, 0.008, 0.3, 0, s * (w + 0.003), 0.3, P['vi'], bev=0.04); I.bloc('Po%d' % s, 0.014, 0.012, 0.42, 0, s * (w + 0.005), 0.17, P['bl'], bev=0)
    for s in (1, -1): vitre('Pa%d' % s, [(s * 0.55, -w, 0.36), (s * 0.55, w, 0.36), (s * 0.46, w, 0.68), (s * 0.46, -w, 0.68)], 0.08, 0.92, 0.02, 0.86, P['vi'])
    I.bloc('Led', 0.012, 0.34, 0.03, 0.545, 0, 0.27, P['ph'], bev=0.004); I.bloc('LedA', 0.012, 0.34, 0.03, -0.545, 0, 0.27, P['fe'], bev=0.004); I.cyl('Lid', 0.06, 0.06, 0, 0, 0.68, P['no'], seg=18); roues(P, (0.32, -0.32), w, 0.085, P['gr'])
def taxi(P, x=0.0, y=0.0, z=0.0, n=''):
    ell(n + 'Co', x, y, z + 0.3, 0.42, 0.2, 0.17, P['ja'], 4); ell(n + 'Bu', x + 0.12, y, z + 0.38, 0.27, 0.165, 0.15, P['vi'], 4); G.boudin(n + 'Qu', (x - 0.32, y, z + 0.33), (x - 0.62, y, z + 0.42), 0.055, 0.03, P['ja']); I.bloc(n + 'De', 0.13, 0.03, 0.2, x - 0.6, y, z + 0.4, P['no'], bev=0.01)
    for a in (0.3, -0.3):
        for s in (1, -1):
            G.boudin('%sBr%.1f%d' % (n, a, s), (x + a * 0.4, y + s * 0.1, z + 0.4), (x + a, y + s * 0.43, z + 0.5), 0.025, 0.02, P['no']); I.cyl('%sMo%.1f%d' % (n, a, s), 0.04, 0.08, x + a, y + s * 0.43, z + 0.47, P['no'], seg=14); I.cyl('%sHe%.1f%d' % (n, a, s), 0.2, 0.012, x + a, y + s * 0.43, z + 0.55, P['gr'], seg=26)
    for s in (1, -1): G.boudin('%sPa%d' % (n, s), (x - 0.22, y + s * 0.15, z + 0.06), (x + 0.22, y + s * 0.15, z + 0.06), 0.018, 0.018, P['no']); I.bloc('%sPb%d' % (n, s), 0.02, 0.02, 0.12, x, y + s * 0.15, z + 0.06, P['no'], bev=0)

# ------------------------------------------------------------------ installations
def rails(nom, x, y0, y1, P, z=0.06):
    I.bloc(nom + 'Bal', 0.8, y1 - y0, 0.03, x, (y0 + y1) / 2, z - 0.02, T('ballast', '9A9082'), bev=0.005)
    for k in range(int((y1 - y0) / 0.22)): I.bloc('%sTr%d' % (nom, k), 0.62, 0.09, 0.02, x, y0 + 0.11 + k * 0.22, z + 0.01, P['boisF'], bev=0)
    for s in (1, -1): I.bloc('%sRa%d' % (nom, s), 0.035, y1 - y0, 0.035, x + s * 0.2, (y0 + y1) / 2, z + 0.03, P['metal'], bev=0)
def rame(nom, x, y, L, m1, m2, Q, z=0.12):
    """Une rame posée le long de y."""
    I.bloc(nom + 'C', 0.56, L, 0.58, x, y, z + 0.05, m1, bev=0.06); I.bloc(nom + 'B', 0.575, L + .01, 0.17, x, y, z + 0.05, m2, bev=0.04)
    for s in (1, -1): I.bloc('%sV%d' % (nom, s), 0.01, L * 0.9, 0.2, x + s * 0.281, y, z + 0.33, Q['vi'], bev=0.02)
    for s in (1, -1): I.bloc('%sN%d' % (nom, s), 0.42, 0.01, 0.2, x, y + s * (L / 2 + .002), z + 0.33, Q['vi'], bev=0.02)
def gare(P):
    Q = tons(); S = 6.5; C.plaque(S, S, P)
    zt = C.corps('Aile', 1.7, 5.2, -1.9, 0, 0.05, 1, 0.95, P, fen=0.38, hf=0.52, pas=0.62); I.toit('ToitA', -1.9, 0, zt, 1.7, 5.2, 0.55, P['toit'], P['toit2'], P['mur'], faite='Y', debord=0.14, rangs=5, tuile=0.24)
    I.bloc('Cent', 2.0, 1.8, 1.75, -1.85, 0, 0.05, P['mur'], bev=0.03); I.toit('ToitC', -1.85, 0, 1.8, 2.0, 1.8, 0.62, P['toit'], P['toit2'], P['mur'], faite='X', debord=0.13, rangs=5, tuile=0.24)
    for s, f in ((1, '+x'), (-1, '-x')):
        for y in (-0.5, 0, 0.5): I.fenetre('Fc%d%.1f' % (s, y), f, -1.85 + s * 1.0, y, 0.12, 0.34, 0.7, P, volets=False)
    I.cyl('HoO', 0.34, 0.05, -0.84, 0, 1.62, P['enseigne'], seg=28, axis='X'); I.cyl('HoC', 0.28, 0.08, -0.84, 0, 1.62, P['cadre'], seg=28, axis='X'); I.bloc('HoA', 0.02, 0.03, 0.2, -0.74, 0, 1.62, P['metal'], bev=0); I.bloc('HoB', 0.02, 0.15, 0.03, -0.74, 0.06, 1.6, P['metal'], bev=0)
    I.bloc('EnsF', 0.05, 1.2, 0.3, -0.82, 0, 0.95, P['enseigne'], bev=0.01); texte('GareT', 'GARE', -0.78, 0, 1.1, 0.34, P['cadre'], 1.0)
    I.bloc('Quai', 0.95, 6.1, 0.16, -0.15, 0, 0.05, P['pierre'], bev=0.02); I.bloc('QuaiJ', 0.06, 6.1, 0.012, 0.25, 0, 0.21, Q['ja'], bev=0)
    I.bloc('Marq', 0.95, 4.4, 0.06, -0.15, 0, 1.02, Q['vf'], bev=0.02)
    for y in (-1.9, -0.65, 0.65, 1.9): I.cyl('Mp%.1f' % y, 0.04, 0.85, 0.05, y, 0.2, P['metal'], seg=10)
    rails('R1', 0.85, -3.2, 3.2, P); rails('R2', 1.85, -3.2, 3.2, P); rame('Tr1', 0.85, 0.72, 2.0, Q['bl'], Q['bu'], Q); rame('Tr2', 0.85, -1.4, 2.0, Q['bl'], Q['bu'], Q)
    for y in (-2.6, 2.6): I.cyl('Pc%.1f' % y, 0.035, 1.6, 2.45, y, 0.05, P['metal'], seg=8); I.bloc('Pb%.1f' % y, 1.9, 0.04, 0.04, 1.55, y, 1.6, P['metal'], bev=0)
    for i, (x, y) in enumerate(((2.8, 0.0), (-2.9, 2.9), (-2.9, -2.9))): I.arbre('Arb%d' % i, x, y, h=1.3, r=0.36)
def metro(P):
    Q = tons(); I.bloc('Dal', 1.7, 1.7, 0.05, 0, 0, 0, P['dalle'], bev=0.02); I.bloc('Trou', 1.15, 0.72, 0.02, 0.05, 0, 0.045, T('fond', '20242C', peint=False), bev=0)
    for k in range(6): I.bloc('Mar%d' % k, 0.17, 0.66, 0.02, 0.52 - k * 0.17, 0, 0.066 - k * 0.0004, I.mat('tra_mar%d' % k, ('D8D2C4', 'B8B2A6', '969088', '726E6A', '504E4E', '34343A')[k]), bev=0)
    for s in (1, -1): I.bloc('Mu%d' % s, 1.25, 0.08, 0.34, 0.0, s * 0.41, 0.05, P['pierre'], bev=0.02); I.bloc('Gl%d' % s, 1.2, 0.025, 0.42, 0.0, s * 0.41, 0.39, Q['vi'], bev=0.005)
    I.bloc('MuF', 0.08, 0.9, 0.34, -0.6, 0, 0.05, P['pierre'], bev=0.02); I.bloc('GlF', 0.025, 0.8, 0.42, -0.6, 0, 0.39, Q['vi'], bev=0.005)
    for k in range(7):      # la verrière courbe
        a = -0.9 + k * 0.3; I.bloc('Ver%d' % k, 1.42, 0.17, 0.035, -0.02, math.sin(a) * 0.56, 0.72 + math.cos(a) * 0.26, Q['ve'] if k % 2 == 0 else Q['vi'], rx=-a * 0.75, bev=0.006)
    for x in (0.62, -0.62):
        for s in (1, -1): I.cyl('Po%.1f%d' % (x, s), 0.025, 0.85, x, s * 0.42, 0.05, Q['vf'], seg=10)
    I.cyl('MatM', 0.035, 1.5, 0.7, 0.62, 0.05, P['metal'], seg=10)
    I.bloc('MC', 0.42, 0.42, 0.42, 0.7, 0.62, 1.42, Q['bu'], bev=0.05)
    m = Q['bl']
    for s in (1, -1):      # un M sur les quatre faces du cube
        for ax in 'XY':
            pts = [(-0.12, 1.52), (-0.12, 1.75), (0, 1.6), (0.12, 1.75), (0.12, 1.52)]
            pos = lambda o, z: (0.7 + s * 0.215, 0.62 + o, z) if ax == 'X' else (0.7 + o, 0.62 + s * 0.215, z)
            for q in range(4): G.boudin('M%s%d%d' % (ax, s, q), pos(*pts[q]), pos(*pts[q + 1]), 0.024, 0.024, m)
def velos(P):
    Q = tons(); I.bloc('Dal', 1.7, 1.7, 0.05, 0, 0, 0, P['dalle'], bev=0.02)
    for k in range(5):
        y = -0.62 + k * 0.29; velo_seul(Q, (Q['ve'], Q['ja'], Q['ve'], Q['or_'], Q['ve'])[k], y=y, x=0.05, n='V%d' % k); I.bloc('At%d' % k, 0.1, 0.07, 0.3, 0.36, y, 0.05, Q['gr'], bev=0.015)
    for o in list(K.objets()):
        if o.name.startswith('V'): o.location.z += 0.05
    I.bloc('Bor', 0.16, 0.24, 0.72, -0.05, 0.76, 0.05, Q['vf'], bev=0.03); I.bloc('Ecr', 0.02, 0.15, 0.17, 0.035, 0.76, 0.5, Q['vi'], bev=0.005)
    for y in (-0.78, 0.6): I.cyl('Pa%.1f' % y, 0.028, 1.1, -0.35, y, 0.05, P['metal'], seg=10)
    I.bloc('Toit', 1.05, 1.65, 0.05, 0.02, -0.08, 1.12, Q['ve'], ry=0.12, bev=0.015)
def borne(P):
    Q = tons(); I.bloc('Dal', 1.75, 1.75, 0.04, 0, 0, 0, P['bitume'], bev=0.02)
    for k in range(3): I.bloc('Li%d' % k, 1.1, 0.035, 0.006, 0.22, -0.78 + k * 0.78, 0.04, Q['bl'], bev=0)
    for k in range(2):
        y = -0.39 + k * 0.78; I.bloc('Pl%d' % k, 1.08, 0.7, 0.005, 0.22, y, 0.04, T('place', '3E9E66'), bev=0)
        I.bloc('Bo%d' % k, 0.17, 0.22, 0.62, -0.6, y, 0.04, Q['bl'], bev=0.04); I.bloc('Bv%d' % k, 0.175, 0.225, 0.13, -0.6, y, 0.5, Q['ve'], bev=0.03); I.bloc('Be%d' % k, 0.01, 0.12, 0.12, -0.51, y, 0.34, Q['vi'], bev=0.004)
        G.boudin('Ca%d' % k, (-0.52, y + 0.06, 0.36), (-0.3, y + 0.12, 0.24), 0.014, 0.014, Q['no'])
    av = set(o.name for o in K.objets()); G.auto('citadine', (Q['bu'], Q['gr'], Q['vi'], Q['ph'], Q['fe'], Q['no']))
    for o in K.objets():
        if o.name not in av: o.location.x += 0.22; o.location.y += 0.39; o.location.z += 0.04
    I.cyl('Mat', 0.035, 1.35, -0.72, 0, 0.04, P['metal'], seg=10); I.bloc('Pan', 0.05, 0.42, 0.42, -0.72, 0, 1.2, Q['ve'], bev=0.03)
    for s in (1, -1): I.prisme('Ec%d' % s, [(0.02, 0.36), (-0.11, 0.17), (-0.01, 0.17), (-0.04, 0.05), (0.11, 0.24), (0.01, 0.24)], 0.02, 'X', Q['ja'], x=-0.72 + s * 0.03, y=0, z=1.2)
def maglev(P):
    Q = tons(); S = 6.5; C.plaque(S, S, P); cl = T('clair', 'EDF2F5', rugo=0.3); x = 0.9
    for y in (-2.6, -0.9, 0.9, 2.6): I.cyl('Pi%.1f' % y, 0.2, 1.3, x, y, 0.05, P['beton'], seg=22, r2=0.14); I.bloc('Ch%.1f' % y, 1.2, 0.34, 0.14, x, y, 1.28, P['beton'], bev=0.03)
    I.bloc('Voie', 0.82, 6.5, 0.16, x, 0, 1.4, cl, bev=0.02); I.bloc('Rail', 0.2, 6.5, 0.1, x, 0, 1.55, Q['no'], bev=0.01)
    for s in (1, -1): I.bloc('Led%d' % s, 0.03, 6.5, 0.05, x + s * 0.41, 0, 1.46, T('led', '59D0E8', peint=False, nuit='8FF0FF'), bev=0)
    # la rame, nez effilés
    I.bloc('Ra', 0.6, 2.9, 0.52, x, 0, 1.72, Q['bl'], bev=0.12); I.bloc('RaB', 0.61, 2.7, 0.1, x, 0, 1.8, Q['ve'], bev=0.02)
    for s in (1, -1): ell('Nez%d' % s, x, s * 1.42, 1.93, 0.29, 0.75, 0.24, Q['bl'], 4); ell('NezV%d' % s, x, s * 1.62, 2.03, 0.2, 0.42, 0.15, Q['vi'], 3)
    for s in (1, -1): I.bloc('RaV%d' % s, 0.01, 2.6, 0.17, x + s * 0.3, 0, 1.98, Q['vi'], bev=0.02)
    # la gare de verre : des arceaux blancs
    I.bloc('QuB', 1.7, 3.6, 1.4, -0.75, 0, 0.05, cl, bev=0.05)
    for f, y in (('-y', -1.8), ('+y', 1.8)): I.fenetre('Vg' + f, f, -0.75, y, 0.2, 1.3, 0.95, P, volets=False, croisillon=False)
    I.fenetre('Vx', '-x', -1.6, 0, 0.2, 3.0, 0.95, P, volets=False, croisillon=False); I.fenetre('Vx2', '+x', 0.1, 0, 0.2, 1.4, 0.8, P, volets=False, croisillon=False)
    for k in range(6):
        y = -1.75 + k * 0.7
        for j in range(12):
            a0, a1 = math.pi * j / 12, math.pi * (j + 1) / 12; G.boudin('Ar%d_%d' % (k, j), (-0.1 + math.cos(a0) * 1.65, y, 1.45 + math.sin(a0) * 1.35), (-0.1 + math.cos(a1) * 1.65, y, 1.45 + math.sin(a1) * 1.35), 0.045, 0.045, Q['bl'])
    for j in range(5, 11):
        a = math.pi * (j + 0.5) / 12; I.bloc('Ve%d' % j, 0.46, 3.5, 0.02, -0.1 + math.cos(a) * 1.62, 0, 1.44 + math.sin(a) * 1.32, Q['vi'] if j % 2 else P['toit'], ry=math.pi / 2 - a, bev=0)
    for i, (px, py) in enumerate(((2.7, 2.6), (2.7, -2.6), (-2.7, 2.7), (-2.7, -2.7), (2.8, 0))): I.arbre('Arb%d' % i, px, py, h=1.3, r=0.36)
def vertiport(P):
    Q = tons(); C.plaque(4.3, 4.3, P); I.cyl('So', 1.35, 0.5, 0.45, -0.35, 0.05, P['mur'], seg=36); I.cyl('Pa', 1.55, 0.12, 0.45, -0.35, 0.55, Q['vf'], seg=40); I.cyl('Pb', 1.38, 0.015, 0.45, -0.35, 0.67, P['bitume'], seg=40)
    for k in range(20): a = k * math.pi / 10; I.bloc('Ce%d' % k, 0.09, 0.26, 0.012, 0.45 + math.cos(a) * 1.18, -0.35 + math.sin(a) * 1.18, 0.683, Q['ja'], rz=a, bev=0)
    for k in range(10): a = k * math.pi / 5; I.cyl('La%d' % k, 0.04, 0.08, 0.45 + math.cos(a) * 1.47, -0.35 + math.sin(a) * 1.47, 0.67, T('led', '59D0E8', peint=False, nuit='8FF0FF'), seg=10)
    for i in range(5): a = 0.9 + i * 0.55; I.fenetre('Fs%d' % i, '+x', 0.45 + 1.33, -0.35 + (-0.8 + i * 0.4), 0.15, 0.001, 0.001, P, volets=False) if False else None
    I.bloc('Term', 1.1, 2.6, 1.35, -1.45, 0.55, 0.05, P['mur'], bev=0.04); I.fenetre('Tv', '+x', -0.9, 0.95, 0.3, 1.4, 0.8, P, volets=False, croisillon=False); I.fenetre('Tw', '-x', -2.0, 0.55, 0.3, 1.9, 0.8, P, volets=False, croisillon=False)
    for f, y in (('+y', 1.85), ('-y', -0.75)): I.fenetre('Tg' + f, f, -1.45, y, 0.3, 0.7, 0.8, P, volets=False, croisillon=False)
    I.bloc('TT', 1.24, 2.74, 0.12, -1.45, 0.55, 1.4, P['toit'], bev=0.03); I.bloc('Rampe', 0.5, 0.6, 0.07, -0.75, -0.15, 0.6, P['pierre'], bev=0.01)
    taxi(Q, 0.45, -0.35, 0.69); I.cyl('MatV', 0.025, 0.8, -1.75, 1.6, 1.5, P['metal'], seg=8); I.cyl('Man', 0.03, 0.34, -1.75, 1.6, 2.2, Q['or_'], seg=12, axis='X', r2=0.08)
    I.arbre('Arb', 1.75, 1.75, h=1.3, r=0.36)

VEH = [('bus', bus), ('tram', tram), ('velo', velo), ('cargo', cargo), ('navette', navette), ('taxi', taxi)]
pub = lambda **kw: C.cpal(toit=CUIVRE, **kw)
INS = [('tr_gare', gare, pub(mur='F6E2BC', enseigne='2F4F8A'), 3), ('tr_metro', metro, pub(), 4), ('tr_velos', velos, pub(), 4), ('tr_borne', borne, pub(), 4), ('tr_maglev', maglev, pub(mur='EDF2F5'), 3), ('tr_vertiport', vertiport, pub(mur='EEF0F2'), 3)]
def etapes(quoi=''):
    Q = [q for q in quoi.split(',') if q]; out = []
    for t, f in VEH:
        if Q and t not in Q: continue
        def e(t=t, f=f):
            I.scene(); random.seed(3); K.debut('COL_veh'); f(tons()); bpy.context.view_layer.update(); I.filtre(True); r = G.vues('v_' + t, 6); I.filtre(False); return list(r)
        out.append(e)
    for cle, f, pal, k in INS:
        if Q and cle not in Q: continue
        def e(cle=cle, f=f, pal=pal, k=k):
            I.scene(); random.seed(5); K.debut('COL_' + cle); P = B.Pal(cle, B.couleurs_derivees(pal)); f(P); bpy.context.view_layer.update()
            return list(I.rendre_vues(cle, n_vues=4, k=k, dossier=OUTD))
        out.append(e)
    return out
