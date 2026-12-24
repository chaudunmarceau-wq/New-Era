# prod_commerces.py — commerces et bâtiments publics dans la DA illustrée
import bpy, math, random, os
import ne_atelier as A, ne_kit as K, ne_illustre as I, ne_bati as B
from prod_logements import tronc_pyramide, lucarne

OUTD = os.path.join(os.path.dirname(A.OUT), 'illustre')

# ======================================================================= petits commerces (1 case, 2 vues)
def boutique(props=None):
    def f(P, sol=False):
        sx, sy = 1.6, 1.8
        I.bloc('Socle', sx + 0.1, sy + 0.1, 0.08, 0, 0, 0, P['pierre'], bev=0.02)
        I.bloc('Rdc', sx, sy, 0.8, 0, 0, 0.08, P['base'], bev=0.025)
        I.bloc('Etage', sx, sy, 0.62, 0, 0, 0.88, P['mur'], bev=0.025)
        I.bloc('Bande', sx + 0.05, sy + 0.05, 0.05, 0, 0, 0.86, P['pierre'], bev=0.012)
        I.toit('Toit', 0, 0, 1.5, sx, sy, 0.62, P['toit'], P['toit2'], P['mur'], faite='Y', debord=0.12, rangs=6, tuile=0.2)
        B.cheminee('Chem', -0.35, 0.55, 1.65, 2.2, P)
        # la devanture : bandeau d'enseigne, vitrines, porte, store
        I.bloc('Devanture', 0.06, sy - 0.1, 0.8, sx / 2 + 0.02, 0, 0.08, P['devanture'], bev=0.012)
        I.bloc('Enseigne', 0.07, 1.2, 0.16, sx / 2 + 0.06, 0, 0.66, P['enseigne'], bev=0.015)
        for i in range(5): I.bloc('Lettre%d' % i, 0.02, 0.12, 0.06, sx / 2 + 0.1, -0.36 + i * 0.18, 0.71, P['cadre'], bev=0)
        for s in (1, -1): I.fenetre('Vit%d' % s, '+x', sx / 2 + 0.05, s * 0.5, 0.18, 0.5, 0.42, P, volets=False, croisillon=False)
        I.porte('Porte', '+x', sx / 2 + 0.05, 0.0, 0.08, 0.3, 0.56, P, auvent=False)
        B.store('Store', '+x', sx / 2 + 0.05, 0, 0.82, 1.6, P, m=P['volet'], prof=0.38)
        for s in (1, -1):
            I.fenetre('E%d' % s, '+x', sx / 2, s * 0.45, 1.0, 0.28, 0.34, P, volets=True, jardiniere=(s > 0))
            I.fenetre('G%d' % s, '-y', s * 0.4, -sy / 2, 1.0, 0.28, 0.34, P, volets=True)
            I.fenetre('Gr%d' % s, '-y', s * 0.4, -sy / 2, 0.3, 0.3, 0.36, P, volets=False)
            I.fenetre('B%d' % s, '-x', -sx / 2, s * 0.45, 1.0, 0.28, 0.34, P, volets=True)
        I.fenetre('Og', '-y', 0, -sy / 2, 1.62, 0.2, 0.22, P, volets=False)
        if props: props(P, sx, sy)
    return f

def p_cafe(P, sx, sy):
    for i, y in enumerate((-0.55, 0.55)):
        x = sx / 2 + 0.42
        I.cyl('Tab%d' % i, 0.13, 0.03, x, y, 0.3, P['cadre'], seg=16); I.cyl('TabP%d' % i, 0.02, 0.3, x, y, 0.0, P['metal'], seg=8)
        for s in (1, -1):
            I.bloc('Ch%d%d' % (i, s), 0.1, 0.1, 0.02, x, y + s * 0.2, 0.18, P['volet'], bev=0.005)
            I.bloc('ChD%d%d' % (i, s), 0.1, 0.02, 0.12, x, y + s * 0.25, 0.18, P['volet'], bev=0.004)
            for a in (-1, 1): I.bloc('ChP%d%d%d' % (i, s, a), 0.015, 0.015, 0.18, x + a * 0.04, y + s * 0.2, 0.0, P['metal'], bev=0)
        I.cyl('Tasse%d' % i, 0.025, 0.03, x + 0.04, y, 0.33, P['cadre'], seg=8)
    I.bloc('Ardoise', 0.05, 0.2, 0.28, sx / 2 + 0.3, 0.0, 0.0, P['boisF'], ry=0.15, bev=0.008)

def p_pharmacie(P, sx, sy):
    x = sx / 2 + 0.08; z = 1.15
    I.bloc('CroixP', 0.04, 0.08, 0.32, x + 0.15, 0.62, z, P['metal'], bev=0)
    I.bloc('CroixV', 0.06, 0.08, 0.26, x + 0.15, 0.78, z + 0.0, P['croix'], bev=0.01)
    I.bloc('CroixH', 0.06, 0.26, 0.08, x + 0.15, 0.78, z + 0.09, P['croix'], bev=0.01)
    I.bloc('Pot', 0.05, 0.08, 0.04, x + 0.08, 0.7, z + 0.11, P['metal'], bev=0)

def p_etal(couleurs):
    def f(P, sx, sy):
        x = sx / 2 + 0.38
        for i, y in enumerate((-0.62, -0.32, 0.32, 0.62)):
            I.bloc('Cagette%d' % i, 0.26, 0.24, 0.1, x, y, 0.2, P['bois'], rx=0, ry=-0.25, bev=0.01)
            I.bloc('Pied%d' % i, 0.22, 0.2, 0.2, x, y, 0.0, P['boisF'], bev=0.01)
            for k in range(6):
                I.boule('Fr%d%d' % (i, k), 0.035, x + random.uniform(-0.07, 0.07), y + random.uniform(-0.07, 0.07), 0.32 + random.uniform(0, 0.02),
                        couleurs[(i + k) % len(couleurs)], sub=1)
    return f

def p_fleuriste(P, sx, sy):
    x = sx / 2 + 0.36
    for i, y in enumerate((-0.65, -0.35, 0.35, 0.65)):
        for e, (dx, z) in enumerate(((0.12, 0.0), (-0.04, 0.12))):
            I.cyl('Seau%d%d' % (i, e), 0.06, 0.1, x + dx, y, z, P['metal'], seg=10)
            if e: I.bloc('Marche%d%d' % (i, e), 0.14, 0.16, 0.02, x + dx, y, z - 0.02, P['bois'], bev=0.004)
            I.boule('Bou%d%d' % (i, e), 0.075, x + dx, y, z + 0.16, P['feuille'], sub=2)
            for k in range(4):
                I.boule('Fl%d%d%d' % (i, e, k), 0.03, x + dx + random.uniform(-0.05, 0.05), y + random.uniform(-0.05, 0.05), z + 0.2 + random.uniform(0, 0.03),
                        P['fleurs'][(i + k) % 3] if k % 2 else P['volet'], sub=1)

def p_livres(P, sx, sy):
    x = sx / 2 + 0.36
    for i, y in enumerate((-0.55, 0.55)):
        I.bloc('Bac%d' % i, 0.3, 0.42, 0.24, x, y, 0.0, P['boisF'], bev=0.01)
        for k in range(9):
            I.bloc('Liv%d%d' % (i, k), 0.18, 0.035, 0.12, x, y - 0.17 + k * 0.042, 0.24, P['fleurs'][k % 3] if k % 2 else P['volet'], ry=-0.25, bev=0.003)

def p_poisson(P, sx, sy):
    x = sx / 2 + 0.38
    I.bloc('Etal', 0.32, 1.3, 0.3, x, 0, 0.0, P['cadre'], bev=0.015)
    I.bloc('Glace', 0.28, 1.24, 0.04, x, 0, 0.3, P['glace'], bev=0.01)
    for k in range(7):
        I.boule('Pois%d' % k, 0.04, x, -0.5 + k * 0.16, 0.36, P['metal'] if k % 2 else P['volet'], sx=1, sy=2.2, sz=0.6, sub=2)

def p_boulangerie(P, sx, sy):
    I.cyl('Baguette', 0.035, 0.46, sx / 2 + 0.16, -0.23, 0.98, P['pain'], seg=10, axis='Y')
    I.bloc('Banc', 0.14, 0.5, 0.04, sx / 2 + 0.36, 0.55, 0.2, P['bois'], bev=0.01)
    for s in (1, -1): I.bloc('BancP%d' % s, 0.1, 0.03, 0.2, sx / 2 + 0.36, 0.55 + s * 0.2, 0.0, P['boisF'], bev=0)

def p_boucherie(P, sx, sy):
    I.bloc('Ardoise', 0.05, 0.2, 0.28, sx / 2 + 0.3, 0.62, 0.0, P['boisF'], ry=0.15, bev=0.008)

def p_ressourcerie(P, sx, sy):
    x = sx / 2 + 0.4
    for k, (dx, dy, m) in enumerate(((0, -0.6, 'bois'), (0.05, -0.25, 'boisF'), (-0.02, 0.5, 'bois'))):
        I.bloc('Carton%d' % k, 0.24, 0.26, 0.2, x + dx, dy, 0.0, P['carton'], rz=random.uniform(-0.3, 0.3), bev=0.01)
    I.bloc('Chaise', 0.16, 0.16, 0.02, x, 0.15, 0.18, P['volet'], bev=0.004)
    I.bloc('ChaiseD', 0.02, 0.16, 0.18, x - 0.07, 0.15, 0.18, P['volet'], bev=0.004)
    I.cyl('Velo', 0.1, 0.02, x + 0.05, 0.75, 0.1, P['metal'], seg=14, axis='Y')

FRUITS = None
def _fruits():
    return [I.mat('fruit_r', 'D8403A', peint=False), I.mat('fruit_o', 'F0962E', peint=False), I.mat('fruit_v', '7FB43E', peint=False), I.mat('fruit_j', 'F2CF3A', peint=False)]

SHOP_BASE = dict(mur='F2E8D4', base='E8DCC4', toit='DE7A4E', porte='3F5A6A', carton='C8A070', pain='D8A050', glace='DDEEF2', croix='3FB45A')
def shop_pal(**kw):
    d = dict(SHOP_BASE); d.update(kw); return d

# ======================================================================= grands bâtiments
def plaque(sx, sy, P, m='dalle'):
    I.bloc('Plaque', sx, sy, 0.05, 0, 0, 0, P[m], bev=0.02)

def drapeau(nom, x, y, P, h=1.6):
    I.cyl(nom, 0.025, h, x, y, 0.05, P['cadre'], seg=8)
    for i, c in enumerate(('drap_b', 'cadre', 'drap_r')):
        I.bloc(nom + '_%d' % i, 0.02, 0.13, 0.28, x, y + 0.08 + i * 0.13, h - 0.25, P[c], bev=0)

def corps(nom, sx, sy, x, y, z0, n, he, P, m='mur', fen=0.28, hf=0.38, pas=0.55, volets=False, faces=('+x', '-x', '+y', '-y'), jard=False):
    I.bloc(nom, sx, sy, n * he, x, y, z0, P[m], bev=0.025)
    for e in range(n):
        z = z0 + e * he + (he - hf) * 0.45
        for f, c, L, axe in B.faces_rect(sx, sy):
            if f not in faces: continue
            k = max(1, int(L / pas))
            B.rangee('%s%d%s' % (nom, e, f), f, c, L, axe, k, z, fen, hf, P, ox=x, oy=y, volets=volets, jardiniere=jard and e > 0)
        if e: I.bloc('%sB%d' % (nom, e), sx + 0.03, sy + 0.03, 0.03, x, y, z0 + e * he - 0.015, P['mur2'], bev=0.008)
    return z0 + n * he

def toit_croupe(nom, sx, sy, z, h, P, x=0, y=0, m='toit', deb=0.14):
    tronc_pyramide(nom, sx + 2 * deb, sy + 2 * deb, max(0.05, sx - sy * 0.9) if sx > sy else 0.05, max(0.05, sy - sx * 0.9) if sy > sx else 0.05, h, z, P[m], x=x, y=y)
    I.bloc(nom + '_rive', sx + 2 * deb + 0.02, sy + 2 * deb + 0.02, 0.05, x, y, z - 0.03, P['mur2'], bev=0.015)

def mairie(P, sol=False):
    plaque(4.2, 4.2, P)
    I.bloc('Pav', 0.9, 1.6, 0.02, 1.75, 0, 0.05, P['pierre'], bev=0.01)
    z = 0.05
    I.bloc('Socle', 2.9, 3.5, 0.25, -0.5, 0, z, P['pierre'], bev=0.04)
    zt = corps('Corps', 2.7, 3.3, -0.5, 0, z + 0.25, 2, 0.78, P, fen=0.3, hf=0.46, pas=0.6, volets=True, jard=True)
    I.bloc('Corniche', 2.82, 3.42, 0.1, -0.5, 0, zt, P['pierre'], bev=0.025)
    toit_croupe('Toit', 2.7, 3.3, zt + 0.08, 0.95, P, x=-0.5)
    # avant-corps, fronton, horloge, perron
    I.bloc('Avant', 0.4, 1.3, 1.85, 1.0, 0, z + 0.25, P['mur2'], bev=0.03)
    I.prisme('Fronton', [(-0.75, 0), (0.75, 0), (0, 0.5)], 0.46, 'X', P['pierre'], x=1.0, y=0, z=z + 2.1)
    I.cyl('Horloge', 0.2, 0.05, 1.23, 0, z + 2.28, P['cadre'], seg=24, axis='X'); I.cyl('HorlogeC', 0.23, 0.04, 1.21, 0, z + 2.28, P['or'], seg=24, axis='X')
    I.porte('Porte', '+x', 1.2, 0, z + 0.25, 0.46, 0.82, P, auvent=False)
    I.fenetre('FB', '+x', 1.2, 0, z + 1.28, 0.4, 0.55, P, volets=False)
    B.balcon_fer('Bal', '+x', 1.2, 0, z + 1.2, 0.9, P, prof=0.22)
    for k in range(3): I.bloc('Marche%d' % k, 0.36 - k * 0.1, 1.1 - k * 0.14, 0.08, 1.38 - k * 0.05, 0, z + k * 0.08, P['pierre'], bev=0.015)
    I.bloc('Clocheton', 0.42, 0.42, 0.45, -0.5, 0, zt + 0.75, P['mur2'], bev=0.02)
    tronc_pyramide('ClochT', 0.56, 0.56, 0.04, 0.04, 0.42, zt + 1.2, P['toit'], x=-0.5)
    drapeau('Mat', 1.75, 1.3, P); drapeau('Mat2', 1.75, -1.3, P)
    for i, y in enumerate((-1.75, 1.75)): I.arbre('Arb%d' % i, 1.6, y, h=1.5, r=0.42)
    for i, y in enumerate((-0.85, 0.85)): B.buisson('Mas%d' % i, 1.45, y, r=0.16)

def mairie_bois(P, sol=False):
    plaque(4.0, 4.0, P, 'gazon')
    I.bloc('Socle', 2.8, 2.4, 0.2, -0.3, 0, 0.05, P['pierre'], bev=0.03)
    zt = corps('Corps', 2.6, 2.2, -0.3, 0, 0.25, 1, 0.9, P, m='bois', fen=0.3, hf=0.44, pas=0.6, volets=True)
    for f, c, L, axe in B.faces_rect(2.6, 2.2):
        nx, ny = I.FACES[f]
        for k in range(7): I.bloc('Pl%s%d' % (f, k), 0.02 if nx else L, L if nx else 0.02, 0.022, -0.3 + c[0] + nx * 0.01, c[1] + ny * 0.01, 0.3 + k * 0.12, P['boisF'], bev=0)
    I.toit('Toit', -0.3, 0, zt, 2.6, 2.2, 0.8, P['toit'], P['toit2'], P['bois'], faite='Y', debord=0.18, rangs=8, tuile=0.22)
    I.porte('Porte', '+x', 1.0, 0, 0.25, 0.42, 0.68, P)
    I.bloc('Marche', 0.3, 0.8, 0.1, 1.15, 0, 0.05, P['pierre'], bev=0.015)
    I.bloc('Clocheton', 0.36, 0.36, 0.4, -0.3, 0, zt + 0.62, P['bois'], bev=0.02)
    tronc_pyramide('ClochT', 0.5, 0.5, 0.04, 0.04, 0.36, zt + 1.02, P['toit'], x=-0.3)
    drapeau('Mat', 1.6, 1.2, P)
    for i, (x, y) in enumerate(((1.5, -1.5), (-1.7, 1.6), (1.6, 1.65))): I.arbre('Arb%d' % i, x, y, h=1.4, r=0.4)

def mairie_brique(P, sol=False):
    plaque(4.4, 4.4, P)
    I.bloc('Socle', 3.6, 3.3, 0.25, -0.3, 0, 0.05, P['pierre'], bev=0.04)
    zt = corps('Corps', 3.4, 3.1, -0.3, 0, 0.3, 2, 0.8, P, m='brique', fen=0.3, hf=0.48, pas=0.55, volets=False)
    for x in (-1.95, 1.35):
        for y in (-1.5, 1.5): I.bloc('Ch%.1f%.1f' % (x, y), 0.18, 0.18, 1.6, x, y, 0.3, P['pierre'], bev=0.02)
    I.bloc('Corniche', 3.5, 3.2, 0.1, -0.3, 0, zt, P['pierre'], bev=0.025)
    toit_croupe('Toit', 3.4, 3.1, zt + 0.08, 0.9, P, x=-0.3)
    I.bloc('Beffroi', 0.7, 0.7, 1.5, -0.3, 0, zt + 0.4, P['brique'], bev=0.03)
    I.cyl('Horloge', 0.2, 0.05, 0.06, 0, zt + 1.5, P['cadre'], seg=24, axis='X')
    tronc_pyramide('BefT', 0.86, 0.86, 0.05, 0.05, 0.7, zt + 1.9, P['toit'], x=-0.3)
    I.bloc('Portique', 0.5, 1.4, 1.6, 1.55, 0, 0.3, P['pierre'], bev=0.03)
    for y in (-0.5, -0.17, 0.17, 0.5): I.cyl('Col%.2f' % y, 0.06, 1.3, 1.85, y, 0.3, P['cadre'], seg=12)
    I.bloc('Entab', 0.36, 1.5, 0.22, 1.78, 0, 1.6, P['pierre'], bev=0.02)
    I.porte('Porte', '+x', 1.3, 0, 0.3, 0.42, 0.75, P, auvent=False)
    for k in range(3): I.bloc('Marche%d' % k, 0.5 - k * 0.12, 1.5 - k * 0.12, 0.09, 1.85 - k * 0.06, 0, 0.05 + k * 0.09, P['pierre'], bev=0.015)
    drapeau('Mat', 2.0, 1.4, P); drapeau('Mat2', 2.0, -1.4, P)
    for i, y in enumerate((-1.9, 1.9)): I.arbre('Arb%d' % i, 1.9, y, h=1.4, r=0.38)

def ecole(P, sol=False):
    plaque(4.3, 4.3, P)
    I.bloc('Cour', 1.6, 2.4, 0.02, 1.15, -0.6, 0.05, P['cour'], bev=0.01)
    for k, c in enumerate(('marelle1', 'marelle2', 'marelle1', 'marelle2')): I.bloc('Mar%d' % k, 0.18, 0.18, 0.01, 1.1, -1.4 + k * 0.2, 0.07, P[c], bev=0)
    zt = corps('Corps', 1.7, 3.6, -1.15, 0.2, 0.05, 2, 0.75, P, fen=0.34, hf=0.42, pas=0.55)
    I.toit('Toit', -1.15, 0.2, zt, 1.7, 3.6, 0.7, P['toit'], P['toit2'], P['mur'], faite='Y', debord=0.14, rangs=6, tuile=0.22)
    zt2 = corps('Aile', 2.0, 1.3, 0.45, 1.35, 0.05, 1, 0.8, P, fen=0.34, hf=0.42, pas=0.55)
    I.toit('Toit2', 0.45, 1.35, zt2, 2.0, 1.3, 0.55, P['toit'], P['toit2'], P['mur'], faite='X', debord=0.12, rangs=5, tuile=0.22)
    I.porte('Porte', '+x', -0.3, -0.6, 0.05, 0.4, 0.66, P)
    I.bloc('Preau', 1.2, 1.0, 0.05, 1.2, 0.95, 0.82, P['toit'], bev=0.015)
    for x in (0.7, 1.7):
        for y in (0.55, 1.35): I.cyl('PP%.1f%.1f' % (x, y), 0.035, 0.78, x, y, 0.05, P['metal'], seg=8)
    I.arbre('Arb', 1.35, -1.55, h=1.6, r=0.46)
    for k in range(5): I.cyl('Grille%d' % k, 0.02, 0.4, 2.05, -2.0 + k * 0.5, 0.05, P['metal'], seg=6)
    I.bloc('Lisse', 0.03, 2.1, 0.03, 2.05, -1.0, 0.38, P['metal'], bev=0)
    drapeau('Mat', 1.95, 1.9, P)
    I.bloc('Panneau', 0.04, 0.6, 0.2, 2.0, -0.3, 0.5, P['enseigne'], bev=0.01)

def biblio(P, sol=False):
    plaque(4.2, 4.2, P)
    I.bloc('Socle', 3.0, 3.0, 0.2, -0.3, 0, 0.05, P['pierre'], bev=0.03)
    zt = corps('Corps', 2.8, 2.8, -0.3, 0, 0.25, 2, 0.75, P, m='mur', fen=0.3, hf=0.5, pas=0.55)
    I.bloc('Corniche', 2.9, 2.9, 0.12, -0.3, 0, zt, P['pierre'], bev=0.025)
    B.toit_plat('TP', 2.8, 2.8, zt + 0.1, P, vert=True)
    I.cyl('Coupole', 0.7, 0.3, -0.3, 0, zt + 0.15, P['pierre'], seg=28)
    I.boule('Dome', 0.66, -0.3, 0, zt + 0.42, P['zinc'], sz=0.75, sub=3)
    I.bloc('Portique', 0.45, 1.6, 1.4, 1.3, 0, 0.25, P['pierre'], bev=0.03)
    for y in (-0.6, -0.2, 0.2, 0.6): I.cyl('Col%.1f' % y, 0.07, 1.25, 1.58, y, 0.25, P['cadre'], seg=12)
    I.prisme('Fronton', [(-0.9, 0), (0.9, 0), (0, 0.4)], 0.55, 'X', P['pierre'], x=1.35, y=0, z=1.65)
    I.porte('Porte', '+x', 1.1, 0, 0.25, 0.4, 0.75, P, auvent=False)
    for k in range(3): I.bloc('Marche%d' % k, 0.45 - k * 0.12, 1.7 - k * 0.14, 0.07, 1.75 - k * 0.06, 0, 0.05 + k * 0.07, P['pierre'], bev=0.015)
    for i, y in enumerate((-1.8, 1.8)): I.arbre('Arb%d' % i, 1.7, y, h=1.4, r=0.4)

def caserne(P, sol=False):
    plaque(4.3, 4.3, P)
    zt = corps('Corps', 2.0, 3.4, -1.0, 0.2, 0.05, 2, 0.8, P, m='brique', fen=0.3, hf=0.42, pas=0.6)
    I.bloc('Corn', 2.1, 3.5, 0.1, -1.0, 0.2, zt, P['pierre'], bev=0.02)
    B.toit_plat('TP', 2.0, 3.4, zt + 0.08, P, vert=False)
    # les portes de garage rouges, sur la façade +x
    for i, y in enumerate((-0.8, 0.2, 1.2)):
        I.bloc('Garage%d' % i, 0.06, 0.8, 0.9, 0.02, y, 0.05, P['garage'], bev=0.01)
        for k in range(4): I.bloc('GL%d%d' % (i, k), 0.07, 0.8, 0.02, 0.03, y, 0.2 + k * 0.2, P['volet_f'], bev=0)
    I.bloc('Tour', 0.7, 0.7, 2.8, -1.6, -1.25, 0.05, P['brique'], bev=0.03)
    for k in range(3): I.fenetre('TF%d' % k, '+x', -1.25, -1.25, 0.6 + k * 0.7, 0.2, 0.36, P, volets=False)
    B.toit_plat('TT', 0.7, 0.7, 2.85, P, vert=False, ox=-1.6, oy=-1.25)
    I.bloc('Enseigne', 0.05, 1.8, 0.2, 0.05, 0.2, 1.1, P['enseigne'], bev=0.01)
    # un camion de pompiers devant
    cx, cy = 1.0, -0.8
    I.bloc('Cam', 1.1, 0.45, 0.35, cx, cy, 0.12, P['garage'], bev=0.04)
    I.bloc('CamC', 0.35, 0.44, 0.22, cx + 0.38, cy, 0.47, P['garage'], bev=0.04)
    I.bloc('CamV', 0.04, 0.36, 0.14, cx + 0.56, cy, 0.52, P['vitre'], bev=0)
    I.bloc('Echelle', 0.75, 0.16, 0.05, cx - 0.1, cy, 0.5, P['alu'], bev=0.005)
    for x in (-0.35, 0.35):
        for s in (1, -1): I.cyl('Roue%.1f%d' % (x, s), 0.1, 0.08, cx + x, cy + s * 0.2, 0.1, P['metal'], seg=14, axis='Y')
    I.bloc('Gyro', 0.06, 0.2, 0.05, cx + 0.38, cy, 0.69, P['gyro'], bev=0.01)
    drapeau('Mat', 1.9, 1.9, P)

def commissariat(P, sol=False):
    plaque(4.3, 4.3, P)
    zt = corps('Corps', 2.4, 3.2, -0.8, 0.2, 0.05, 2, 0.8, P, fen=0.3, hf=0.44, pas=0.55, volets=True)
    I.toit('Toit', -0.8, 0.2, zt, 2.4, 3.2, 0.72, P['toit'], P['toit2'], P['mur'], faite='Y', debord=0.14, rangs=7, tuile=0.22)
    for x, y in ((-0.6, -0.6), (-0.6, 1.0)): lucarne('Luc%.1f' % y, '+x', x + 0.62, y, zt + 0.05, P)
    I.porte('Porte', '+x', 0.4, 0.2, 0.05, 0.42, 0.7, P)
    I.bloc('Enseigne', 0.05, 1.4, 0.18, 0.43, 0.2, 0.86, P['enseigne'], bev=0.01)
    I.bloc('Parking', 1.4, 1.6, 0.02, 1.2, -1.1, 0.05, P['bitume'], bev=0.005)
    for k in range(3): I.bloc('Lig%d' % k, 1.2, 0.03, 0.005, 1.2, -1.75 + k * 0.6, 0.075, P['cadre'], bev=0)
    for i, y in enumerate((-1.45, -0.85)):
        cx = 1.25
        I.bloc('Voit%d' % i, 0.72, 0.34, 0.2, cx, y, 0.1, P['voiture'], bev=0.05)
        I.bloc('VoitH%d' % i, 0.4, 0.3, 0.14, cx - 0.04, y, 0.3, P['voiture'], bev=0.04)
        I.bloc('VoitV%d' % i, 0.42, 0.31, 0.1, cx - 0.04, y, 0.32, P['vitre'], bev=0.03)
        I.bloc('Gyro%d' % i, 0.06, 0.16, 0.04, cx - 0.04, y, 0.44, P['gyro'], bev=0.01)
        for x in (-0.22, 0.22):
            for s in (1, -1): I.cyl('R%d%.1f%d' % (i, x, s), 0.075, 0.06, cx + x, y + s * 0.15, 0.07, P['metal'], seg=12, axis='Y')
    drapeau('Mat', 1.9, 1.9, P)
    for i, y in enumerate((1.2, 1.9)): B.buisson('Bu%d' % i, 0.6, y, r=0.15)

def banque(n_et, larg):
    def f(P, sol=False):
        S = larg
        plaque(S + 0.3, S + 0.3, P)
        I.bloc('Socle', S - 0.6, S - 0.6, 0.25, -0.2, 0, 0.05, P['pierre'], bev=0.04)
        zt = corps('Corps', S - 0.8, S - 0.8, -0.2, 0, 0.3, n_et, 0.8, P, m='mur', fen=0.28, hf=0.5, pas=0.55)
        I.bloc('Corniche', S - 0.68, S - 0.68, 0.14, -0.2, 0, zt, P['pierre'], bev=0.03)
        B.toit_plat('TP', S - 0.8, S - 0.8, zt + 0.12, P, vert=False)
        L = min(2.2, S - 1.2); cx = -0.2 + (S - 0.8) / 2
        nc = 6 if L > 1.8 else 4
        for k in range(nc):
            y = -L / 2 + 0.15 + k * (L - 0.3) / (nc - 1)
            I.cyl('Col%d' % k, 0.075, 1.45, cx + 0.45, y, 0.3, P['cadre'], seg=14)
        I.bloc('Entab', 0.6, L + 0.2, 0.22, cx + 0.3, 0, 1.75, P['pierre'], bev=0.02)
        I.prisme('Fronton', [(-(L + 0.2) / 2, 0), ((L + 0.2) / 2, 0), (0, 0.45)], 0.6, 'X', P['pierre'], x=cx + 0.3, y=0, z=1.97)
        I.porte('Porte', '+x', cx, 0, 0.3, 0.46, 0.85, P, auvent=False)
        for k in range(3): I.bloc('Marche%d' % k, 0.5 - k * 0.12, L + 0.3 - k * 0.12, 0.09, cx + 0.62 - k * 0.06, 0, 0.05 + k * 0.09, P['pierre'], bev=0.015)
        for i, y in enumerate((-S / 2 + 0.2, S / 2 - 0.2)): I.arbre('Arb%d' % i, S / 2 - 0.2, y, h=1.4, r=0.38)
    return f

def supermarche(P, sol=False):
    plaque(4.3, 4.3, P, 'bitume')
    for k in range(6): I.bloc('Lig%d' % k, 0.03, 0.7, 0.005, 0.6 + k * 0.28, -1.5, 0.055, P['cadre'], bev=0)
    I.bloc('Corps', 2.4, 3.8, 1.0, -0.8, 0.1, 0.05, P['mur'], bev=0.03)
    I.bloc('Bande', 2.44, 3.84, 0.22, -0.8, 0.1, 0.85, P['enseigne'], bev=0.02)
    B.toit_plat('TP', 2.4, 3.8, 1.05, P, vert=False)
    for i in range(3): B.panneaux('Pan%d' % i, -1.0, -1.0 + i * 1.0, 1.1, 3, 2, P, pas=0.4)
    I.fenetre('Vitre', '+x', 0.4, 0.5, 0.1, 1.6, 0.6, P, volets=False, croisillon=False)
    I.porte('Porte', '+x', 0.42, -0.6, 0.05, 0.6, 0.62, P, auvent=False)
    I.bloc('Auvent', 0.5, 3.0, 0.05, 0.62, 0.1, 0.8, P['enseigne'], bev=0.012)
    for k in range(4):
        I.bloc('Cad%d' % k, 0.3, 0.18, 0.16, 0.9 + (k % 2) * 0.35, 0.9 + (k // 2) * 0.3, 0.12, P['alu'], bev=0.01)
    for i, (x, y) in enumerate(((1.8, 1.8), (1.8, -0.2), (-1.9, -1.9))): I.arbre('Arb%d' % i, x, y, h=1.3, r=0.38)
    for i, y in enumerate((-1.9, -1.2)):
        cx = 1.5
        I.bloc('Voit%d' % i, 0.34, 0.7, 0.2, 0.75 + i * 0.6, -1.5, 0.1, P['voiture' if i else 'garage'], bev=0.05)
        I.bloc('VoitH%d' % i, 0.3, 0.38, 0.14, 0.75 + i * 0.6, -1.52, 0.3, P['vitre'], bev=0.04)

def halle(P, sol=False):
    plaque(4.3, 4.3, P)
    for x in (-1.6, -0.55, 0.55, 1.6):
        for y in (-1.6, 0, 1.6): I.cyl('Pil%.1f%.1f' % (x, y), 0.07, 1.3, x, y, 0.05, P['metal'], seg=10)
    I.toit('Toit', 0, 0, 1.35, 3.5, 3.6, 0.9, P['toit'], P['toit2'], P['bois'], faite='Y', debord=0.25, rangs=9, tuile=0.25)
    for i, (x, y) in enumerate(((-1.0, -1.0), (0.2, -1.0), (-1.0, 0.8), (0.2, 0.8), (1.2, -0.1))):
        I.bloc('Etal%d' % i, 0.8, 0.5, 0.35, x, y, 0.05, P['bois'], bev=0.015)
        B.store('Sto%d' % i, '+x', x + 0.25, y, 0.75, 0.5, P, m=P['volet'] if i % 2 else P['enseigne'], prof=0.25)
        for k in range(6): I.boule('Fr%d%d' % (i, k), 0.04, x - 0.3 + k * 0.12, y + random.uniform(-0.1, 0.1), 0.43, _fruits()[(i + k) % 4], sub=1)

def grand_magasin(couleur):
    def f(P, sol=False):
        plaque(4.3, 4.3, P)
        zt = corps('Corps', 2.8, 3.4, -0.5, 0, 0.05, 2, 0.85, P, m='mur', fen=0.36, hf=0.46, pas=0.6, faces=('-x', '+y', '-y'))
        I.fenetre('Vit', '+x', 0.9, -0.5, 0.15, 1.4, 0.62, P, volets=False, croisillon=False)
        I.fenetre('Vit2', '+x', 0.9, 1.05, 0.15, 0.8, 0.62, P, volets=False, croisillon=False)
        I.porte('Porte', '+x', 0.92, 0.45, 0.05, 0.42, 0.66, P, auvent=False)
        I.fenetre('VitH', '+x', 0.9, 0, 1.0, 2.6, 0.5, P, volets=False, croisillon=False)
        I.bloc('Enseigne', 0.08, 2.6, 0.26, 0.96, 0, 0.78, P['enseigne'], bev=0.015)
        B.store('Store', '+x', 0.92, 0, 0.74, 3.0, P, m=P['volet'], prof=0.35)
        B.toit_plat('TP', 2.8, 3.4, zt, P, vert=True)
        for i, y in enumerate((-1.9, 1.9)): I.arbre('Arb%d' % i, 1.7, y, h=1.3, r=0.38)
        for i, y in enumerate((-1.0, 0.0, 1.0)): B.buisson('Bu%d' % i, 1.6, y, r=0.14)
    return f

CIV = dict(mur='F2E8D4', toit='5A6478', volet='4F8FBF', porte='3F5A6A', enseigne='3F6A8A', or_='D9B04A', drap_b='2F5AA8', drap_r='D8403A',
           cour='D8CCB2', marelle1='E8C24A', marelle2='D8603A', brique='B8654A', garage='C8302A', gyro='3A7AE8', bitume='6E7076', voiture='2F4A78',
           **{'or': 'D9B04A'})
def cpal(**kw):
    d = dict(CIV); d.update(kw); return d

TYPES = [
    ('shop', boutique(), [shop_pal(volet='3F8A56', enseigne='3F8A56', devanture='2F6A44'), shop_pal(volet='C24A3E', enseigne='A83A32', devanture='8A2E28', toit='5A6478'),
                          shop_pal(volet='E0A63A', enseigne='C8862A', devanture='8A5C36', toit='A8553A')], 4, 4),
    ('boulangerie', boutique(p_boulangerie), [shop_pal(volet='D8A441', enseigne='8A5C36', devanture='6E4E36')], 4, 4),
    ('cafe', boutique(p_cafe), [shop_pal(volet='C24A3E', enseigne='2F2F33', devanture='8A2E28')], 4, 4),
    ('pharmacie', boutique(p_pharmacie), [shop_pal(volet='3FA05A', enseigne='2F7A44', devanture='E8EEEA', base='F2F2EE')], 4, 4),
    ('boucherie', boutique(p_boucherie), [shop_pal(volet='C8302A', enseigne='8A1E1E', devanture='8A1E1E')], 4, 4),
    ('poissonnerie', boutique(p_poisson), [shop_pal(volet='3A72B8', enseigne='2A4E8A', devanture='2A4E8A')], 4, 4),
    ('librairie', boutique(p_livres), [shop_pal(volet='2F5A44', enseigne='2F5A44', devanture='243E30')], 4, 4),
    ('fleuriste', boutique(p_fleuriste), [shop_pal(volet='E07A9A', enseigne='B04A6E', devanture='B04A6E', mur='F6E2E4')], 4, 4),
    ('primeur', boutique(None), [shop_pal(volet='5E9A3A', enseigne='3F7A2A', devanture='3F6A2A')], 4, 4),
    ('ressourcerie', boutique(p_ressourcerie), [shop_pal(volet='7A9A4A', enseigne='6E4E36', devanture='6E4E36', toit='8A6A4A')], 4, 4),
    ('mairie', mairie, [cpal(mur='F2E6CC', mur2='EADCC0', toit='5A6478')], 4, 3),
    ('mairie_bois', mairie_bois, [cpal(bois='B07A4A', boisF='7A5236', toit='A8553A')], 4, 3),
    ('mairie_brique', mairie_brique, [cpal(toit='4E5868')], 4, 3),
    ('ecole', ecole, [cpal(mur='F2E2C4', toit='C86A40', enseigne='3F6A8A')], 4, 3),
    ('biblio', biblio, [cpal(mur='F0E8D8', zinc='7EA49A')], 2, 3),
    ('caserne', caserne, [cpal(volet_f='9A2420')], 2, 3),
    ('commissariat', commissariat, [cpal(mur='E8EEF2', toit='4E5868', enseigne='2F4A78')], 2, 3),
    ('banque_dep', banque(2, 4.0), [cpal(mur='EEE6D6')], 2, 3),
    ('banque_reg', banque(3, 6.0), [cpal(mur='ECE2CC')], 2, 3),
    ('banque_nat', banque(4, 6.4), [cpal(mur='F2ECE0')], 2, 3),
    ('supermarche', supermarche, [cpal(mur='E8E4DC', enseigne='D8403A')], 2, 3),
    ('market', halle, [cpal(toit='C86A40', bois='9A6A40', metal='4E5A4A', enseigne='E0A63A', volet='3F8A56')], 2, 3),
    ('vetements', grand_magasin('A83A6A'), [cpal(mur='F2E8E0', enseigne='A83A6A', volet='A83A6A')], 2, 3),
    ('jeuxvideo', grand_magasin('3A3A8A'), [cpal(mur='E4E6EE', enseigne='4A3AA8', volet='4A3AA8')], 2, 3),
]

def etapes(quoi=''):
    Q = [q for q in quoi.split(',') if q]
    out = []
    for cle, f, pals, nv, k in TYPES:
        if Q and cle not in Q: continue
        def e(cle=cle, f=f, pals=pals, nv=nv, k=k):
            I.scene(); random.seed(5)
            K.debut('COL_' + cle)
            P = B.Pal(cle, B.couleurs_derivees(pals[0]))
            if cle == 'primeur': p_etal(_fruits())(P, 1.6, 1.8)
            f(P)
            return B.rendre(cle, P, pals, n_vues=nv, k=k, dossier=OUTD)
        out.append(e)
    return out
