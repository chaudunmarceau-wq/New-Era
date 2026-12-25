# prod_recherche.py (v196) — ce que les recherches font apparaître dans la ville :
#   barrage (petite usine sur l'eau), centrale à combustion, observatoire, base de lancement.
import bpy, math, random, os
import ne_atelier as A, ne_kit as K, ne_illustre as I, ne_bati as B
import prod_commerces as C
from prod_logements import tronc_pyramide
from prod_reperes import CUIVRE, texte
OUTD = os.path.join(os.path.dirname(A.OUT), 'illustre')
M = lambda n, h, **k: I.mat('rec_' + n, h, peint=k.pop('peint', False), **k)

def barrage(P):
    C.plaque(4.3, 4.3, P, 'gazon')
    eau, eau2, mou = M('eau', '3E9CC8', rugo=0.2), M('eau2', '7CC6E4', rugo=0.2), M('mousse', 'F4FBFF')
    # le bief amont, plus haut, le mur courbe, et le bassin aval
    I.bloc('Amont', 1.7, 3.9, 0.72, -1.25, 0, 0.03, P['pierre'], bev=0.03); I.bloc('AmontE', 1.5, 3.7, 0.04, -1.25, 0, 0.74, eau, bev=0.01)
    I.bloc('Aval', 1.75, 3.0, 0.05, 1.15, -0.35, 0.05, eau, bev=0.01)
    for k in range(13):
        a = (k - 6) / 6; y = a * 1.95; x = -0.32 + 0.28 * (1 - a * a)
        I.bloc('Mur%d' % k, 0.3, 0.34, 1.0, x, y, 0.03, P['beton'], bev=0.02); I.bloc('MurC%d' % k, 0.36, 0.34, 0.07, x, y, 1.02, P['pierre'], bev=0.015)
    for i, y in enumerate((-1.25, -0.65, -0.05)):
        x = -0.32 + 0.28 * (1 - (y / 1.95) ** 2)
        I.bloc('Ch%d' % i, 0.1, 0.36, 0.86, x + 0.19, y, 0.06, eau2, bev=0.03); I.bloc('ChM%d' % i, 0.04, 0.12, 0.8, x + 0.25, y, 0.08, mou, bev=0.015)
        for k in range(5): I.boule('Mou%d%d' % (i, k), 0.1, x + 0.36 + (k % 2) * 0.1, y - 0.18 + k * 0.09, 0.1, mou, sz=0.6, sub=2)
        I.bloc('Van%d' % i, 0.12, 0.12, 0.42, x, y + 0.3, 1.06, P['metal'], bev=0.01)
    # l'usine au pied
    I.bloc('Us', 0.95, 1.15, 0.72, 0.75, 1.42, 0.05, P['mur'], bev=0.025); I.toit('UsT', 0.75, 1.42, 0.77, 0.95, 1.15, 0.42, P['toit'], P['toit2'], P['mur'], faite='Y', debord=0.1, rangs=4, tuile=0.2)
    for y in (1.12, 1.72): I.fenetre('UF%.1f' % y, '+x', 1.225, y, 0.3, 0.26, 0.32, P, volets=False)
    for x in (0.5, 1.0): I.fenetre('UG%.1f' % x, '-y', x, 0.845, 0.3, 0.22, 0.32, P, volets=False)
    I.cyl('Roue', 0.42, 0.16, 0.75, 0.68, 0.42, P['bois'], seg=20, axis='Y'); I.cyl('RoueM', 0.12, 0.24, 0.75, 0.64, 0.42, P['boisF'], seg=12, axis='Y')
    for k in range(10):
        a = k * math.pi / 5; I.bloc('Pale%d' % k, 0.12, 0.2, 0.05, 0.75 + math.cos(a) * 0.42, 0.68, 0.42 + math.sin(a) * 0.42 - 0.025, P['boisF'], ry=-a, bev=0.005)
    I.arbre('Arb', 1.8, 1.8, h=1.3, r=0.36); I.arbre('Arb2', 1.85, -1.95, h=1.1, r=0.3)

def combustion(P):
    S = 6.5; C.plaque(S, S, P, 'bitume'); br, bl, no, fu = P['brique'], P['cadre'], M('charbon', '2E2C30', peint=True), M('fumee', 'E4E0DA')
    I.bloc('Hall', 3.0, 2.6, 2.0, -1.2, 0.9, 0.05, br, bev=0.035); I.bloc('HallB', 3.06, 2.66, 0.14, -1.2, 0.9, 1.0, P['pierre'], bev=0.02); I.bloc('HallC', 3.12, 2.72, 0.14, -1.2, 0.9, 2.05, P['pierre'], bev=0.02)
    for k in range(3): I.prisme('Shed%d' % k, [(-1.3, 0), (1.3, 0), (1.3, 0.1), (-1.3, 0.62)], 0.9, 'X', P['toit'], x=-2.18 + k * 0.98, y=0.9, z=2.18)
    for y in (0.05, 0.9, 1.75): I.fenetre('Hf%.1f' % y, '+x', 0.3, y, 0.55, 0.5, 1.1, P, volets=False)
    for x in (-2.2, -1.2, -0.2): I.fenetre('Hg%.1f' % x, '-y', x, -0.4, 0.55, 0.5, 1.1, P, volets=False)
    # deux cheminées rayées, qui fument
    for i, (x, y, h) in enumerate(((1.35, 2.1, 4.4), (2.35, 2.1, 3.9))):
        I.cyl('Chs%d' % i, 0.44, 0.4, x, y, 0.05, P['beton'], seg=24); I.cyl('Che%d' % i, 0.34, h, x, y, 0.4, br, seg=24, r2=0.24)
        for k in range(3): I.cyl('Chr%d%d' % (i, k), 0.262 + k * 0.008, 0.2, x, y, h - 0.02 - k * 0.42, bl, seg=24)
        for k in range(5): I.boule('Fu%d%d' % (i, k), 0.22 + k * 0.07, x - k * 0.1, y + k * 0.2, h + 0.6 + k * 0.28, fu, sub=2)
    # le tas de combustible et son tapis roulant, deux cuves
    I.cyl('Tas', 0.95, 0.75, 1.5, -1.9, 0.05, no, seg=18, r2=0.08); I.cyl('Tas2', 0.65, 0.5, 2.45, -1.25, 0.05, no, seg=16, r2=0.06)
    I.bloc('Tapis', 2.6, 0.3, 0.12, 0.2, -0.95, 1.0, P['metal'], ry=0.42, bev=0.01)
    for x in (-0.5, 0.4): I.bloc('TapP%.1f' % x, 0.08, 0.08, 0.95, x, -0.95, 0.05, P['metal'], bev=0)
    for i, x in enumerate((-2.4, -1.35)): I.cyl('Cuv%d' % i, 0.45, 0.95, x, -1.9, 0.05, P['alu'], seg=26); I.boule('CuvD%d' % i, 0.45, x, -1.9, 1.0, P['alu'], sz=0.35, sub=3)
    I.arbre('Arb', 2.8, 0.3, h=1.4, r=0.4)

def observatoire(P):
    C.plaque(4.3, 4.3, P, 'gazon'); I.bloc('Pl', 3.0, 3.0, 0.1, -0.3, 0.2, 0.04, P['dalle'], bev=0.02); I.bloc('All', 1.3, 0.8, 0.04, 1.5, 0.2, 0.05, P['dalle'], bev=0.01)
    I.cyl('Tour', 1.05, 1.25, -0.45, 0.2, 0.12, P['mur'], seg=36); I.cyl('TourB', 1.12, 0.14, -0.45, 0.2, 0.12, P['pierre'], seg=36); I.cyl('TourC', 1.16, 0.14, -0.45, 0.2, 1.36, P['pierre'], seg=36)
    I.boule('Dome', 1.06, -0.45, 0.2, 1.5, P['toit'], sz=0.95, sub=4)
    ry = -0.62   # la fente et la lunette, tournées vers le ciel
    for k in range(9):
        a = 0.28 + k * 0.17; I.bloc('Fen%d' % k, 0.1, 0.36, 0.22, -0.45 + math.cos(a) * 1.045, 0.2, 1.5 + math.sin(a) * 0.995 - 0.11, M('fente', '1E2A40'), ry=-a, bev=0.01)
    a = 0.85; c, s = math.cos(a), math.sin(a)
    for k, (r, L0, L1, m) in enumerate(((0.2, 0.75, 1.3, M('lun', '3C5A86')), (0.14, 1.25, 1.6, M('lun2', '6E8FBC')))):
        n = 10
        for j in range(n + 1): t = L0 + (L1 - L0) * j / n; I.boule('Lu%d%d' % (k, j), r, -0.45 + c * t, 0.2, 1.45 + s * t, m, sub=2)
    I.porte('Porte', '+x', 0.6, 0.2, 0.12, 0.36, 0.66, P)
    for i, y in enumerate((-0.42, 0.82)): I.fenetre('Fe%d' % i, '+x', 0.42, y, 0.55, 0.22, 0.34, P, volets=False)
    I.bloc('Aile', 1.5, 0.9, 0.7, -0.7, 1.5, 0.12, P['mur'], bev=0.02); I.toit('AileT', -0.7, 1.5, 0.82, 1.5, 0.9, 0.36, P['toit'], P['toit2'], P['mur'], faite='X', debord=0.1, rangs=4, tuile=0.2)
    I.fenetre('Fa', '+x', 0.05, 1.5, 0.3, 0.3, 0.32, P, volets=False)
    for i, (x, y) in enumerate(((1.7, -1.7), (-1.8, -1.75), (1.75, 1.75))): I.arbre('Arb%d' % i, x, y, h=1.3, r=0.38)

def lancement(P):
    S = 6.5; C.plaque(S, S, P); ro, bl, gr = M('rouge', 'DB4436'), M('blanc', 'FBFAF5'), P['metal']
    I.cyl('Pas', 1.55, 0.22, 0.6, 0.5, 0.05, P['beton'], seg=36); I.cyl('PasC', 1.3, 0.03, 0.6, 0.5, 0.27, P['bitume'], seg=36)
    for k in range(12): a = k * math.pi / 6; I.bloc('Bal%d' % k, 0.2, 0.09, 0.02, 0.6 + math.cos(a) * 1.42, 0.5 + math.sin(a) * 1.42, 0.27, P['or'], rz=a, bev=0)
    # la fusée
    x, y, z = 0.6, 0.5, 0.62
    I.cyl('Tuy', 0.2, 0.3, x, y, z - 0.28, gr, seg=20, r2=0.13); I.cyl('Fus', 0.36, 2.3, x, y, z, bl, seg=32); I.cyl('FusB', 0.37, 0.24, x, y, z + 0.15, ro, seg=32); I.cyl('FusB2', 0.37, 0.12, x, y, z + 1.72, ro, seg=32)
    I.cyl('Nez', 0.36, 0.72, x, y, z + 2.3, ro, seg=32, r2=0.03); I.boule('NezP', 0.045, x, y, z + 3.03, bl, sub=2)
    for s in (1, -1): I.cyl('Hub%d' % s, 0.15, 0.06, x + s * 0.34, y, z + 1.35, P['enseigne'], seg=20, axis='X'); I.cyl('HubV%d' % s, 0.11, 0.08, x + s * 0.34, y, z + 1.35, P['vitre'], seg=20, axis='X')
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4; I.bloc('Ail%d' % k, 0.42, 0.07, 0.62, x + math.cos(a) * 0.48, y + math.sin(a) * 0.48, z - 0.2, ro, rz=a, bev=0.025)
    # la tour rouge et ses bras
    tx, ty = -0.5, 0.5
    for a in (-1, 1):
        for b in (-1, 1): I.bloc('TJ%d%d' % (a, b), 0.07, 0.07, 3.5, tx + a * 0.2, ty + b * 0.2, 0.05, ro, bev=0.005)
    for k in range(7): I.bloc('TP%d' % k, 0.5, 0.5, 0.05, tx, ty, 0.45 + k * 0.48, ro, bev=0.005)
    for zz in (1.5, 2.45): I.bloc('Bras%.1f' % zz, 0.62, 0.12, 0.08, 0.02, ty, zz, gr, bev=0.01)
    # le centre de contrôle et son antenne
    zt = C.corps('Ctl', 1.5, 2.3, -2.2, -1.6, 0.05, 1, 0.85, P, fen=0.42, hf=0.4, pas=0.6); B.toit_plat('CtT', 1.5, 2.3, zt, P, vert=False, ox=-2.2, oy=-1.6)
    I.bloc('CtB', 1.54, 2.34, 0.14, -2.2, -1.6, zt - 0.16, P['toit'], bev=0.01)
    I.cyl('AntP', 0.05, 0.45, -2.2, -2.1, zt, gr, seg=8); I.cyl('Ant', 0.08, 0.2, -2.1, -2.1, zt + 0.42, bl, seg=24, r2=0.42)
    for i, (px, py) in enumerate(((2.3, -2.2), (1.5, -2.2))): I.cyl('Res%d' % i, 0.36, 0.2, px, py, 0.05, P['beton'], seg=22); I.boule('ResB%d' % i, 0.36, px, py, 0.5, bl, sub=3)
    for i, (px, py) in enumerate(((2.8, 2.8), (-2.8, 2.7), (2.8, -0.6))): I.arbre('Arb%d' % i, px, py, h=1.4, r=0.4)

pub = lambda **kw: C.cpal(toit=CUIVRE, **kw)
TYPES = [('barrage', barrage, pub(mur='F3E3C2')), ('centrale_combustion', combustion, C.cpal(brique='A8553F', toit='5A6070')),
         ('observatoire', observatoire, pub(mur='F6EBD4')), ('pas_de_tir', lancement, pub(mur='EEF0F2'))]
def etapes(quoi=''):
    Q = [q for q in quoi.split(',') if q]; out = []
    for cle, f, pal in TYPES:
        if Q and cle not in Q: continue
        def e(cle=cle, f=f, pal=pal):
            I.scene(); random.seed(5); K.debut('COL_' + cle); P = B.Pal(cle, B.couleurs_derivees(pal)); f(P); bpy.context.view_layer.update()
            return list(I.rendre_vues(cle, n_vues=4, k=3, dossier=OUTD))
        out.append(e)
    return out
