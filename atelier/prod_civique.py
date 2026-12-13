# prod_civique.py — grands bâtiments publics (3×3, 4×4) et monuments, dans la DA illustrée
import bpy, math, random, os
from mathutils import Vector
import ne_atelier as A, ne_kit as K, ne_illustre as I, ne_bati as B
from prod_logements import tronc_pyramide, lucarne
from prod_commerces import corps, plaque, drapeau, toit_croupe, cpal

OUTD = os.path.join(os.path.dirname(A.OUT), 'illustre')

def college(P, n=2, S=6.6):
    plaque(S, S, P)
    I.bloc('Cour', S * 0.4, S * 0.55, 0.02, S * 0.22, -S * 0.12, 0.05, P['cour'], bev=0.01)
    zt = corps('Aile1', 1.8, S * 0.82, -S / 2 + 1.2, 0.0, 0.05, n, 0.8, P, fen=0.34, hf=0.44, pas=0.55)
    I.toit('T1', -S / 2 + 1.2, 0, zt, 1.8, S * 0.82, 0.7, P['toit'], P['toit2'], P['mur'], faite='Y', debord=0.14, rangs=6, tuile=0.25)
    zt2 = corps('Aile2', S * 0.55, 1.6, 0.2, S / 2 - 1.1, 0.05, n, 0.8, P, fen=0.34, hf=0.44, pas=0.55)
    I.toit('T2', 0.2, S / 2 - 1.1, zt2, S * 0.55, 1.6, 0.65, P['toit'], P['toit2'], P['mur'], faite='X', debord=0.14, rangs=6, tuile=0.25)
    I.bloc('Entree', 0.6, 1.4, n * 0.8 + 0.3, -S / 2 + 2.3, -0.6, 0.05, P['mur2'], bev=0.03)
    I.porte('Porte', '+x', -S / 2 + 2.6, -0.6, 0.05, 0.5, 0.78, P, auvent=False)
    I.bloc('Ens', 0.06, 1.2, 0.22, -S / 2 + 2.63, -0.6, 0.95, P['enseigne'], bev=0.01)
    I.cyl('Horl', 0.22, 0.05, -S / 2 + 2.62, -0.6, n * 0.8 - 0.1, P['cadre'], seg=24, axis='X')
    I.bloc('Preau', 1.4, 2.0, 0.06, S * 0.3, -S * 0.32, 0.85, P['toit'], bev=0.015)
    for x in (-0.6, 0.6):
        for y in (-0.9, 0.9): I.cyl('PP%.1f%.1f' % (x, y), 0.04, 0.8, S * 0.3 + x, -S * 0.32 + y, 0.05, P['metal'], seg=8)
    for i, (x, y) in enumerate(((S * 0.38, S * 0.05), (S * 0.08, -S * 0.42), (S * 0.42, -S * 0.42), (-S * 0.42, -S * 0.44))): I.arbre('Arb%d' % i, x, y, h=1.6, r=0.48)
    drapeau('Mat', S / 2 - 0.3, -S / 2 + 0.3, P)
    I.bloc('Terrain', 1.8, 1.2, 0.02, S * 0.22, S * 0.05, 0.06, P['sport'], bev=0.005)
    for k in range(2): I.bloc('TL%d' % k, 1.8 - k * 0.1, 0.03, 0.005, S * 0.22, S * 0.05 + (k - 0.5) * 1.1, 0.085, P['cadre'], bev=0)

def lycee(P): college(P, n=3, S=6.6)

def universite(P):
    S = 8.8
    plaque(S, S, P, 'gazon')
    I.bloc('Allee', 1.0, S, 0.02, 1.2, 0, 0.05, P['dalle'], bev=0.01); I.bloc('Allee2', S * 0.6, 1.0, 0.02, 2.5, 0, 0.05, P['dalle'], bev=0.01)
    zt = corps('Corps', 3.0, 6.4, -2.2, 0, 0.05, 3, 0.85, P, m='mur', fen=0.32, hf=0.5, pas=0.55)
    I.bloc('Corn', 3.1, 6.5, 0.12, -2.2, 0, zt, P['pierre'], bev=0.025)
    toit_croupe('Toit', 3.0, 6.4, zt + 0.1, 1.1, P, x=-2.2)
    I.cyl('Tambour', 0.9, 0.6, -2.2, 0, zt + 0.9, P['pierre'], seg=28)
    I.boule('Dome', 0.86, -2.2, 0, zt + 1.5, P['zinc'], sz=0.8, sub=3)
    I.cyl('Lant', 0.15, 0.4, -2.2, 0, zt + 2.15, P['pierre'], seg=10)
    I.bloc('Portique', 0.6, 2.6, 2.4, -0.4, 0, 0.05, P['pierre'], bev=0.03)
    for k in range(6): I.cyl('Col%d' % k, 0.09, 2.2, -0.12, -1.1 + k * 0.44, 0.1, P['cadre'], seg=14)
    I.prisme('Fronton', [(-1.4, 0), (1.4, 0), (0, 0.6)], 0.7, 'X', P['pierre'], x=-0.3, y=0, z=2.45)
    for k in range(4): I.bloc('Marche%d' % k, 0.6 - k * 0.1, 3.0 - k * 0.15, 0.08, 0.2 - k * 0.07, 0, 0.05 + k * 0.08, P['pierre'], bev=0.015)
    for i, y in enumerate((-2.9, 2.9)):
        zt2 = corps('Pav%d' % i, 2.4, 1.6, 2.3, y, 0.05, 2, 0.85, P, fen=0.32, hf=0.5, pas=0.55)
        B.toit_plat('TP%d' % i, 2.4, 1.6, zt2, P, vert=True, ox=2.3, oy=y)
    for i, (x, y) in enumerate(((3.6, -1.2), (3.6, 1.2), (0.6, -3.7), (0.6, 3.7), (-3.9, -3.9), (-3.9, 3.9))): I.arbre('Arb%d' % i, x, y, h=1.7, r=0.5)
    drapeau('Mat', 4.0, 0.0, P, h=2.0)

def hopital(P):
    S = 8.8
    plaque(S, S, P)
    zt = corps('Tour', 3.4, 4.4, -1.6, 0.6, 0.05, 6, 0.7, P, m='mur', fen=0.5, hf=0.38, pas=0.62)
    for e in range(6):
        for f, c, L, axe in B.faces_rect(3.4, 4.4):
            nx, ny = I.FACES[f]
            I.bloc('Band%d%s' % (e, f), 0.05 if nx else L, L if nx else 0.05, 0.08, -1.6 + c[0] + nx * 0.03, 0.6 + c[1] + ny * 0.03, 0.05 + e * 0.7 + 0.1, P['bande'], bev=0)
    B.toit_plat('TP', 3.4, 4.4, zt, P, vert=False, ox=-1.6, oy=0.6)
    I.cyl('Heli', 1.0, 0.06, -1.6, 0.6, zt + 0.06, P['grisC'], seg=32)
    I.bloc('HH1', 0.1, 0.6, 0.01, -1.85, 0.6, zt + 0.13, P['cadre'], bev=0); I.bloc('HH2', 0.1, 0.6, 0.01, -1.35, 0.6, zt + 0.13, P['cadre'], bev=0); I.bloc('HH3', 0.5, 0.1, 0.01, -1.6, 0.6, zt + 0.13, P['cadre'], bev=0)
    I.bloc('CroixV', 0.08, 0.2, 0.7, 0.13, 1.8, zt - 1.0, P['croix'], bev=0.01); I.bloc('CroixH', 0.08, 0.7, 0.2, 0.13, 1.8, zt - 0.75, P['croix'], bev=0.01)
    zt2 = corps('Socle', 3.0, 2.4, 1.6, -1.8, 0.05, 2, 0.75, P, m='mur', fen=0.5, hf=0.4, pas=0.65)
    B.toit_plat('TS', 3.0, 2.4, zt2, P, vert=True, ox=1.6, oy=-1.8)
    I.bloc('Auvent', 1.6, 1.4, 0.08, 3.4, -1.0, 0.85, P['cadre'], bev=0.02)
    for y in (-1.6, -0.4): I.cyl('AP%.1f' % y, 0.05, 0.8, 4.0, y, 0.05, P['metal'], seg=8)
    I.porte('Porte', '+x', 3.1, -1.0, 0.05, 0.6, 0.7, P, auvent=False)
    cx, cy = 3.6, 0.6
    I.bloc('Amb', 0.9, 0.42, 0.45, cx, cy, 0.12, P['cadre'], bev=0.05); I.bloc('AmbB', 0.92, 0.44, 0.08, cx, cy, 0.3, P['croix'], bev=0.01)
    for x in (-0.28, 0.28):
        for s in (1, -1): I.cyl('R%.1f%d' % (x, s), 0.09, 0.07, cx + x, cy + s * 0.19, 0.1, P['metal'], seg=12, axis='Y')
    for i, (x, y) in enumerate(((3.8, 3.6), (1.8, 3.8), (-3.8, -3.8), (-0.3, -3.9), (3.9, -3.8))): I.arbre('Arb%d' % i, x, y, h=1.6, r=0.46)

def labo(P):
    S = 6.6
    plaque(S, S, P)
    zt = corps('Corps', 4.2, 3.0, -0.6, 0.6, 0.05, 2, 0.85, P, m='mur', fen=0.7, hf=0.4, pas=0.9)
    B.toit_plat('TP', 4.2, 3.0, zt, P, vert=False, ox=-0.6, oy=0.6)
    zt2 = corps('Etage', 2.6, 2.0, -1.0, 0.9, zt + 0.06, 1, 0.8, P, m='mur2', fen=0.7, hf=0.42, pas=0.9)
    B.toit_plat('TP2', 2.6, 2.0, zt2, P, vert=True, ox=-1.0, oy=0.9)
    I.cyl('Radome', 0.5, 0.3, 0.7, 0.4, zt, P['cadre'], seg=24); I.boule('Rad', 0.5, 0.7, 0.4, zt + 0.3, P['cadre'], sub=3)
    for k in range(3): I.cyl('Chem%d' % k, 0.12, 0.6, -1.6 + k * 0.4, -0.5, zt, P['grisC'], seg=12)
    I.porte('Porte', '+x', 1.5, 0.0, 0.05, 0.6, 0.7, P, auvent=False)
    I.bloc('Serre', 1.6, 1.4, 0.8, 1.8, -2.0, 0.05, P['vitre'], bev=0.02)
    for k in range(5): I.bloc('SA%d' % k, 1.62, 0.03, 0.82, 1.8, -2.65 + k * 0.32, 0.05, P['alu'], bev=0)
    for i, (x, y) in enumerate(((2.9, 2.6), (-2.9, -2.6), (2.8, 0.5))): I.arbre('Arb%d' % i, x, y, h=1.5, r=0.44)

def depot(P):
    S = 4.4
    plaque(S, S, P, 'bitume')
    I.bloc('Hangar', 2.4, 3.6, 1.2, -0.8, 0, 0.05, P['bardage'], bev=0.03)
    for k in range(3): I.bloc('Porte%d' % k, 0.05, 0.9, 1.0, 0.42, -1.2 + k * 1.2, 0.05, P['porte'], bev=0.01)
    I.toit('Toit', -0.8, 0, 1.25, 2.4, 3.6, 0.5, P['toit'], P['toit2'], P['bardage'], faite='Y', debord=0.12, rangs=6, tuile=0.3)
    cx, cy = 1.3, -0.8
    I.bloc('Bus', 0.5, 1.6, 0.55, cx, cy, 0.12, P['bus'], bev=0.08)
    I.bloc('BusV', 0.52, 1.4, 0.18, cx, cy, 0.42, P['vitre'], bev=0.03)
    for y in (-0.55, 0.55):
        for s in (1, -1): I.cyl('R%.1f%d' % (y, s), 0.1, 0.07, cx + s * 0.22, cy + y, 0.1, P['metal'], seg=12, axis='X')
    I.arbre('Arb', 1.7, 1.6, h=1.4, r=0.4)

# ----------------------------------------------------------------- monuments
def tour_eiffel(P):
    import prod_arbres as PA
    m = P['fer']
    H = 9.0
    for sx in (1, -1):
        for sy in (1, -1):
            pts = [Vector((sx * 1.6, sy * 1.6, 0)), Vector((sx * 0.9, sy * 0.9, 2.2)), Vector((sx * 0.45, sy * 0.45, 4.6)), Vector((sx * 0.12, sy * 0.12, 8.2))]
            for k in range(3): PA.branche('Pil%d%d%d' % (sx, sy, k), pts[k], pts[k + 1], 0.16 - k * 0.04, 0.12 - k * 0.035, m)
    I.bloc('P1', 2.2, 2.2, 0.25, 0, 0, 2.15, m, bev=0.03); I.bloc('P2', 1.1, 1.1, 0.2, 0, 0, 4.5, m, bev=0.02)
    for s in (1, -1):
        for k in range(16):
            a = math.pi * k / 15
            I.bloc('Arc%d%d' % (s, k), 0.05, 0.12, 0.05, s * 1.25, -1.1 * math.cos(a), 0.9 + 0.6 * math.sin(a), m, bev=0)
    I.cyl('Fleche', 0.06, 1.2, 0, 0, 8.2, m, seg=8, r2=0.02)
    I.bloc('Sommet', 0.3, 0.3, 0.3, 0, 0, 8.1, m, bev=0.02)
    plaque(4.4, 4.4, P, 'gazon')

def statue_liberte(P):
    plaque(4.4, 4.4, P, 'dalle')
    I.bloc('Socle', 2.0, 2.0, 0.6, 0, 0, 0.05, P['pierre'], bev=0.05)
    I.bloc('Pied', 1.2, 1.2, 2.0, 0, 0, 0.65, P['pierre'], bev=0.04)
    I.bloc('Corn', 1.4, 1.4, 0.15, 0, 0, 2.65, P['pierre'], bev=0.03)
    m = P['cuivre']
    I.cyl('Robe', 0.45, 2.0, 0, 0, 2.8, m, seg=18, r2=0.28)
    I.boule('Buste', 0.3, 0, 0, 4.85, m, sz=1.3, sub=2)
    I.boule('Tete', 0.2, 0, 0, 5.35, m, sub=2)
    for k in range(7):
        a = k * math.pi / 6 - math.pi / 2; I.cyl('Ray%d' % k, 0.03, 0.25, 0, math.cos(a) * 0.18, 5.45 + math.sin(a) * 0.05, m, seg=6, r2=0.005)
    I.bloc('Bras', 0.12, 0.12, 0.9, 0.12, -0.25, 5.0, m, bev=0.04)
    I.cyl('Torche', 0.08, 0.2, 0.12, -0.25, 5.9, m, seg=10, r2=0.12)
    I.boule('Flamme', 0.1, 0.12, -0.25, 6.15, P['or'], sz=1.4, sub=2)
    I.bloc('Tablette', 0.08, 0.3, 0.4, 0.3, 0.25, 4.4, m, bev=0.02)

def big_ben(P):
    plaque(4.4, 4.4, P, 'dalle')
    I.bloc('Base', 1.6, 1.6, 4.6, 0, 0, 0.05, P['pierre'], bev=0.03)
    for f, c, L, axe in B.faces_rect(1.6, 1.6):
        for z in (0.6, 1.6, 2.6, 3.6): B.rangee('F%s%.1f' % (f, z), f, c, L, axe, 2, z, 0.22, 0.55, P, volets=False)
    I.bloc('Horl', 1.9, 1.9, 1.4, 0, 0, 4.65, P['pierre'], bev=0.04)
    for f, c, L, axe in B.faces_rect(1.9, 1.9):
        nx, ny = I.FACES[f]
        I.cyl('Cad%s' % f, 0.62, 0.05, c[0] + nx * 0.01, c[1] + ny * 0.01, 5.35, P['cadre'], seg=28, axis='X' if nx else 'Y')
        I.cyl('CadO%s' % f, 0.68, 0.04, c[0], c[1], 5.35, P['or'], seg=28, axis='X' if nx else 'Y')
    I.bloc('Beff', 1.5, 1.5, 0.9, 0, 0, 6.05, P['pierre'], bev=0.03)
    tronc_pyramide('Fl', 1.6, 1.6, 0.06, 0.06, 2.2, 6.95, P['ardoise'])
    I.cyl('Pt', 0.04, 0.6, 0, 0, 9.1, P['or'], seg=8)

def tour_bureaux(P):
    plaque(2.3, 2.3, P, 'dalle')
    zt = corps('Tour', 1.8, 1.8, 0, 0, 0.05, 10, 0.55, P, m='verre', fen=0.36, hf=0.36, pas=0.45)
    B.toit_plat('TP', 1.8, 1.8, zt, P, vert=False)
    I.bloc('Tech', 0.8, 0.8, 0.4, -0.2, 0.2, zt + 0.05, P['grisC'], bev=0.02)

def tour_carree(P):
    plaque(2.3, 2.3, P, 'dalle')
    zt = corps('Tour', 1.7, 1.7, 0, 0, 0.05, 8, 0.6, P, m='mur', fen=0.28, hf=0.38, pas=0.42)
    for e in range(1, 8): I.bloc('Bal%d' % e, 1.8, 1.8, 0.05, 0, 0, 0.05 + e * 0.6, P['cadre'], bev=0.01)
    B.toit_plat('TP', 1.7, 1.7, zt, P, vert=True)

def tour_ronde(P):
    plaque(2.3, 2.3, P, 'dalle')
    I.cyl('Tour', 0.95, 5.2, 0, 0, 0.05, P['mur'], seg=32)
    for e in range(9):
        z = 0.4 + e * 0.55
        I.cyl('Band%d' % e, 0.97, 0.2, 0, 0, z, P['verre'], seg=32)
    I.cyl('Toit', 1.0, 0.1, 0, 0, 5.25, P['cadre'], seg=32)
    I.boule('Jardin', 0.7, 0, 0, 5.3, P['gazon'], sz=0.3, sub=3)

def pagode(P):
    plaque(4.4, 4.4, P, 'gravier')
    I.bloc('Socle', 2.6, 2.6, 0.35, 0, 0, 0.05, P['pierre'], bev=0.04)
    z = 0.4
    for k in range(5):
        L = 2.0 - k * 0.3
        I.bloc('Et%d' % k, L, L, 0.7, 0, 0, z, P['rouge'], bev=0.03)
        tronc_pyramide('T%d' % k, L + 0.9, L + 0.9, L * 0.55, L * 0.55, 0.35, z + 0.7, P['tuileV'])
        z += 1.05
    I.cyl('Fleche', 0.06, 1.0, 0, 0, z, P['or'], seg=10)
    for i, (x, y) in enumerate(((1.8, -1.8), (-1.8, 1.8))): I.arbre('Arb%d' % i, x, y, h=1.3, r=0.4, tons=['5A3A5A', '9A4A6A', 'E07A9A', 'F6C8D8'])

def cite_interdite(P):
    plaque(6.6, 6.6, P, 'dalle')
    I.bloc('Terrasse', 5.6, 4.0, 0.6, -0.3, 0, 0.05, P['marbre'], bev=0.05)
    for k in range(4): I.bloc('Esc%d' % k, 0.6 - k * 0.12, 1.6, 0.15, 2.65 - k * 0.12 + 0.3, 0, 0.05 + k * 0.15, P['marbre'], bev=0.02)
    I.bloc('Salle', 4.4, 2.8, 1.3, -0.3, 0, 0.65, P['rouge'], bev=0.03)
    for k in range(9): I.cyl('Col%d' % k, 0.08, 1.3, 1.95, -1.25 + k * 0.31, 0.65, P['rouge'], seg=10)
    tronc_pyramide('Toit1', 5.4, 3.8, 3.6, 0.5, 0.9, 1.95, P['tuileJ'], x=-0.3)
    tronc_pyramide('Toit2', 4.2, 2.3, 3.0, 0.3, 0.6, 2.6, P['tuileJ'], x=-0.3)
    for i, (x, y) in enumerate(((2.9, -2.9), (2.9, 2.9))): I.arbre('Arb%d' % i, x, y, h=1.4, r=0.42)

def parthenon(P):
    plaque(6.6, 6.6, P, 'gravier')
    for k in range(3): I.bloc('Crep%d' % k, 5.0 - k * 0.2, 3.2 - k * 0.2, 0.18, 0, 0, 0.05 + k * 0.18, P['marbre'], bev=0.02)
    z = 0.59
    for x in [-2.2 + i * 0.49 for i in range(10)]:
        for y in (-1.25, 1.25): I.cyl('C%.2f%.1f' % (x, y), 0.14, 2.0, x, y, z, P['marbre'], seg=14, r2=0.12)
    for y in [-1.25 + i * 0.5 for i in range(1, 5)]:
        for x in (-2.2, 2.21): I.cyl('Cy%.2f%.1f' % (y, x), 0.14, 2.0, x, y, z, P['marbre'], seg=14, r2=0.12)
    I.bloc('Entab', 4.8, 2.9, 0.35, 0, 0, z + 2.0, P['marbre'], bev=0.02)
    I.prisme('Front', [(-1.55, 0), (1.55, 0), (0, 0.55)], 4.9, 'X', P['marbre'], x=0, y=0, z=z + 2.35)
    I.bloc('Naos', 3.6, 1.6, 2.0, 0, 0, z, P['marbreF'], bev=0.02)

def jardins_babylone(P):
    plaque(6.6, 6.6, P, 'sable')
    z = 0.05
    for k in range(4):
        L = 5.2 - k * 1.1
        I.bloc('Ter%d' % k, L, L, 0.8, 0, 0, z, P['brique'], bev=0.04)
        I.bloc('Jar%d' % k, L - 0.1, L - 0.1, 0.06, 0, 0, z + 0.8, P['gazon'], bev=0.02)
        for f, c, LL, axe in B.faces_rect(L, L):
            nx, ny = I.FACES[f]
            for j in range(int(L / 0.6)):
                t = -LL / 2 + 0.3 + j * 0.6
                I.boule('Ret%d%s%d' % (k, f, j), 0.16, c[0] + axe[0] * t + nx * 0.05, c[1] + axe[1] * t + ny * 0.05, z + 0.75, P['feuille'], sz=1.6, sub=2)
        if k < 3:
            for i in range(4):
                a = i * math.pi / 2 + 0.78
                I.arbre('A%d%d' % (k, i), math.cos(a) * (L / 2 - 0.35), math.sin(a) * (L / 2 - 0.35), h=0.9, r=0.26, sorte='feuillu')
        z += 0.86
    I.cyl('Fontaine', 0.3, 0.3, 0, 0, z, P['marbre'], seg=16)

def chateau(P):
    plaque(6.6, 6.6, P, 'gazon')
    I.bloc('Cour', 4.0, 4.0, 0.03, 0, 0, 0.05, P['gravier'], bev=0.01)
    for f, c, L, axe in B.faces_rect(4.0, 4.0):
        nx, ny = I.FACES[f]
        I.bloc('Mur%s' % f, 0.4 if nx else L, L if nx else 0.4, 1.6, c[0], c[1], 0.05, P['pierreC'], bev=0.03)
        for j in range(9):
            t = -L / 2 + 0.2 + j * (L - 0.4) / 8
            I.bloc('Cr%s%d' % (f, j), 0.42 if nx else 0.2, 0.2 if nx else 0.42, 0.22, c[0] + axe[0] * t, c[1] + axe[1] * t, 1.65, P['pierreC'], bev=0.015)
    for x in (-2.0, 2.0):
        for y in (-2.0, 2.0):
            I.cyl('Tour%.0f%.0f' % (x, y), 0.6, 2.4, x, y, 0.05, P['pierreC'], seg=20)
            I.cyl('TT%.0f%.0f' % (x, y), 0.7, 1.0, x, y, 2.45, P['ardoise'], seg=20, r2=0.03)
    I.bloc('Donjon', 1.6, 1.6, 3.0, -0.5, 0.5, 0.05, P['pierreC'], bev=0.03)
    tronc_pyramide('DT', 1.9, 1.9, 0.06, 0.06, 1.4, 3.05, P['ardoise'], x=-0.5, y=0.5)
    I.bloc('Porte', 0.1, 0.8, 1.0, 2.2, 0, 0.05, P['boisF'], bev=0.02)
    for k in range(3): B.rangee('DF%d' % k, '+x', (0.3, 0.5), 1.6, (0, 1), 2, 0.8 + k * 0.8, 0.2, 0.36, P, volets=False)
    I.cyl('Mat', 0.03, 1.2, -0.5, 0.5, 4.4, P['fonte'], seg=6); I.bloc('Fan', 0.02, 0.4, 0.26, -0.5, 0.7, 5.3, P['rouge'], bev=0)

C2 = cpal(cour='D8CCB2', sport='C8603A', bande='3F8AB8', croix='D8403A', bus='3F8A56', bardage='9AA4AE', fer='7A5A44', cuivre='6EA89A',
          ardoise='4E5868', rouge='B8302A', tuileV='3E7A5C', tuileJ='E2A63A', marbre='EEE8DC', marbreF='E0D8C8', sable='E2CDA0', gravier='D8CCB2',
          pierreC='C8BCA6', verre='7AA8C8', grisC='C4C8CC', fonte='3A4048')
TYPES = [('college', college, 3), ('lycee', lycee, 3), ('universite', universite, 3), ('hopital', hopital, 3), ('labo', labo, 3), ('depot', depot, 3),
         ('tour_eiffel', tour_eiffel, 3), ('statue_liberte', statue_liberte, 3), ('big_ben', big_ben, 3), ('tour_bureaux', tour_bureaux, 3),
         ('tour_carree', tour_carree, 3), ('tour_ronde', tour_ronde, 3), ('pagode', pagode, 3), ('cite_interdite', cite_interdite, 3),
         ('parthenon', parthenon, 3), ('jardins_babylone', jardins_babylone, 3), ('chateau', chateau, 3)]
VUES = {'tour_bureaux': 1, 'tour_carree': 1, 'tour_ronde': 1, 'chateau': 1}

def etapes(quoi='', ks=None):
    Q = [q for q in quoi.split(',') if q]
    out = []
    for cle, f, k in TYPES:
        if Q and cle not in Q: continue
        def e(cle=cle, f=f, k=k):
            I.scene(); random.seed(9); K.debut('COL_' + cle)
            P = B.Pal(cle, B.couleurs_derivees(C2)); f(P); bpy.context.view_layer.update()
            return I.rendre_vues(cle, n_vues=VUES.get(cle, 2), k=(ks or {}).get(cle, k), dossier=OUTD)
        out.append(e)
    return out
