# bureau.py — le bureau du maire (décor de l'écran « bureau »), New Era
# Pièce en 3D, rendue dans le style peint de l'atelier (ne_atelier.mat + encre).
import bpy, math, os, sys, random
from mathutils import Vector
AT = os.path.expanduser('~/Documents/NewEra/atelier')
sys.path.insert(0, AT)
import importlib, ne_atelier as A
importlib.reload(A)
random.seed(7)

def vider():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections): bpy.data.collections.remove(c)
    for blocks in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.curves):
        for b in list(blocks):
            if b.users == 0: blocks.remove(b)

vider()
sc = bpy.context.scene
COL = bpy.data.collections.new('COL_Bureau'); sc.collection.children.link(COL)

def M(nom, hexc, grain=0.08, **kw): return A.mat('BU_' + nom, hexc, grain, **kw)

def boite(nom, c, s, mat, bev=0.012, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=rot)
    o = bpy.context.active_object; o.name = nom; o.scale = s
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    if bev:
        b = o.modifiers.new('Biseau', 'BEVEL'); b.width = bev; b.segments = 2; b.limit_method = 'ANGLE'
    for cc in o.users_collection: cc.objects.unlink(o)
    COL.objects.link(o)
    return o

def cyl(nom, c, r, h, mat, v=24, rot=(0, 0, 0), r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=c, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r, radius2=r2, depth=h, location=c, rotation=rot)
    o = bpy.context.active_object; o.name = nom; o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    for cc in o.users_collection: cc.objects.unlink(o)
    COL.objects.link(o)
    return o

def sphere(nom, c, r, mat, s=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=r, location=c)
    o = bpy.context.active_object; o.name = nom; o.scale = s; o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    for cc in o.users_collection: cc.objects.unlink(o)
    COL.objects.link(o)
    return o

def tissu(nom, x0, x1, z0, z1, y, mat, plis=6, amp=0.07, nx=48, nz=12, vague=0.0, axe='x'):
    """Un drap ondulé (rideau, drapeau) : grille déformée par des sinus."""
    me = bpy.data.meshes.new(nom); vs = []; fs = []
    for j in range(nz + 1):
        for i in range(nx + 1):
            u = i / nx; w = j / nz
            x = x0 + (x1 - x0) * u; z = z0 + (z1 - z0) * w
            d = amp * math.sin(u * plis * 2 * math.pi) + vague * math.sin(w * 3.1 + u * 4) * u
            vs.append((x, y + d, z))
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i; fs.append((a, a + 1, a + nx + 2, a + nx + 1))
    me.from_pydata(vs, [], fs); me.update()
    o = bpy.data.objects.new(nom, me); COL.objects.link(o); me.materials.append(mat)
    so = o.modifiers.new('Ep', 'SOLIDIFY'); so.thickness = 0.02
    for p in me.polygons: p.use_smooth = True
    return o

# ------------------------------------------------------------- matières
mur      = M('Mur', 'F3E2BE', 0.05)
rayure   = M('Rayure', 'EAD3A6', 0.05)
boise    = M('Boiserie', 'A86A3C', 0.10)
boiseF   = M('BoiserieF', '8A5430', 0.10)
moulure  = M('Moulure', 'F7EDD3', 0.04)
parquet1 = M('Parquet1', '9A5F35', 0.14)
parquet2 = M('Parquet2', 'B07142', 0.14)
tapis    = M('Tapis', 'A8343A', 0.10)
tapisB   = M('TapisBord', 'E3B04B', 0.08)
bureauM  = M('Bureau', '7A4426', 0.10)
bureauC  = M('BureauClair', '9C5B33', 0.10)
sousmain = M('SousMain', '2F6B4E', 0.06)
laiton   = M('Laiton', 'D9A93E', 0.05)
abatj    = M('AbatJour', '2E8A5E', 0.05, )
papier   = M('Papier', 'FBF8EE', 0.02)
chemise1 = M('Chemise1', 'E8C35A', 0.05)
chemise2 = M('Chemise2', '6FA8D6', 0.05)
cuir     = M('Cuir', '7B2E2A', 0.08)
rideau   = M('Rideau', 'C9453E', 0.10)
cadre    = M('Cadre', 'C89A3A', 0.06)
blanc    = M('Blanc', 'F7F4EC', 0.03)
bleuFR   = M('BleuFR', '2350A8', 0.04)
rougeFR  = M('RougeFR', 'E1413E', 0.04)
bleuUE   = M('BleuUE', '1F3F9A', 0.04)
jauneUE  = M('JauneUE', 'F3C83B', 0.03)
platre   = M('Platre', 'F2EEE4', 0.04)
noir     = M('Noir', '3A3F46', 0.05)
feuille  = M('Feuille', '4F9A4A', 0.10)
feuille2 = M('Feuille2', '6CB85A', 0.10)
pot      = M('Pot', 'C86B45', 0.08)
livres   = [M('Livre%d' % i, h, 0.06) for i, h in enumerate(['B23A3A', '2E5E9C', '3C8A55', 'D6A23C', '6B4A8C', 'E3DCC6', '1F4E5F', 'C2643A'])]
# dehors (vue par la fenêtre)
ciel     = A.mat('BU_Ciel', 'BFE3F5', emit='BFE3F5', estr=1.0)
nuageM   = A.mat('BU_Nuage', 'FFFFFF', emit='FFFFFF', estr=1.0)
colline1 = M('Colline1', '8CC46A', 0.10)
colline2 = M('Colline2', '6FAE58', 0.10)
champ    = M('Champ', 'E6C45A', 0.10)
toitM    = M('Toit', 'C9583A', 0.08)
toitA    = M('ToitArdoise', '58606E', 0.08)
facade   = M('Facade', 'F1E4C6', 0.06)
pierre   = M('Pierre', 'D9CDB2', 0.08)
vitre    = A.mat('BU_Vitre', 'DDEFF8', emit='DDEFF8', estr=1.0)

# ------------------------------------------------------------- la pièce
W, H, YB = 7.2, 3.6, 3.0      # demi-largeur, hauteur, mur du fond
boite('Sol', (0, 0, -0.05), (2*W, 9, 0.1), parquet1, 0)
for i in range(-14, 15):       # lames de parquet
    boite('Lame%d' % i, (i * 0.5, -0.5, 0.004), (0.48, 8, 0.01), parquet2 if i % 2 else parquet1, 0)
boite('Plafond', (0, 0, H + 0.05), (2*W, 9, 0.1), moulure, 0)
# mur du fond, percé d'une fenêtre (x 0.8..3.8, z 1.05..3.05)
FX0, FX1, FZ0, FZ1 = 0.8, 3.8, 1.05, 3.05
boite('MurG', ((-W + FX0) / 2, YB + 0.1, H / 2), (W + FX0, 0.2, H), mur, 0)
boite('MurD', ((W + FX1) / 2, YB + 0.1, H / 2), (W - FX1, 0.2, H), mur, 0)
boite('MurBas', ((FX0 + FX1) / 2, YB + 0.1, FZ0 / 2), (FX1 - FX0, 0.2, FZ0), mur, 0)
boite('MurHaut', ((FX0 + FX1) / 2, YB + 0.1, (FZ1 + H) / 2), (FX1 - FX0, 0.2, H - FZ1), mur, 0)
for x in [i * 0.42 for i in range(-17, 18)]:       # papier peint rayé (au-dessus des boiseries)
    if FX0 - 0.1 < x < FX1 + 0.1: continue
    boite('Ray%.2f' % x, (x, YB - 0.002, 2.25), (0.18, 0.004, 2.3), rayure, 0)
# murs latéraux
boite('MurGauche', (-W, 0, H / 2), (0.2, 9, H), mur, 0)
boite('MurDroit', (W, 0, H / 2), (0.2, 9, H), mur, 0)
# boiseries basses (lambris) avec panneaux
boite('Lambris', (0, YB - 0.03, 0.55), (2*W, 0.06, 1.1), boise, 0.01)
boite('LambrisHaut', (0, YB - 0.07, 1.12), (2*W, 0.1, 0.08), boiseF, 0.01)
for i in range(-8, 9):
    x = i * 0.85
    if FX0 < x < FX1: pass
    boite('Panneau%d' % i, (x, YB - 0.065, 0.56), (0.66, 0.02, 0.72), boiseF, 0.008)
    boite('PanneauIn%d' % i, (x, YB - 0.075, 0.56), (0.56, 0.02, 0.62), boise, 0.008)
boite('Plinthe', (0, YB - 0.08, 0.06), (2*W, 0.06, 0.12), boiseF, 0.005)
boite('Corniche', (0, YB - 0.08, H - 0.1), (2*W, 0.16, 0.2), moulure, 0.02)
boite('Corniche2', (0, YB - 0.14, H - 0.24), (2*W, 0.06, 0.06), moulure, 0.01)
# fenêtre : chambranle, croisillons, appui
boite('ChambG', (FX0 - 0.06, YB - 0.04, (FZ0 + FZ1) / 2), (0.14, 0.16, FZ1 - FZ0 + 0.2), blanc)
boite('ChambD', (FX1 + 0.06, YB - 0.04, (FZ0 + FZ1) / 2), (0.14, 0.16, FZ1 - FZ0 + 0.2), blanc)
boite('ChambH', ((FX0 + FX1) / 2, YB - 0.04, FZ1 + 0.06), (FX1 - FX0 + 0.26, 0.16, 0.14), blanc)
boite('Appui', ((FX0 + FX1) / 2, YB - 0.12, FZ0 - 0.04), (FX1 - FX0 + 0.4, 0.32, 0.08), blanc)
boite('CroisV', ((FX0 + FX1) / 2, YB + 0.05, (FZ0 + FZ1) / 2), (0.07, 0.06, FZ1 - FZ0), blanc)
boite('CroisH', ((FX0 + FX1) / 2, YB + 0.05, FZ0 + (FZ1 - FZ0) * 0.62), (FX1 - FX0, 0.06, 0.07), blanc)
for k, x in enumerate([FX0 + (FX1 - FX0) * 0.25, FX0 + (FX1 - FX0) * 0.75]):
    boite('CroisP%d' % k, (x, YB + 0.05, FZ0 + (FZ1 - FZ0) * 0.31), (0.04, 0.05, (FZ1 - FZ0) * 0.62), blanc)
# rideaux et embrasses, tringle
tissu('RideauG', FX0 - 0.75, FX0 + 0.05, 0.2, FZ1 + 0.35, YB - 0.22, rideau, plis=3, amp=0.06, nx=36)
tissu('RideauD', FX1 - 0.05, FX1 + 0.75, 0.2, FZ1 + 0.35, YB - 0.22, rideau, plis=3, amp=0.06, nx=36)
cyl('Tringle', ((FX0 + FX1) / 2, YB - 0.24, FZ1 + 0.4), 0.025, FX1 - FX0 + 1.8, laiton, rot=(0, math.pi / 2, 0))
for k, x in enumerate([FX0 - 0.98, FX1 + 0.98]): sphere('Pommeau%d' % k, (x, YB - 0.24, FZ1 + 0.4), 0.06, laiton)
# ------------------------------------------------------------- dehors : le village
Y2 = YB + 0.6
boite('Ciel', (2.3, YB + 9, 3), (16, 0.1, 10), ciel, 0)
for k, (x, z, s) in enumerate([(1.3, 3.6, 0.5), (3.0, 4.1, 0.7), (4.5, 3.4, 0.45)]):
    for j in range(3): sphere('Nuage%d_%d' % (k, j), (x + j * s * 0.7, YB + 8.5, z + (0.12 if j == 1 else 0)), s * (0.9 if j == 1 else 0.65), nuageM, s=(1, 0.3, 0.7))
sphere('Colline1', (0.5, YB + 7.0, -1.6), 4.0, colline2, s=(1.4, 0.6, 0.7))
sphere('Colline2', (5.0, YB + 7.5, -1.9), 4.4, colline1, s=(1.3, 0.6, 0.72))
boite('Champs', (2.3, YB + 4.5, 0.8), (14, 6, 0.1), champ, 0, rot=(0.08, 0, 0))
for i in range(5): boite('Haie%d' % i, (2.3, YB + 3.0 + i * 1.1, 0.88 + i * 0.09), (14, 0.15, 0.12), colline2, 0)
def maison(x, y, w, h, toit, z=0.9):
    boite('Fac%.1f' % x, (x, y, z + h / 2), (w, w * 0.8, h), facade, 0.01)
    me = bpy.data.meshes.new('ToitM%.1f' % x); d = w * 0.4 + 0.05; hw = w / 2 + 0.05
    vs = [(-hw, -d, 0), (hw, -d, 0), (hw, d, 0), (-hw, d, 0), (-hw, 0, w * 0.42), (hw, 0, w * 0.42)]
    me.from_pydata(vs, [], [(0, 1, 5, 4), (3, 2, 5, 4), (0, 4, 3), (1, 2, 5)]); me.update()
    o = bpy.data.objects.new('Toit%.1f' % x, me); o.location = (x, y, z + h); COL.objects.link(o); me.materials.append(toit)
    for i in range(2): boite('FenM%.1f_%d' % (x, i), (x - w * 0.22 + i * w * 0.44, y - w * 0.41, z + h * 0.55), (w * 0.16, 0.02, h * 0.25), noir, 0)
for x, y, w, h, t in [(1.1, Y2 + 1.4, 0.55, 0.45, toitM), (1.9, Y2 + 2.0, 0.5, 0.4, toitM), (2.6, Y2 + 1.1, 0.6, 0.5, toitA),
                      (3.5, Y2 + 1.6, 0.55, 0.42, toitM), (4.2, Y2 + 2.2, 0.5, 0.4, toitM), (0.4, Y2 + 2.3, 0.5, 0.4, toitA)]:
    maison(x, y, w, h, t)
# l'église et son clocher
boite('Nef', (3.05, Y2 + 2.8, 1.25), (0.5, 1.0, 0.7), pierre, 0.01)
boite('Clocher', (3.05, Y2 + 2.25, 1.55), (0.32, 0.32, 1.3), pierre, 0.01)
cyl('Fleche', (3.05, Y2 + 2.25, 2.48), 0.24, 0.6, toitA, v=4, r2=0.0, rot=(0, 0, math.pi / 4))
for i in range(9):
    x = 0.4 + i * 0.5 + random.uniform(-0.1, 0.1)
    yy = Y2 + 0.6 + random.uniform(0, 2.4)
    cyl('Tronc%d' % i, (x, yy, 1.0), 0.03, 0.3, bureauM)
    sphere('Arbre%d' % i, (x, yy, 1.25), 0.2 + random.uniform(0, 0.08), feuille if i % 2 else feuille2)
# ------------------------------------------------------------- mobilier du fond
# bibliothèque à gauche
BX, BW = -5.6, 2.4
boite('Biblio', (BX, YB - 0.3, 1.25), (BW, 0.5, 2.5), bureauM, 0.02)
boite('BiblioCorniche', (BX, YB - 0.33, 2.55), (BW + 0.15, 0.58, 0.1), bureauC, 0.02)
for r in range(4):
    z0 = 0.25 + r * 0.56
    boite('Etagere%d' % r, (BX, YB - 0.5, z0 - 0.02), (BW - 0.1, 0.42, 0.04), bureauC, 0.005)
    x = BX - BW / 2 + 0.12
    while x < BX + BW / 2 - 0.15:
        w = random.uniform(0.05, 0.1); h = random.uniform(0.3, 0.45)
        if random.random() < 0.08: x += 0.12; continue
        tilt = 0.0 if random.random() > 0.1 else 0.18
        boite('Livre%d_%.2f' % (r, x), (x + w / 2, YB - 0.5, z0 + h / 2), (w, 0.3, h), random.choice(livres), 0.004, rot=(0, tilt, 0))
        x += w + 0.008
# portrait officiel encadré (au-dessus, entre bibliothèque et fenêtre)
boite('CadrePortrait', (-2.2, YB - 0.04, 2.2), (0.95, 0.06, 1.15), cadre, 0.02)
boite('Toile', (-2.2, YB - 0.075, 2.2), (0.78, 0.02, 0.98), M('Toile', 'C9D9E6', 0.06), 0)
sphere('PortraitTete', (-2.2, YB - 0.09, 2.35), 0.16, M('Peau', 'F0C9A6', 0.05), s=(1, 0.2, 1.15))
boite('PortraitBuste', (-2.2, YB - 0.09, 1.92), (0.5, 0.03, 0.4), bleuFR, 0.03)
boite('PortraitEcharpe', (-2.15, YB - 0.105, 1.95), (0.08, 0.02, 0.45), rougeFR, 0, rot=(0, -0.6, 0))
# horloge
cyl('Horloge', (-0.6, YB - 0.05, 2.75), 0.28, 0.08, bureauC, v=40, rot=(math.pi / 2, 0, 0))
cyl('Cadran', (-0.6, YB - 0.1, 2.75), 0.23, 0.02, papier, v=40, rot=(math.pi / 2, 0, 0))
boite('AigH', (-0.6, YB - 0.115, 2.82), (0.025, 0.01, 0.15), noir, 0)
boite('AigM', (-0.53, YB - 0.115, 2.73), (0.18, 0.01, 0.02), noir, 0)
# drapeaux (France et Europe) dans le coin droit
for k, (x, cols) in enumerate([(5.25, [bleuFR, blanc, rougeFR]), (6.15, None)]):
    cyl('Hampe%d' % k, (x, YB - 0.45, 1.25), 0.025, 2.5, laiton)
    sphere('HampeBoule%d' % k, (x, YB - 0.45, 2.52), 0.05, laiton)
    cyl('Socle%d' % k, (x, YB - 0.45, 0.06), 0.16, 0.12, bureauM)
    if cols:
        for j, c in enumerate(cols):
            tissu('Drap%d_%d' % (k, j), x + 0.02 + j * 0.25, x + 0.27 + j * 0.25, 1.15, 2.45, YB - 0.45, c, plis=1, amp=0.04, nx=10, nz=16, vague=0.0)
    else:
        tissu('DrapUE', x + 0.02, x + 0.77, 1.15, 2.45, YB - 0.45, bleuUE, plis=1, amp=0.04, nx=20, nz=16)
        for i in range(12):
            a = i / 12 * 2 * math.pi
            sphere('Etoile%d' % i, (x + 0.4 + 0.2 * math.cos(a), YB - 0.5, 1.8 + 0.2 * math.sin(a)), 0.025, jauneUE)
# Marianne sur sa colonne
cyl('Colonne', (4.45, YB - 0.4, 0.55), 0.2, 1.1, platre, v=24)
boite('ColonneHaut', (4.45, YB - 0.4, 1.13), (0.5, 0.5, 0.06), platre, 0.01)
sphere('MarianneBuste', (4.45, YB - 0.4, 1.32), 0.2, platre, s=(1.2, 0.8, 0.8))
sphere('MarianneTete', (4.45, YB - 0.42, 1.6), 0.14, platre, s=(0.9, 1, 1.1))
sphere('MarianneBonnet', (4.43, YB - 0.38, 1.73), 0.12, platre, s=(1.0, 1.1, 0.8))
# plante dans le coin gauche
cyl('Pot', (-3.4, YB - 0.5, 0.25), 0.25, 0.5, pot, r2=0.2)
for i in range(14):
    a = i / 14 * 2 * math.pi; r = random.uniform(0.1, 0.3)
    sphere('Feuille%d' % i, (-3.4 + r * math.cos(a), YB - 0.5 + r * math.sin(a), 0.75 + random.uniform(0, 0.6)), 0.17, feuille if i % 2 else feuille2, s=(1, 0.7, 1.4))
# tapis
boite('Tapis', (0.6, 0.4, 0.012), (6.4, 4.2, 0.02), tapisB, 0.01)
boite('TapisIn', (0.6, 0.4, 0.02), (6.0, 3.8, 0.02), tapis, 0.01)
# ------------------------------------------------------------- le bureau (premier plan)
DY, DZ = -1.2, 0.8
boite('Plateau', (0.9, DY, DZ), (5.6, 1.5, 0.08), bureauC, 0.02)
boite('Caisson', (0.9, DY + 0.1, DZ / 2 - 0.02), (5.3, 1.2, DZ - 0.04), bureauM, 0.02)
for k, x in enumerate([-1.0, 0.9, 2.8]):
    boite('Tiroir%d' % k, (x, DY - 0.51, 0.55), (1.6, 0.03, 0.3), bureauC, 0.01)
    boite('Poignee%d' % k, (x, DY - 0.54, 0.55), (0.25, 0.03, 0.03), laiton, 0.005)
    boite('Panneau%d' % k, (x, DY - 0.51, 0.2), (1.6, 0.03, 0.32), bureauC, 0.01)
boite('SousMain', (1.3, DY - 0.05, DZ + 0.045), (1.6, 0.9, 0.012), sousmain, 0.004)
# lampe de banquier
cyl('LampePied', (2.95, DY + 0.3, DZ + 0.06), 0.14, 0.04, laiton)
cyl('LampeTige', (2.95, DY + 0.3, DZ + 0.3), 0.02, 0.45, laiton)
sh = cyl('LampeAbat', (2.95, DY + 0.2, DZ + 0.56), 0.13, 0.62, abatj, v=32, rot=(0, math.pi / 2, 0))
bpy.ops.object.select_all(action='DESELECT')
# piles de dossiers
for k in range(4):
    boite('Dossier%d' % k, (-0.6 + random.uniform(-0.03, 0.03), DY + 0.1, DZ + 0.06 + k * 0.045), (0.65, 0.48, 0.04), [chemise1, chemise2, papier, chemise1][k], 0.004, rot=(0, 0, random.uniform(-0.12, 0.12)))
boite('Feuille', (1.2, DY - 0.1, DZ + 0.055), (0.42, 0.56, 0.006), papier, 0, rot=(0, 0, 0.15))
cyl('Plumier', (2.3, DY + 0.25, DZ + 0.12), 0.06, 0.18, cuir)
for k in range(3): cyl('Stylo%d' % k, (2.3 + 0.02 * k - 0.02, DY + 0.25, DZ + 0.25), 0.01, 0.2, [noir, laiton, bleuFR][k], rot=(0.15 * (k - 1), 0.1, 0))
cyl('Tampon', (1.9, DY + 0.35, DZ + 0.1), 0.05, 0.12, cuir); sphere('TamponBoule', (1.9, DY + 0.35, DZ + 0.2), 0.05, noir)
boite('Plaque', (0.9, DY - 0.55, DZ + 0.1), (0.9, 0.08, 0.14), laiton, 0.01, rot=(0.3, 0, 0))
# le fauteuil du maire, vide, derrière le bureau
boite('Dossier', (1.3, DY + 1.0, 1.25), (1.0, 0.18, 1.2), cuir, 0.08)
boite('Assise', (1.3, DY + 0.8, 0.5), (1.0, 0.7, 0.18), cuir, 0.06)
for k, x in enumerate([0.75, 1.85]): boite('Accoudoir%d' % k, (x, DY + 0.85, 0.78), (0.14, 0.7, 0.12), cuir, 0.04)
cyl('PiedFauteuil', (1.3, DY + 0.85, 0.22), 0.06, 0.4, noir)
for k in range(14):
    boite('Capiton%d' % k, (0.95 + (k % 5) * 0.18, DY + 0.9, 1.0 + (k // 5) * 0.28), (0.05, 0.02, 0.05), M('CuirF', '5E2220', 0.08), 0.0)

# ------------------------------------------------------------- éclairage, caméra
cam_d = bpy.data.cameras.new('CAM_Bureau'); cam = bpy.data.objects.new('CAM_Bureau', cam_d); COL.objects.link(cam)
cam_d.lens = 24; cam_d.sensor_width = 36
cam.location = (0.3, -5.6, 1.75)
d = Vector((0.4, YB, 1.65)) - cam.location
cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = d.to_track_quat('-Z', 'Y')
sc.camera = cam
sun_d = bpy.data.lights.new('LGT_Fenetre', 'SUN'); sun = bpy.data.objects.new('LGT_Fenetre', sun_d); COL.objects.link(sun)
sun_d.energy = 3.2; sun_d.angle = math.radians(4); sun_d.color = (1.0, 0.96, 0.88)
sun.rotation_mode = 'QUATERNION'; sun.rotation_quaternion = Vector((-0.45, -0.75, -0.48)).to_track_quat('-Z', 'Y')
for nom, loc, e, col, sz in [('LGT_Ambiance', (0, -2, 3.3), 260, (1.0, 0.93, 0.82), 6.0), ('LGT_Face', (0, -5, 2.2), 120, (0.95, 0.97, 1.0), 4.0)]:
    ld = bpy.data.lights.new(nom, 'AREA'); ld.energy = e; ld.color = col; ld.size = sz
    o = bpy.data.objects.new(nom, ld); o.location = loc; COL.objects.link(o)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector((0, YB, 1.2)) - Vector(loc)).to_track_quat('-Z', 'Y')
ld = bpy.data.lights.new('LGT_Lampe', 'POINT'); ld.energy = 40; ld.color = (1.0, 0.85, 0.55); ld.shadow_soft_size = 0.2
o = bpy.data.objects.new('LGT_Lampe', ld); o.location = (2.95, DY + 0.2, DZ + 0.42); COL.objects.link(o)

sc.render.engine = 'BLENDER_EEVEE'
sc.render.film_transparent = False
sc.world = sc.world or bpy.data.worlds.new('World'); sc.world.use_nodes = True
bg = sc.world.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (1, 0.97, 0.9, 1); bg.inputs[1].default_value = 0.35
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 2160, 1000, 50
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
try: sc.eevee.use_shadows = True
except Exception: pass
# encre sur tout sauf le dehors et les petites choses
A.encrer([o for o in COL.objects if o.type == 'MESH' and not o.name.startswith(('Ciel', 'Nuage', 'Lame', 'Ray', 'Capiton', 'Etoile'))], ep=0.012)
