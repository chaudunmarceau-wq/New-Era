# prod_decor.py — mobilier urbain, petites installations, fermes et embellissements, dans la DA illustrée
import bpy, math, random, os
from mathutils import Vector
import ne_atelier as A, ne_kit as K, ne_illustre as I, ne_bati as B
from prod_logements import tronc_pyramide

OUTD = os.path.join(os.path.dirname(A.OUT), 'illustre')
COUL = dict(mur='F2E8D4', toit='C86A40', volet='3F7A56', porte='3F5A6A', fonte='3A4048', vert='3F8A56', rouge='C8403A', jaune='E8B83A',
            bleu='3A72B8', eau='6CC4E0', terre='8A5A36', terreC='A8744A', paille='E2C26A', mais='E8C24A', blanc='F4F2EC', rose='F08AA8',
            orange='F0882E', violet='7A3A8A', gris='8C949C', grisC='C4C8CC', herbe='88B954', herbeF='6E9E44', lampe='FFE9A6',
            vache='F4F0E8', tache='3A3230', mouton='F2EEE4', cochon='F0B4A8', sapin='2E6A4A')

def P0(**kw):
    d = dict(COUL); d.update(kw); return d

def mat_lampe(P):
    m = P['lampe']; m['ne_nuit'] = 'FFE9A6'; return m

# ======================================================================= mobilier urbain
def lampadaire(P):
    I.cyl('Pied', 0.09, 0.14, 0, 0, 0, P['fonte'], seg=12, r2=0.06)
    I.cyl('Mat', 0.035, 1.9, 0, 0, 0.12, P['fonte'], seg=10, r2=0.028)
    I.cyl('Bague', 0.05, 0.05, 0, 0, 1.2, P['fonte'], seg=10)
    I.bloc('Crosse', 0.32, 0.04, 0.04, 0.14, 0, 1.98, P['fonte'], bev=0.01)
    I.cyl('Lant', 0.08, 0.16, 0.3, 0, 1.82, mat_lampe(P), seg=8, r2=0.1)
    tronc_pyramide('LantT', 0.24, 0.24, 0.03, 0.03, 0.1, 1.98, P['fonte'], x=0.3, y=0)

def lampadaire_led(P):
    I.cyl('Pied', 0.08, 0.1, 0, 0, 0, P['gris'], seg=12)
    I.cyl('Mat', 0.035, 2.2, 0, 0, 0.08, P['grisC'], seg=10, r2=0.025)
    I.bloc('Bras', 0.5, 0.06, 0.04, 0.22, 0, 2.24, P['grisC'], ry=-0.15, bev=0.012)
    I.bloc('Tete', 0.3, 0.14, 0.05, 0.45, 0, 2.2, P['grisC'], ry=-0.15, bev=0.02)
    I.bloc('Led', 0.24, 0.1, 0.02, 0.45, 0, 2.19, mat_lampe(P), ry=-0.15, bev=0.005)

def reverbere(P):
    I.cyl('Socle', 0.12, 0.3, 0, 0, 0, P['fonte'], seg=12, r2=0.07)
    I.cyl('Fut', 0.045, 2.1, 0, 0, 0.28, P['fonte'], seg=10, r2=0.032)
    for z in (0.7, 1.4): I.cyl('Bg%.1f' % z, 0.06, 0.05, 0, 0, z, P['fonte'], seg=10)
    I.cyl('Lant', 0.1, 0.24, 0, 0, 2.38, mat_lampe(P), seg=6, r2=0.13)
    tronc_pyramide('Chap', 0.3, 0.3, 0.04, 0.04, 0.14, 2.62, P['fonte'])
    I.boule('Bou', 0.035, 0, 0, 2.78, P['fonte'], sub=1)

def poteau(P):
    I.cyl('Pot', 0.05, 1.5, 0, 0, 0, P['bois'], seg=10, r2=0.04)
    I.bloc('Trav', 0.04, 0.6, 0.05, 0, 0, 1.4, P['bois'], bev=0.01)
    for y in (-0.25, 0.0, 0.25): I.cyl('Iso%.2f' % y, 0.022, 0.06, 0, y, 1.45, P['grisC'], seg=8)

def pylone(P):
    m = P['gris']
    import prod_arbres as PA
    for sx in (1, -1):
        for sy in (1, -1): PA.branche('Pied%d%d' % (sx, sy), Vector((sx * 0.55, sy * 0.55, 0)), Vector((sx * 0.12, sy * 0.12, 4.6)), 0.03, 0.025, m)
    for k in range(7):
        z0 = k * 0.62; z1 = z0 + 0.62
        w0 = 0.55 - z0 / 4.6 * 0.43; w1 = 0.55 - z1 / 4.6 * 0.43
        for a in range(4):
            ang = a * math.pi / 2; c, s = math.cos(ang), math.sin(ang)
            p0 = Vector((c * w0 - s * w0, s * w0 + c * w0, z0)); p1 = Vector((c * w1 + s * w1, s * w1 - c * w1, z1))
            PA.branche('X%d%d' % (k, a), p0, p1, 0.012, 0.012, m)
    for z, L in ((3.4, 1.6), (4.1, 1.2)):
        I.bloc('Bras%.1f' % z, 0.08, L * 2, 0.08, 0, 0, z, m, bev=0.01)
        for s in (1, -1): I.cyl('Iso%.1f%d' % (z, s), 0.03, 0.25, 0, s * L * 0.9, z - 0.25, P['grisC'], seg=8)
    I.cyl('Pointe', 0.03, 0.5, 0, 0, 4.6, m, seg=6, r2=0.01)

def arret(P):
    I.bloc('Dalle', 1.4, 0.7, 0.04, 0, 0, 0, P['grisC'], bev=0.01)
    for x in (-0.6, 0.6): I.cyl('Pot%.1f' % x, 0.03, 1.0, x, 0.25, 0.04, P['fonte'], seg=8)
    I.bloc('Toit', 1.4, 0.6, 0.05, 0, 0.05, 1.04, P['vert'], ry=0, rx=0.1, bev=0.015)
    I.bloc('Vitre', 1.2, 0.03, 0.75, 0, 0.3, 0.2, P['vitre'], bev=0)
    I.bloc('Banc', 0.9, 0.18, 0.04, 0, 0.18, 0.36, P['bois'], bev=0.01)
    I.cyl('Panneau', 0.025, 1.4, 0.8, -0.2, 0.04, P['fonte'], seg=8)
    I.cyl('Rond', 0.13, 0.03, 0.8, -0.2, 1.4, P['bleu'], seg=20, axis='Y')
    I.bloc('Pub', 0.04, 0.5, 0.7, -0.68, 0.0, 0.2, P['jaune'], bev=0.01)

def cabine(P):
    I.bloc('Cab', 0.5, 0.5, 1.6, 0, 0, 0, P['rouge'], bev=0.04)
    tronc_pyramide('Dome', 0.56, 0.56, 0.4, 0.4, 0.12, 1.6, P['rouge'])
    for f, x, y in (('+x', 0.25, 0), ('-y', 0, -0.25)):
        for k in range(3): I.fenetre('V%s%d' % (f, k), f, x, y, 0.45 + k * 0.33, 0.3, 0.24, P, volets=False)
    I.bloc('Ens', 0.52, 0.52, 0.1, 0, 0, 1.42, P['blanc'], bev=0.01)

def bac(P, coul, n=1, sacs=False, bio=False):
    for i in range(n):
        y = (i - (n - 1) / 2) * 0.42
        I.bloc('Bac%d' % i, 0.36, 0.36, 0.42, 0, y, 0, coul[i % len(coul)], bev=0.03)
        I.bloc('Couv%d' % i, 0.4, 0.4, 0.05, -0.02, y, 0.42, coul[i % len(coul)] if not bio else P['marron'], ry=0.1, bev=0.015)
        I.cyl('Roue%d' % i, 0.05, 0.04, -0.16, y + 0.12, 0.05, P['fonte'], seg=10, axis='Y')
    if sacs:
        for k in range(2): I.boule('Sac%d' % k, 0.13, 0.32, -0.1 + k * 0.22, 0.12, P['fonte'], sz=1.1, sub=2)

def composteur(P):
    I.bloc('Caisse', 0.6, 0.6, 0.5, 0, 0, 0, P['bois'], bev=0.02)
    for k in range(4): I.bloc('Lat%d' % k, 0.62, 0.62, 0.02, 0, 0, 0.08 + k * 0.12, P['boisF'], bev=0)
    I.bloc('Couv', 0.64, 0.64, 0.04, 0, 0, 0.5, P['boisF'], ry=0.12, bev=0.01)

def pav(P):
    I.bloc('Dalle', 1.3, 0.8, 0.03, 0, 0, 0, P['grisC'], bev=0.01)
    for i, c in enumerate(('vert', 'bleu', 'jaune')):
        I.cyl('Borne%d' % i, 0.22, 0.85, -0.42 + i * 0.42, 0.0, 0.03, P[c], seg=16)
        I.cyl('BorneT%d' % i, 0.23, 0.06, -0.42 + i * 0.42, 0.0, 0.86, P['grisC'], seg=16)
        I.bloc('Trou%d' % i, 0.04, 0.14, 0.06, -0.42 + i * 0.42 + 0.0, -0.2, 0.6, P['fonte'], bev=0)

def camera(P):
    I.bloc('Sup', 0.06, 0.06, 0.1, 0, 0, 1.75, P['grisC'], bev=0.01)
    I.bloc('Bras', 0.2, 0.04, 0.04, 0.08, 0, 1.78, P['grisC'], bev=0.008)
    I.bloc('Cam', 0.22, 0.12, 0.11, 0.2, 0, 1.7, P['blanc'], ry=0.25, bev=0.025)
    I.cyl('Obj', 0.04, 0.04, 0.32, 0, 1.73, P['fonte'], seg=10, axis='X')

def chantier(P):
    I.bloc('Dalle', 2.0, 2.0, 0.12, 0, 0, 0, P['beton'], bev=0.02)
    I.bloc('MurA', 1.6, 0.14, 0.9, 0, -0.75, 0.12, P['parpaing'], bev=0.01)
    I.bloc('MurB', 0.14, 1.6, 0.6, -0.75, 0, 0.12, P['parpaing'], bev=0.01)
    for x in (-0.85, 0.85):
        for y in (-0.85, 0.85): I.cyl('Ech%.1f%.1f' % (x, y), 0.025, 1.3, x, y, 0.12, P['jaune'], seg=6)
    for z in (0.6, 1.2):
        I.bloc('PlA%.1f' % z, 1.8, 0.22, 0.03, 0, -0.98, z, P['bois'], bev=0.005)
    I.bloc('Sable', 0.5, 0.4, 0.2, 0.5, 0.5, 0.12, P['paille'], bev=0.08)
    for k in range(3): I.bloc('Palette%d' % k, 0.4, 0.3, 0.06, -0.3, 0.4, 0.12 + k * 0.07, P['bois'], bev=0.005)
    for k in range(6): I.cyl('Barr%d' % k, 0.02, 0.4, -1.0 + k * 0.4, -1.08, 0, P['rouge'] if k % 2 else P['blanc'], seg=6)
    I.bloc('Ruban', 2.0, 0.02, 0.04, 0, -1.08, 0.34, P['rouge'], bev=0)

# ======================================================================= énergie, eau
def eolienne(P, rotor=None):
    if rotor is None:
        I.cyl('Socle', 0.5, 0.12, 0, 0, 0, P['beton'], seg=20)
        I.cyl('Mat', 0.2, 5.2, 0, 0, 0.12, P['blanc'], seg=20, r2=0.1)
        I.bloc('Nac', 0.55, 0.24, 0.24, 0.05, 0, 5.25, P['blanc'], bev=0.08)
        I.boule('Moyeu', 0.13, 0.36, 0, 5.37, P['blanc'], sx=1.4, sub=2)
        I.bloc('Porte', 0.04, 0.16, 0.3, 0.19, -0.04, 0.12, P['grisC'], bev=0.005)
        return
    hub = Vector((0.45, 0, 5.37))
    for k in range(3):
        a = rotor + k * 2 * math.pi / 3
        d = Vector((0, math.cos(a), math.sin(a)))
        o = I.bloc('Pale%d' % k, 0.05, 0.2, 2.6, 0, 0, 0, P['blanc'], bev=0.02)
        o.location = hub
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'X')

def solar(P):
    I.bloc('Sol', 2.1, 2.1, 0.03, 0, 0, 0, P['gravier'], bev=0.01)
    for r in range(3):
        y = -0.7 + r * 0.7
        for c in range(4):
            I.bloc('Pan%d%d' % (r, c), 0.46, 0.5, 0.03, -0.72 + c * 0.48, y, 0.38, P['panneau'], rx=0.5, bev=0.006)
        I.bloc('Rail%d' % r, 1.9, 0.04, 0.04, 0, y + 0.12, 0.2, P['alu'], bev=0)
        for c in (-0.8, 0, 0.8): I.cyl('Pi%d%.1f' % (r, c), 0.02, 0.36, c, y + 0.12, 0.0, P['alu'], seg=6)
    I.bloc('Onduleur', 0.3, 0.25, 0.35, 0.85, 0.95, 0.03, P['grisC'], bev=0.02)

def epuration(P):
    I.bloc('Plaque', 4.2, 4.2, 0.05, 0, 0, 0, P['herbe'], bev=0.02)
    I.bloc('Dalle', 3.6, 3.0, 0.03, 0.1, -0.3, 0.05, P['beton'], bev=0.01)
    for i, (x, y) in enumerate(((0.9, -0.9), (-0.6, 0.6))):
        I.cyl('Bassin%d' % i, 0.85, 0.35, x, y, 0.05, P['beton'], seg=32)
        I.cyl('Eau%d' % i, 0.78, 0.02, x, y, 0.36, P['eau'], seg=32)
        I.bloc('Pont%d' % i, 1.6, 0.08, 0.06, x, y, 0.42, P['grisC'], bev=0.01)
    I.bloc('Bat', 1.1, 0.9, 0.7, -1.1, -1.1, 0.05, P['mur'], bev=0.02)
    I.toit('Toit', -1.1, -1.1, 0.75, 1.1, 0.9, 0.4, P['toit'], P['toit2'], P['mur'], faite='Y', debord=0.1, rangs=4, tuile=0.22)
    I.porte('Porte', '+x', -0.55, -1.1, 0.05, 0.28, 0.5, P, auvent=False)
    for k in range(6): I.cyl('Clo%d' % k, 0.02, 0.35, 2.0, -1.9 + k * 0.75, 0.05, P['fonte'], seg=6)
    I.arbre('Arb', 1.7, 1.6, h=1.3, r=0.36)

def forage(P):
    I.bloc('Dalle', 2.0, 2.0, 0.05, 0, 0, 0, P['beton'], bev=0.01)
    I.bloc('Bat', 1.0, 0.8, 0.8, -0.3, 0.2, 0.05, P['mur'], bev=0.02)
    I.toit('Toit', -0.3, 0.2, 0.85, 1.0, 0.8, 0.35, P['ardoise'], P['ardoise'], P['mur'], faite='Y', debord=0.1, rangs=4, tuile=0.22)
    I.porte('Porte', '+x', 0.2, 0.2, 0.05, 0.26, 0.5, P, auvent=False)
    I.cyl('Cuve', 0.32, 0.55, 0.6, -0.55, 0.05, P['blanc'], seg=20)
    I.boule('CuveT', 0.32, 0.6, -0.55, 0.6, P['blanc'], sz=0.3, sub=2)
    I.cyl('Tuyau', 0.05, 0.7, 0.2, -0.55, 0.3, P['bleu'], seg=8, axis='X')
    for k in range(5): I.cyl('Gr%d' % k, 0.015, 0.4, 0.95, -0.9 + k * 0.45, 0.05, P['fonte'], seg=6)

# ======================================================================= fermes (1 case, 3 variantes)
def champ_mais(P, v):
    I.bloc('Terre', 2.2, 2.2, 0.08, 0, 0, 0, P['terre'], bev=0.03)
    for r in range(7):
        I.bloc('Sillon%d' % r, 2.1, 0.1, 0.03, 0, -0.9 + r * 0.3, 0.08, P['terreC'], bev=0.01)
        for c in range(7):
            x = -0.9 + c * 0.3 + random.uniform(-0.03, 0.03); y = -0.9 + r * 0.3
            h = (0.35, 0.8, 0.75)[v] * random.uniform(0.85, 1.1)
            tige = P['tige'] if v < 2 else P['paille']
            I.cyl('T%d%d' % (r, c), 0.02, h, x, y, 0.08, tige, seg=6, r2=0.012)
            for k in range(3 if v else 2):
                a = random.uniform(0, 6.283); z = 0.08 + h * (0.3 + k * 0.22)
                I.bloc('F%d%d%d' % (r, c, k), 0.22, 0.04, 0.01, x + math.cos(a) * 0.09, y + math.sin(a) * 0.09, z, tige, rz=a, ry=0.5, bev=0)
            if v >= 1: I.boule('E%d%d' % (r, c), 0.04, x + 0.03, y, 0.08 + h * 0.55, P['mais'], sz=2.0, sub=1)

def elevage_plein(P, v):
    I.bloc('Pre', 2.2, 2.2, 0.06, 0, 0, 0, P['herbe'], bev=0.03)
    for s in (1, -1):
        for k in range(8):
            I.cyl('Px%d%d' % (s, k), 0.03, 0.32, s * 1.02, -1.0 + k * 0.285, 0.06, P['boisF'], seg=6)
            I.cyl('Py%d%d' % (s, k), 0.03, 0.32, -1.0 + k * 0.285, s * 1.02, 0.06, P['boisF'], seg=6)
        for z in (0.2, 0.32):
            I.bloc('Lx%d%.2f' % (s, z), 0.03, 2.04, 0.03, s * 1.02, 0, z, P['bois'], bev=0)
            I.bloc('Ly%d%.2f' % (s, z), 2.04, 0.03, 0.03, 0, s * 1.02, z, P['bois'], bev=0)
    I.bloc('Abreuv', 0.5, 0.2, 0.12, 0.5, 0.7, 0.06, P['grisC'], bev=0.02); I.bloc('AbEau', 0.44, 0.14, 0.01, 0.5, 0.7, 0.17, P['eau'], bev=0)
    sorte = ('vache', 'mouton', 'cochon')[v]
    for i, (x, y, a) in enumerate(((-0.4, -0.3, 0.4), (0.35, -0.5, 2.2), (-0.1, 0.5, -0.8))):
        animal('An%d' % i, x, y, a, sorte, P)

def animal(nom, x, y, a, sorte, P):
    c, s = math.cos(a), math.sin(a)
    m = P[sorte]; L = {'vache': 0.5, 'mouton': 0.36, 'cochon': 0.34}[sorte]; H = {'vache': 0.34, 'mouton': 0.26, 'cochon': 0.2}[sorte]
    o = I.boule(nom, L / 2, x, y, H + L * 0.18, m, sx=1.0, sy=0.62, sz=0.62, sub=2); o.rotation_euler = (0, 0, a)
    I.boule(nom + 'T', L * 0.2, x + c * L * 0.55, y + s * L * 0.55, H + L * 0.22, m if sorte != 'mouton' else P['tache'], sz=0.9, sub=2)
    for dx in (-0.3, 0.3):
        for dy in (-0.17, 0.17):
            I.cyl(nom + 'P%.1f%.2f' % (dx, dy), 0.025, H, x + c * dx * L - s * dy * L * 1.2, y + s * dx * L + c * dy * L * 1.2, 0.05, P['tache'] if sorte != 'cochon' else m, seg=6)
    if sorte == 'vache':
        for k in range(2): I.boule(nom + 'Ta%d' % k, L * 0.12, x + c * (k * 0.2 - 0.1) * L, y + s * (k * 0.2 - 0.1) * L, H + L * 0.32, P['tache'], sz=0.6, sub=1)

def elevage_hangar(P, v):
    I.bloc('Cour', 2.2, 2.2, 0.04, 0, 0, 0, P['gravier'], bev=0.02)
    I.bloc('Grange', 1.3, 1.7, 0.85, -0.3, 0.1, 0.04, P['bardage'], bev=0.02)
    for k in range(10): I.bloc('Lam%d' % k, 0.02, 0.03, 0.85, 0.36, -0.7 + k * 0.17, 0.04, P['bardageF'], bev=0)
    I.toit('Toit', -0.3, 0.1, 0.89, 1.3, 1.7, 0.55, P['toit'], P['toit2'], P['bardage'], faite='Y', debord=0.12, rangs=5, tuile=0.26)
    I.bloc('Porte', 0.04, 0.7, 0.65, 0.37, 0.1, 0.04, P['porte'], bev=0.01)
    I.cyl('Silo', 0.3, 1.5, -0.5, -0.95, 0.04, P['grisC'], seg=20)
    I.boule('SiloT', 0.3, -0.5, -0.95, 1.54, P['grisC'], sz=0.6, sub=2)
    for k in range(3): I.cyl('Ronde%d' % k, 0.18, 0.22, 0.6 + (k % 2) * 0.3, -0.6 + k * 0.3, 0.04, P['paille'], seg=16, axis='Y')

def potager(P, v):
    I.bloc('Sol', 2.2, 2.2, 0.05, 0, 0, 0, P['herbe'], bev=0.03)
    for i, y in enumerate((-0.65, 0.0, 0.65)):
        I.bloc('Carre%d' % i, 1.4, 0.45, 0.16, -0.2, y, 0.05, P['bois'], bev=0.015)
        I.bloc('Terre%d' % i, 1.32, 0.38, 0.02, -0.2, y, 0.2, P['terre'], bev=0.005)
        leg = [P['vert'], P['rouge'], P['orange'], P['herbeF']][(i + v) % 4]
        for k in range(6):
            I.boule('Leg%d%d' % (i, k), 0.08, -0.8 + k * 0.24, y + random.uniform(-0.06, 0.06), 0.25, P['herbeF'], sz=0.7, sub=2)
            if (i + v) % 2: I.boule('Fr%d%d' % (i, k), 0.04, -0.78 + k * 0.24, y + 0.06, 0.3, leg, sub=1)
    I.bloc('Cabane', 0.5, 0.5, 0.55, 0.75, 0.75, 0.05, P['bardage'], bev=0.02)
    I.toit('CabT', 0.75, 0.75, 0.6, 0.5, 0.5, 0.25, P['toit'], P['toit2'], P['bardage'], faite='Y', debord=0.08, rangs=3, tuile=0.2)
    I.cyl('Arrosoir', 0.06, 0.1, 0.8, -0.3, 0.05, P['vert'], seg=10)

def vignes(P, v):
    I.bloc('Sol', 2.2, 2.2, 0.06, 0, 0, 0, P['terreC'], bev=0.03)
    for r in range(5):
        y = -0.8 + r * 0.4
        if r < 4: I.bloc('Herbe%d' % r, 2.1, 0.16, 0.02, 0, y + 0.2, 0.06, P['herbe'], bev=0.005)
        for c in range(6): I.cyl('Pi%d%d' % (r, c), 0.015, 0.55, -0.9 + c * 0.36, y, 0.06, P['boisF'], seg=6)
        I.bloc('Fil%d' % r, 1.9, 0.01, 0.01, 0, y, 0.5, P['fonte'], bev=0)
        C = [(-0.9 + c * 0.18, y, 0.42, 0.11, 0.8) for c in range(11)]
        I.houppier('Rang%d' % r, C, I.tons_de(('5E9A48', '6E9E44', 'D88A3A')[v]), 260, 0.035, ampl=0.02)
        if v >= 1:
            for c in range(8): I.boule('Gr%d%d' % (r, c), 0.04, -0.8 + c * 0.24, y + 0.08, 0.32, P['violet'], sz=1.3, sub=1)

# ======================================================================= embellissements
def banc(P):
    I.bloc('Assise', 0.7, 0.24, 0.04, 0, 0, 0.24, P['bois'], bev=0.01)
    I.bloc('Dos', 0.7, 0.04, 0.2, 0, 0.12, 0.3, P['bois'], rx=-0.15, bev=0.01)
    for s in (1, -1): I.bloc('Pied%d' % s, 0.04, 0.26, 0.24, s * 0.3, 0.02, 0, P['fonte'], bev=0.005)

def bassin(P):
    I.cyl('Bord', 0.9, 0.2, 0, 0, 0, P['pierre'], seg=36)
    I.cyl('Eau', 0.8, 0.02, 0, 0, 0.17, P['eau'], seg=36)
    for k in range(3): I.boule('Nen%d' % k, 0.1, random.uniform(-0.4, 0.4), random.uniform(-0.4, 0.4), 0.19, P['vert'], sz=0.15, sub=2)

def fontaine(P):
    I.cyl('Bassin', 0.85, 0.22, 0, 0, 0, P['pierre'], seg=36)
    I.cyl('Eau', 0.76, 0.02, 0, 0, 0.19, P['eau'], seg=36)
    I.cyl('Col', 0.1, 0.55, 0, 0, 0.2, P['pierre'], seg=14)
    I.cyl('Vasque', 0.3, 0.1, 0, 0, 0.72, P['pierre'], seg=24, r2=0.36)
    I.cyl('VEau', 0.3, 0.02, 0, 0, 0.8, P['eau'], seg=24)
    I.boule('Jet', 0.06, 0, 0, 0.95, P['eau'], sz=2.0, sub=2)

def colonne(P):
    I.bloc('Base', 0.5, 0.5, 0.2, 0, 0, 0, P['pierre'], bev=0.03)
    I.cyl('Fut', 0.16, 1.8, 0, 0, 0.2, P['pierre'], seg=16, r2=0.13)
    I.bloc('Chap', 0.4, 0.4, 0.12, 0, 0, 2.0, P['pierre'], bev=0.02)
    I.boule('Globe', 0.14, 0, 0, 2.25, P['or'], sub=2)

def statue(P):
    I.bloc('Socle', 0.6, 0.6, 0.6, 0, 0, 0, P['pierre'], bev=0.03)
    I.bloc('Corn', 0.66, 0.66, 0.06, 0, 0, 0.6, P['pierre'], bev=0.015)
    m = P['bronze']
    I.cyl('Jambes', 0.1, 0.6, 0, 0, 0.66, m, seg=10, r2=0.13)
    I.boule('Corps', 0.16, 0, 0, 1.4, m, sz=1.7, sub=2)
    I.boule('Tete', 0.09, 0, 0, 1.78, m, sub=2)
    I.bloc('Bras', 0.06, 0.06, 0.45, 0.05, -0.12, 1.5, m, rx=0.8, bev=0.02)

def horloge(P):
    I.cyl('Pied', 0.1, 0.2, 0, 0, 0, P['fonte'], seg=12, r2=0.06)
    I.cyl('Mat', 0.045, 2.2, 0, 0, 0.18, P['fonte'], seg=10)
    for s in (1, -1):
        I.cyl('Cad%d' % s, 0.2, 0.04, 0, s * 0.06, 2.35, P['blanc'], seg=24, axis='Y')
    I.cyl('Boit', 0.22, 0.1, 0, -0.05, 2.35, P['fonte'], seg=24, axis='Y')
    I.boule('Pt', 0.04, 0, 0, 2.6, P['or'], sub=1)

def jardiniere(P):
    I.bloc('Bac', 0.9, 0.35, 0.3, 0, 0, 0, P['bois'], bev=0.03)
    for k in range(7):
        I.boule('F%d' % k, 0.09, -0.36 + k * 0.12, random.uniform(-0.06, 0.06), 0.36, P['feuille'], sub=2)
        I.boule('Fl%d' % k, 0.04, -0.36 + k * 0.12, random.uniform(-0.08, 0.08), 0.45, P['fleurs'][k % 3] if k % 2 else P['rose'], sub=1)

def parterre(P):
    I.cyl('Bord', 1.0, 0.12, 0, 0, 0, P['pierre'], seg=32)
    I.cyl('Terre', 0.92, 0.04, 0, 0, 0.1, P['terre'], seg=32)
    for k in range(40):
        a = random.uniform(0, 6.283); r = math.sqrt(random.random()) * 0.82
        I.boule('F%d' % k, 0.06, math.cos(a) * r, math.sin(a) * r, 0.16, [P['rose'], P['jaune'], P['rouge'], P['blanc'], P['violet']][int(r * 5) % 5], sub=1)

def roseraie(P):
    I.bloc('Sol', 1.9, 1.0, 0.04, 0, 0, 0, P['gravier'], bev=0.01)
    for i in range(5):
        x = -0.75 + i * 0.37
        I.buisson('R%d' % i, x, 0.0, r=0.2, tons=I.TONS_BUIS, n=200)
        for k in range(5): I.boule('Ro%d%d' % (i, k), 0.04, x + random.uniform(-0.12, 0.12), random.uniform(-0.12, 0.12), 0.28 + random.uniform(0, 0.08), P['rouge'] if (i + k) % 3 else P['rose'], sub=1)

def gloriette(P):
    I.cyl('Socle', 1.0, 0.15, 0, 0, 0, P['pierre'], seg=8)
    for k in range(8):
        a = k * math.pi / 4; I.cyl('Col%d' % k, 0.05, 1.3, math.cos(a) * 0.85, math.sin(a) * 0.85, 0.15, P['blanc'], seg=10)
    I.cyl('Ceint', 1.0, 0.1, 0, 0, 1.45, P['blanc'], seg=8)
    I.cyl('Dome', 1.1, 0.6, 0, 0, 1.55, P['vert'], seg=8, r2=0.1)
    I.boule('Pt', 0.06, 0, 0, 2.2, P['or'], sub=1)
    for k in range(8):
        a = k * math.pi / 4 + 0.4
        if k: I.bloc('Gc%d' % k, 0.04, 0.55, 0.3, math.cos(a) * 0.9, math.sin(a) * 0.9, 0.15, P['blanc'], rz=a, bev=0)

def kiosque(P):
    I.cyl('Socle', 1.5, 0.45, 0, 0, 0, P['pierre'], seg=8)
    for k in range(3): I.bloc('Mar%d' % k, 0.3, 0.9, 0.15, 1.5 + k * 0.12 - 0.1, 0, 0.3 - k * 0.15, P['pierre'], bev=0.01)
    for k in range(8):
        a = k * math.pi / 4; I.cyl('Col%d' % k, 0.06, 1.6, math.cos(a) * 1.3, math.sin(a) * 1.3, 0.45, P['fonte'], seg=10)
        if k: I.bloc('Gc%d' % k, 0.04, 1.0, 0.35, math.cos(a + 0.39) * 1.35, math.sin(a + 0.39) * 1.35, 0.45, P['fonte'], rz=a + 0.39 + math.pi / 2, bev=0)
    I.cyl('Toit', 1.65, 0.9, 0, 0, 2.05, P['vert'], seg=8, r2=0.15)
    I.cyl('Lant', 0.15, 0.3, 0, 0, 2.95, P['vert'], seg=8, r2=0.08)
    I.boule('Pt', 0.07, 0, 0, 3.28, P['or'], sub=1)

def arche(P):
    for s in (1, -1): I.cyl('Pi%d' % s, 0.04, 1.5, 0, s * 0.45, 0, P['blanc'], seg=8)
    import prod_arbres as PA
    for k in range(10):
        a = math.pi * k / 9; a2 = math.pi * (k + 1) / 9
        PA.branche('Arc%d' % k, Vector((0, 0.45 * math.cos(a), 1.5 + 0.45 * math.sin(a))), Vector((0, 0.45 * math.cos(a2), 1.5 + 0.45 * math.sin(a2))), 0.035, 0.035, P['blanc'])
    for k in range(30):
        t = random.random(); a = math.pi * t
        y, z = (0.45 * math.cos(a), 1.5 + 0.45 * math.sin(a)) if random.random() < 0.6 else (random.choice((-0.45, 0.45)), random.uniform(0.1, 1.5))
        I.boule('Fe%d' % k, 0.09, random.uniform(-0.05, 0.05), y, z, P['feuille'], sub=1)
        if k % 2: I.boule('Fl%d' % k, 0.045, 0.06, y, z + 0.03, P['rose'] if k % 4 == 1 else P['blanc'], sub=1)

def pergola(P):
    I.bloc('Dalle', 2.0, 2.0, 0.04, 0, 0, 0, P['dalle'], bev=0.01)
    for x in (-0.85, 0.85):
        for y in (-0.85, 0.85): I.bloc('Pot%.1f%.1f' % (x, y), 0.12, 0.12, 1.6, x, y, 0.04, P['bois'], bev=0.015)
    for s in (1, -1): I.bloc('Pou%d' % s, 2.0, 0.1, 0.12, 0, s * 0.85, 1.64, P['bois'], bev=0.01)
    for k in range(7): I.bloc('Che%d' % k, 0.06, 2.1, 0.08, -0.9 + k * 0.3, 0, 1.76, P['bois'], bev=0.008)
    C = [(-0.85 + k * 0.42, s * 0.85, 1.8, 0.2, 0.6) for k in range(5) for s in (1, -1)]
    I.houppier('Glyc', C, ['4E5E8A', '6A7AAE', '9A8ACE', 'C8B4E8'], 900, 0.05, ampl=0.04)
    I.bloc('Table', 0.6, 0.6, 0.04, 0, 0, 0.42, P['bois'], bev=0.01); I.cyl('TP', 0.04, 0.4, 0, 0, 0.04, P['fonte'], seg=8)

def parasol(P):
    I.cyl('Mat', 0.025, 1.5, 0, 0, 0, P['blanc'], seg=8)
    I.cyl('Toile', 0.8, 0.28, 0, 0, 1.3, P['orange'], seg=8, r2=0.04)
    for s in (1, -1):
        I.bloc('Tran%d' % s, 0.24, 0.6, 0.04, s * 0.55, 0.2, 0.2, P['bleu'], ry=s * 0.0, rx=0.2, bev=0.02)

def puits(P):
    I.cyl('Marg', 0.45, 0.5, 0, 0, 0, P['pierre'], seg=20)
    I.cyl('Eau', 0.36, 0.02, 0, 0, 0.45, P['eau'], seg=20)
    for s in (1, -1): I.bloc('Mon%d' % s, 0.08, 0.08, 1.1, 0, s * 0.4, 0.4, P['bois'], bev=0.01)
    I.cyl('Treuil', 0.06, 0.8, 0, -0.4, 1.2, P['bois'], seg=10, axis='Y')
    I.prisme('Toit', [(-0.6, 0), (0.6, 0), (0, 0.4)], 1.0, 'X', P['toit'], x=0, y=0, z=1.45)
    I.cyl('Seau', 0.08, 0.12, 0, 0, 0.75, P['grisC'], seg=10)

def park(P):
    I.bloc('Pelouse', 2.2, 2.2, 0.05, 0, 0, 0, P['herbe'], bev=0.03)
    I.bloc('Allee', 2.2, 0.35, 0.02, 0, 0, 0.05, P['dalle'], bev=0.01)
    for i, (x, y) in enumerate(((-0.6, -0.65), (0.6, 0.65), (0.55, -0.7))): I.arbre('A%d' % i, x, y, h=1.5, r=0.42)
    banc_at = [(-0.4, 0.4), (0.4, -0.35)]
    for i, (x, y) in enumerate(banc_at):
        I.bloc('BA%d' % i, 0.5, 0.18, 0.03, x, y, 0.2, P['bois'], bev=0.008); I.bloc('BD%d' % i, 0.5, 0.03, 0.14, x, y + 0.08, 0.22, P['bois'], bev=0.006)
    B.buisson('Bu', -0.75, 0.55, r=0.16)

def piscine(P):
    I.bloc('Dalle', 5.2, 3.0, 0.06, 0, 0, 0, P['dalle'], bev=0.02)
    I.bloc('Bassin', 3.2, 1.6, 0.05, 0.4, -0.2, 0.04, P['eauF'], bev=0.01)
    I.bloc('Eau', 3.1, 1.5, 0.03, 0.4, -0.2, 0.06, P['eau'], bev=0.005)
    for k in range(4): I.bloc('Lig%d' % k, 3.0, 0.03, 0.005, 0.4, -0.75 + k * 0.37, 0.09, P['blanc'], bev=0)
    I.bloc('Bat', 1.2, 2.6, 0.9, -1.9, 0, 0.06, P['mur'], bev=0.02)
    B.toit_plat('TP', 1.2, 2.6, 0.96, P, vert=True, ox=-1.9)
    for k in range(3): I.fenetre('F%d' % k, '+x', -1.3, -0.8 + k * 0.8, 0.3, 0.3, 0.5, P, volets=False)
    for i, (x, y) in enumerate(((0.0, 1.1), (1.2, 1.1))):
        I.cyl('PM%d' % i, 0.02, 0.9, x, y, 0.06, P['blanc'], seg=6); I.cyl('PT%d' % i, 0.45, 0.18, x, y, 0.85, P['orange'], seg=8, r2=0.03)
        I.bloc('Tr%d' % i, 0.25, 0.6, 0.06, x + 0.4, y - 0.1, 0.12, P['jaune'], bev=0.02)
    I.arbre('Arb', 2.3, 1.1, h=1.3, r=0.38)

def sapin_noel(P):
    I.cyl('Pot', 0.2, 0.25, 0, 0, 0, P['rouge'], seg=14, r2=0.25)
    I.cyl('Tronc', 0.06, 0.3, 0, 0, 0.25, P['boisF'], seg=8)
    C = [(0, 0, 0.6 + k * 0.32, 0.55 - k * 0.12, 0.6) for k in range(4)]
    I.houppier('Sap', C, ['1E4A3A', '2E6A4A', '3E8A52', '6AAE62'], 900, 0.05, ampl=0.04)
    for k in range(18):
        a = random.uniform(0, 6.283); z = random.uniform(0.55, 1.5); r = (0.55 - (z - 0.6) / 0.32 * 0.12) * 0.95
        I.boule('Bou%d' % k, 0.04, math.cos(a) * r, math.sin(a) * r, z, [P['rouge'], P['or'], P['bleu']][k % 3], sub=1)
    I.boule('Etoile', 0.08, 0, 0, 1.78, P['or'], sub=1)

def bonhomme(P):
    I.boule('B1', 0.32, 0, 0, 0.3, P['neige'], sub=3); I.boule('B2', 0.24, 0, 0, 0.78, P['neige'], sub=3); I.boule('B3', 0.17, 0, 0, 1.15, P['neige'], sub=3)
    I.cyl('Chap', 0.13, 0.2, 0, 0, 1.28, P['fonte'], seg=14); I.cyl('ChapB', 0.2, 0.02, 0, 0, 1.28, P['fonte'], seg=14)
    I.cyl('Nez', 0.025, 0.14, 0.16, 0, 1.16, P['orange'], seg=8, r2=0.004, axis='X')
    I.bloc('Echarpe', 0.36, 0.36, 0.06, 0, 0, 0.95, P['rouge'], bev=0.03)
    for k in range(3): I.boule('Bt%d' % k, 0.025, 0.23, 0, 0.65 + k * 0.1, P['fonte'], sub=1)

def bottes(P):
    for k, (x, y, z) in enumerate(((0, -0.25, 0), (0, 0.25, 0), (0, 0, 0.36))):
        I.bloc('Bo%d' % k, 0.6, 0.42, 0.34, x, y, z, P['paille'], bev=0.05)
        for s in (1, -1): I.bloc('Fic%d%d' % (k, s), 0.62, 0.02, 0.36, x, y + s * 0.1, z - 0.01, P['ficelle'], bev=0)

def epouvantail(P):
    I.cyl('Pieu', 0.03, 1.4, 0, 0, 0, P['bois'], seg=8)
    I.bloc('Bras', 0.04, 0.9, 0.04, 0, 0, 1.05, P['bois'], bev=0.005)
    I.bloc('Chemise', 0.18, 0.5, 0.4, 0, 0, 0.7, P['rouge'], bev=0.04)
    I.boule('Tete', 0.12, 0, 0, 1.25, P['paille'], sub=2)
    I.cyl('Chap', 0.22, 0.03, 0, 0, 1.33, P['paille'], seg=16); I.cyl('ChapH', 0.1, 0.12, 0, 0, 1.35, P['paille'], seg=14)

def citrouilles(P):
    for k, (x, y, r) in enumerate(((0, 0, 0.26), (0.38, -0.25, 0.18), (-0.3, 0.3, 0.2), (0.25, 0.35, 0.14))):
        I.boule('C%d' % k, r, x, y, r * 0.75, P['orange'], sz=0.75, sub=3)
        I.cyl('Q%d' % k, 0.025, 0.1, x, y, r * 1.4, P['boisF'], seg=6)

def c(**kw): return P0(**kw)
SIMPLES = [  # clé, fonction, couleurs, k, n_vues
    ('lampadaire', lampadaire, c(), 4, 1), ('deco_lampadaire_led', lampadaire_led, c(), 4, 1), ('reverbere', reverbere, c(), 6, 1),
    ('poteau', poteau, c(bois='8A6A4A'), 4, 1), ('pylone', pylone, c(), 4, 1), ('arret', arret, c(), 4, 2), ('cabine', cabine, c(), 6, 1),
    ('deco_bac_gris', lambda P: bac(P, [P['gris']]), c(marron='6E4E36'), 4, 1),
    ('deco_bac_sacs', lambda P: bac(P, [P['gris']], sacs=True), c(marron='6E4E36'), 4, 1),
    ('deco_bacs', lambda P: bac(P, [P['gris'], P['jaune']], n=2), c(marron='6E4E36'), 4, 1),
    ('deco_bacs_bio', lambda P: bac(P, [P['gris'], P['marron']], n=2, bio=True), c(marron='7A5A3A'), 4, 1),
    ('deco_composteur', composteur, c(), 4, 1), ('deco_pav', pav, c(), 4, 1), ('deco_camera', camera, c(), 4, 1),
    ('chantier', chantier, c(parpaing='B8B4AC'), 4, 1), ('eolienne', eolienne, c(), 4, 1), ('solar', solar, c(gravier='C8C0B0'), 4, 1),
    ('station_epuration', epuration, c(), 3, 1), ('forage', forage, c(ardoise='5A6478'), 4, 1),
    ('arche_fleurie', arche, c(), 6, 1), ('banc', banc, c(), 6, 1), ('bassin', bassin, c(), 6, 1), ('colonne', colonne, c(**{'or': 'D9B04A'}), 6, 1),
    ('fontaine', fontaine, c(), 6, 1), ('gloriette', gloriette, c(**{'or': 'D9B04A', 'vert': '5E9A8A'}), 6, 1), ('horloge', horloge, c(**{'or': 'D9B04A'}), 6, 1),
    ('jardiniere', jardiniere, c(), 6, 1), ('kiosque', kiosque, c(**{'or': 'D9B04A', 'vert': '5E9A8A'}), 6, 1), ('parasol', parasol, c(), 6, 1),
    ('park', park, c(), 4, 1), ('parterre', parterre, c(), 6, 1), ('pergola', pergola, c(), 6, 1), ('piscine', piscine, c(eauF='4A9AC0'), 4, 1),
    ('puits', puits, c(), 6, 1), ('roseraie', roseraie, c(gravier='D8CCB2'), 6, 1), ('sapin_noel', sapin_noel, c(**{'or': 'E8C23A'}), 6, 1),
    ('bonhomme_neige', bonhomme, c(neige='F4F8FC'), 6, 1), ('statue', statue, c(bronze='6E8A6A'), 6, 1),
    ('bottes_paille', bottes, c(ficelle='C8A050'), 6, 1), ('epouvantail', epouvantail, c(), 6, 1), ('citrouilles', citrouilles, c(), 6, 1),
]
FERMES = [('champ_mais', champ_mais, c(tige='6EA040')), ('elevage_plein', elevage_plein, c()), ('elevage_hangar', elevage_hangar, c(gravier='C8B898', bardage='A8553A', bardageF='8A4430')),
          ('potager', potager, c(bardage='9C6A40', toit='C86A40')), ('vignes', vignes, c())]

def etapes(quoi=''):
    Q = [q for q in quoi.split(',') if q]
    out = []
    for cle, f, coul, k, nv in SIMPLES:
        if Q and cle not in Q: continue
        def e(cle=cle, f=f, coul=coul, k=k, nv=nv):
            I.scene(); random.seed(3); K.debut('COL_' + cle)
            P = B.Pal(cle, B.couleurs_derivees(coul)); f(P); bpy.context.view_layer.update()
            res = I.rendre_vues(cle, n_vues=nv, k=k, dossier=OUTD)
            if cle == 'eolienne':   # les huit images du rotor, même ancre que le mât
                for i in range(8):
                    K.debut('COL_rotor'); eolienne(P, rotor=i * (2 * math.pi / 3) / 8); bpy.context.view_layer.update()
                    res.update(I.rendre_vues('eolienne_rotor_f%d' % i, n_vues=1, k=k, dossier=OUTD))
            return res
        out.append(e)
    for cle, f, coul in FERMES:
        if Q and cle not in Q: continue
        def e(cle=cle, f=f, coul=coul):
            res = {}
            for v in range(3):
                I.scene(); random.seed(3 + v); K.debut('COL_' + cle)
                P = B.Pal('%s%d' % (cle, v), B.couleurs_derivees(coul)); f(P, v); bpy.context.view_layer.update()
                res.update(I.rendre_vues(cle, n_vues=1, k=4, pal=v, dossier=OUTD))
            return res
        out.append(e)
    return out
