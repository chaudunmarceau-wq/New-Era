# sprites_nature.py — la zone protégée (une clairière de forêt, une mare, des petits animaux) et l'étang communal (2×2)
import bpy, os, sys, json, random, math
AT = os.path.expanduser('~/Documents/NewEra/atelier')
sys.path.insert(0, AT)
import importlib, ne_atelier as A, ne_kit as K
importlib.reload(A); importlib.reload(K)
A.scene()
T = A.T
random.seed(21)
def M(nom, hexc, grain=0.08, **kw): return A.mat('NE_N_' + nom, hexc, grain, **kw)
herbe = M('Herbe', '7FB656', 0.16); herbeF = M('HerbeFonce', '5E9A44', 0.16); sousbois = M('SousBois', '6E8F48', 0.18)
eau = M('Eau', '5FA8C8', 0.03); eauF = M('EauFonce', '4A8DB0', 0.03); berge = M('Berge', 'A88B62', 0.12); vase = M('Vase', '7E6A4E', 0.12)
roseau = M('Roseau', '8FA24E', 0.1); massette = M('Massette', '6B4A2E', 0.08); nenuphar = M('Nenuphar', '5E9A44', 0.08); fleurN = M('FleurNen', 'F4C6D6', 0.04)
feuille = M('Feuillage', '4F8A3E', 0.16); feuille2 = M('Feuillage2', '6FA34A', 0.16); sapin = M('Sapin', '3E6E3A', 0.14); tronc = M('Tronc', '6E5036', 0.1)
bois = M('Bois', 'A87B50', 0.1); boisF = M('BoisFonce', '7A5A3C', 0.1); pierre = M('Pierre', 'A9A59B', 0.1); chemin = M('Chemin', 'D9C49A', 0.1)
biche = M('Biche', 'A8743E', 0.08); blancA = M('BlancAnimal', 'F2EEE4', 0.05); lapin = M('Lapin', '9A8066', 0.08); canard = M('Canard', '6E5A3E', 0.06)
cou = M('CouCanard', '2F7A4A', 0.04); bec = M('Bec', 'F2C14A', 0.03); renard = M('Renard', 'D9733A', 0.06); panneau = M('Panneau', '4E7A3E', 0.05)
res = {}

def arbre(n, x, y, h=1.2, r=0.4):
    if random.random() < 0.3:
        K.cyl(n + 't', 0.06, h * 0.4, x, y, 0.03, tronc, seg=8)
        K.cyl(n + 'a', r * 0.95, h * 0.55, x, y, h * 0.3, sapin, seg=10, r2=0.02)
        K.cyl(n + 'b', r * 0.75, h * 0.5, x, y, h * 0.62, sapin, seg=10, r2=0.02)
    else:
        K.arbre(n, x, y, h=h, r=r, m_feuille=random.choice([feuille, feuille2]), m_tronc=tronc)
def roseaux(n, x, y, k=7):
    for i in range(k):
        dx, dy = random.uniform(-0.18, 0.18), random.uniform(-0.18, 0.18); h = random.uniform(0.25, 0.42)
        K.box('%s%d' % (n, i), 0.02, 0.02, h, x + dx, y + dy, 0.03, roseau)
        if i % 3 == 0: K.box('%sm%d' % (n, i), 0.035, 0.035, 0.08, x + dx, y + dy, 0.03 + h - 0.1, massette)
def canard_(n, x, y, rz=0):
    K.sphere(n, 0.07, x, y, 0.07, canard, sx=1.4, sz=0.7, sub=1); K.sphere(n + 't', 0.04, x + 0.08 * math.cos(rz), y + 0.08 * math.sin(rz), 0.13, cou, sub=1)
    K.box(n + 'b', 0.04, 0.02, 0.015, x + 0.12 * math.cos(rz), y + 0.12 * math.sin(rz), 0.12, bec, rz=rz)
def biche_(n, x, y, rz=0):
    c, s_ = math.cos(rz), math.sin(rz)
    K.box(n, 0.34, 0.12, 0.14, x, y, 0.26, biche, bev=0.04, rz=rz)
    K.box(n + 'c', 0.07, 0.07, 0.2, x + 0.17 * c, y + 0.17 * s_, 0.34, biche, rz=rz); K.box(n + 't', 0.13, 0.07, 0.07, x + 0.22 * c, y + 0.22 * s_, 0.52, biche, bev=0.02, rz=rz)
    for i, (dx, dy) in enumerate([(-0.12, -0.04), (-0.12, 0.04), (0.12, -0.04), (0.12, 0.04)]):
        K.box(n + 'p%d' % i, 0.03, 0.03, 0.24, x + dx * c - dy * s_, y + dx * s_ + dy * c, 0.03, biche)
    K.box(n + 'q', 0.04, 0.05, 0.05, x - 0.18 * c, y - 0.18 * s_, 0.33, blancA, rz=rz)
def lapin_(n, x, y):
    K.sphere(n, 0.055, x, y, 0.07, lapin, sx=1.3, sz=0.9, sub=1); K.sphere(n + 't', 0.035, x + 0.06, y, 0.12, lapin, sub=1)
    K.box(n + 'o', 0.012, 0.02, 0.07, x + 0.06, y, 0.15, lapin); K.sphere(n + 'q', 0.018, x - 0.07, y, 0.09, blancA, sub=1)

# ------------------------------------------------ la zone protégée : une clairière de forêt et sa mare
K.debut('COL_N_ZoneProtegee'); S = 2 * T
K.plaque(S, S, sousbois, bord=herbeF)
K.cyl('MareBerge', 0.95, 0.03, 0.35, 0.25, 0.035, vase, seg=28)
K.cyl('Mare', 0.85, 0.03, 0.35, 0.25, 0.05, eau, seg=28)
for i in range(4): K.cyl('Nen%d' % i, 0.08, 0.01, 0.1 + i * 0.22, 0.0 + (i % 2) * 0.4, 0.082, nenuphar, seg=10)
K.sphere('NenF', 0.03, 0.32, 0.4, 0.09, fleurN, sub=1)
roseaux('RosA', -0.45, 0.6); roseaux('RosB', 0.9, -0.45); roseaux('RosC', 1.1, 0.75, 5)
canard_('Can1', 0.4, 0.1, 0.4); canard_('Can2', 0.7, 0.45, 2.6)
biche_('Biche', -0.6, -0.75, 0.6); lapin_('Lap1', 1.05, -1.0); lapin_('Lap2', 0.75, -1.25)
K.sphere('Renard', 0.07, -1.3, 0.9, 0.09, renard, sx=1.5, sz=0.8, sub=1); K.sphere('RenardT', 0.045, -1.21, 0.9, 0.14, renard, sub=1)
# le sentier, le panneau, l'affût en bois
K.box('Sentier', 0.25, 2.6, 0.012, -1.45, -0.6, 0.036, chemin, rz=0.25)
K.box('PanneauPied', 0.04, 0.04, 0.4, -1.2, -1.75, 0.03, boisF); K.box('Panneau', 0.04, 0.4, 0.26, -1.2, -1.75, 0.3, panneau)
K.box('Affut', 0.45, 0.45, 0.35, 1.55, 1.35, 0.03, bois, bev=0.02); K.toit2pans('AffutToit', 0.45, 0.45, 0.38, 0.22, boisF, x=1.55, y=1.35, faite='Y')
K.box('AffutFente', 0.02, 0.3, 0.06, 1.33, 1.35, 0.25, boisF)
for i, (x, y) in enumerate([(-1.7, -1.6), (-1.75, 0.2), (-1.5, 1.7), (-0.4, 1.8), (0.8, 1.85), (1.8, 0.3), (1.75, -0.9), (1.4, -1.8), (0.1, -1.8), (-0.9, 1.25)]):
    arbre('Ar%d' % i, x, y, h=random.uniform(1.0, 1.5), r=random.uniform(0.34, 0.46))
for i in range(6): K.buisson('Bu%d' % i, random.uniform(-1.6, 1.6), random.uniform(-1.6, 1.6), 0.14, random.choice([feuille, feuille2]))
res.update(K.rendre_vues('zone_protegee', n_vues=2, k=3))

# ------------------------------------------------ l'étang communal : un ponton, un saule, des canards
K.debut('COL_N_Etang'); S = 2 * T
K.plaque(S, S, herbe, bord=herbeF)
pts = [(math.cos(a) * (1.45 + 0.18 * math.sin(3 * a)), math.sin(a) * (1.25 + 0.15 * math.cos(2 * a))) for a in [i / 24 * 6.283 for i in range(24)]]
import bmesh
def galette(nom, P, z, ep, m):
    bm = bmesh.new(); vs = [bm.verts.new((x, y, z)) for x, y in P]; f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)], vec=(0, 0, ep))
    return K._obj(nom, bm, m)
galette('Berge', [(x * 1.12, y * 1.12) for x, y in pts], 0.035, 0.02, berge)
galette('Eau', pts, 0.04, 0.03, eau)
galette('EauProf', [(x * 0.55, y * 0.55) for x, y in pts], 0.071, 0.002, eauF)
for i in range(5): K.cyl('NenE%d' % i, 0.09, 0.01, -0.6 + i * 0.28, -0.55 + (i % 2) * 0.25, 0.072, nenuphar, seg=10)
roseaux('RosE1', -1.35, 0.6); roseaux('RosE2', -1.1, -0.95); roseaux('RosE3', 1.3, -0.7, 6)
canard_('CanE1', 0.2, 0.3, 0.5); canard_('CanE2', 0.5, 0.5, 0.9); canard_('CanE3', -0.4, 0.1, 3.0)
# le ponton de pêche
K.box('Ponton', 0.9, 0.36, 0.04, 1.2, 0.55, 0.11, bois)
for x in (0.85, 1.2, 1.55):
    for y in (0.4, 0.7): K.cyl('Pieu%.2f%.1f' % (x, y), 0.025, 0.12, x, y, 0.0, boisF, seg=6)
K.box('Pecheur', 0.1, 0.1, 0.2, 0.95, 0.55, 0.15, M('Ciré', '3E6FA8', 0.05)); K.sphere('PecheurT', 0.05, 0.95, 0.55, 0.4, M('Peau', 'E6B08A', 0.05), sub=1)
K.box('Canne', 0.6, 0.012, 0.012, 0.66, 0.55, 0.42, boisF, rz=0.0)
# le saule pleureur, un banc
K.cyl('SauleT', 0.08, 0.7, -1.55, 1.45, 0.03, tronc, seg=8)
K.sphere('SauleH', 0.55, -1.55, 1.45, 0.95, feuille2, sz=0.75, sub=2)
for i in range(8):
    a = i / 8 * 6.283; K.cyl('SauleB%d' % i, 0.12, 0.55, -1.55 + 0.45 * math.cos(a), 1.45 + 0.45 * math.sin(a), 0.35, feuille2, seg=8, r2=0.05)
K.box('Banc', 0.4, 0.12, 0.04, 1.6, -1.55, 0.14, bois); K.box('BancD', 0.4, 0.03, 0.12, 1.6, -1.5, 0.18, bois)
arbre('ArE1', 1.75, 1.7, 1.1, 0.38); arbre('ArE2', -1.8, -1.7, 1.2, 0.4)
res.update(K.rendre_vues('etang_commune', n_vues=2, k=3))

bpy.ops.wm.save_mainfile()
json.dump(res, open(os.path.join(AT, 'sprites', 'nature_meta.json'), 'w'))
